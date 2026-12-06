#!/usr/bin/env python3
"""The mechanical steps of publishing a Kids Paint guide, so the daily run (DAILY.md) does them the same way each time.

    python3 publish.py prepare <slug>   after writing or changing content/<slug>.json
    python3 publish.py live <slug>      after the commit is pushed

prepare stamps today's date on the guide (published and modified for a new guide, modified for a changed one), gives a
new guide the next order, writes its line in /sitemap.xml and /llms.txt and moves the guides index lastmod on. Then it
runs lint.py, build.py and check.py. If any fails, it puts those files back and stops. If all pass, it marks the queue
entry done and prints exactly the files to stage. It never commits or pushes.

live waits until the guide answers on devpulse.co.uk with its own title and modified date, then submits /sitemap.xml to Search Console
through gum, asks for the page's index status, and adds a line to log.md, which the next day's commit carries. Submitting the
sitemap is the supported way to tell Google about a new page. Google's Indexing API is only for job postings and
livestreams, so it is not used.
"""
import datetime, html, json, pathlib, re, subprocess, sys, time, urllib.request

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).parent
SITE = HERE.parent.parent.parent
GUIDES = "https://devpulse.co.uk/kidspaint/guides/"
PROPERTY = "sc-domain:devpulse.co.uk"
SITEMAP = "https://devpulse.co.uk/sitemap.xml"
TODAY = datetime.date.today().isoformat()


def dump_queue(queue):
    """One entry a line, so each day's change to the plan is a one line diff."""
    out = ["{"]
    keys = list(queue)
    for i, key in enumerate(keys):
        value, comma = queue[key], "," if i < len(keys) - 1 else ""
        if isinstance(value, list):
            rows = ",\n".join("    " + json.dumps(v, ensure_ascii=False) for v in value)
            out.append(f'  "{key}": [\n{rows}\n  ]{comma}')
        else:
            out.append(f'  "{key}": {json.dumps(value, ensure_ascii=False)}{comma}')
    return "\n".join(out) + "\n}\n"


# The files a guide run may change. Anything else in the working tree is not part of the day's guide.
STAGE = re.compile(r"^(kidspaint/guides/_source/(content/[a-z0-9-]+\.json|sources\.json|queue\.json|log\.md)"
                   r"|kidspaint/guides/([a-z0-9-]+/)?index\.html|kidspaint/index\.html|sitemap\.xml|llms\.txt)$")


def run(*cmd):
    print("$", " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=HERE).returncode


def set_lastmod(text, loc, after=None):
    line = f"  <url><loc>{loc}</loc><lastmod>{TODAY}</lastmod></url>"
    pattern = rf"  <url><loc>{re.escape(loc)}</loc><lastmod>[0-9-]+</lastmod></url>"
    if re.search(pattern, text):
        return re.sub(pattern, line, text)
    anchor = re.findall(rf"  <url><loc>{re.escape(after)}[^<]*</loc><lastmod>[0-9-]+</lastmod></url>\n", text)[-1]
    return text.replace(anchor, anchor + line + "\n", 1)


def prepare(slug):
    path = HERE / "content" / f"{slug}.json"
    guide = json.loads(path.read_text())
    others = [json.loads(p.read_text()) for p in (HERE / "content").glob("*.json") if p != path]
    url = f"{GUIDES}{slug}/"
    sitemap_file, llms_file, queue_file = SITE / "sitemap.xml", SITE / "llms.txt", HERE / "queue.json"
    before = {f: f.read_text() for f in (path, sitemap_file, llms_file)}
    sitemap = before[sitemap_file]
    if url not in sitemap:
        guide["published"] = TODAY
        guide["order"] = max(g["order"] for g in others) + 1
    guide["modified"] = TODAY
    path.write_text(json.dumps(guide, indent=2, ensure_ascii=False) + "\n")

    sitemap = set_lastmod(sitemap, url, after=GUIDES)
    sitemap_file.write_text(set_lastmod(sitemap, GUIDES))

    llms = before[llms_file]
    line = f'- [{guide["title"]}]({url}): {guide["card"]}'
    existing = re.search(rf"^- \[[^\]]*\]\({re.escape(url)}\): .*$", llms, re.M)
    if existing:
        llms = llms.replace(existing.group(0), line)
    else:
        last = re.findall(rf"^- \[[^\]]*\]\({re.escape(GUIDES)}[a-z0-9-]+/\): .*$", llms, re.M)[-1]
        llms = llms.replace(last, last + "\n" + line, 1)
    llms_file.write_text(llms)

    for script in ("lint.py", "build.py", "check.py"):
        if run(sys.executable, script):
            for f, text in before.items():
                f.write_text(text)
            print(f"STOP {script} failed. The guide's dates, sitemap.xml and llms.txt are put back as they were, and the"
                  " queue is unchanged. Fix the content and run prepare again. Nothing is published.")
            return 1

    queue = json.loads(queue_file.read_text())
    for entry in queue["entries"]:
        if entry["slug"] == slug:
            entry["status"], entry["published"] = "done", TODAY
    for entry in queue.get("refresh", []):
        if entry["guide"] == slug and "done" not in entry:
            entry["done"] = TODAY
            break
    queue_file.write_text(dump_queue(queue))

    status = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=SITE, capture_output=True, text=True).stdout
    paths = [l[3:] for l in status.splitlines()]
    print("stage exactly these files:")
    print("\n".join("  " + p for p in paths if STAGE.match(p)))
    other = [p for p in paths if not STAGE.match(p) and not p.endswith(".DS_Store") and not p.endswith(".gitkeep")]
    if other:
        print("also changed, not part of a guide run, leave unstaged:\n" + "\n".join("  " + p for p in other))
    return 0


def gum(kind, op, args):
    cmd = ["gum", kind, op, "--output", "json", "--args", json.dumps(args)]
    if kind == "write":
        cmd.insert(3, "--allow-write")
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode, (result.stdout or result.stderr).strip()


def live(slug):
    guide = json.loads((HERE / "content" / f"{slug}.json").read_text())
    url = f"{GUIDES}{slug}/"
    deadline = time.time() + 15 * 60
    while True:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Cache-Control": "no-cache"}), timeout=20) as r:
                page = r.read().decode() if r.status == 200 else ""
                if html.escape(guide["title"], quote=False) in page and f'datetime="{guide["modified"]}"' in page:
                    break
        except Exception:
            pass
        if time.time() > deadline:
            print(f"STOP {url} is not live with its title after 15 minutes. Check the GitHub Pages build.")
            return 1
        time.sleep(30)
    print(f"live {url}")

    code, out = gum("write", "searchconsole.sitemaps.submit", {"siteUrl": PROPERTY, "feedpath": SITEMAP})
    submitted = "sitemap submitted" if code == 0 else f"sitemap submit FAILED: {out[:300]}"
    print(submitted)
    code, out = gum("read", "searchconsole.urlInspection.index.inspect",
                    {"body": {"inspectionUrl": url, "siteUrl": PROPERTY}})
    match = re.search(r'"coverageState":\s*"([^"]+)"', out)
    coverage = match.group(1) if match else ("inspection failed" if code else "no coverage state yet")
    print("index status:", coverage)

    with (HERE / "log.md").open("a") as log:
        log.write(f"- {TODAY} {slug}. Live. {submitted.capitalize()}. Google index status that day: {coverage}.\n")
    return 1 if "FAILED" in submitted else 0


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("prepare", "live"):
        print(__doc__)
        sys.exit(2)
    sys.exit({"prepare": prepare, "live": live}[sys.argv[1]](sys.argv[2]))
