#!/usr/bin/env python3
"""The mechanical steps of publishing an AuthSome guide, so the daily run (DAILY.md) does them the same way each time.

    python3 publish.py prepare <slug>   after writing or changing content/<slug>.json
    python3 publish.py live <slug>      after the commit is pushed
    python3 publish.py staged           before the commit
    python3 publish.py stop <slug> "<what failed and what is needed>"
    python3 publish.py recover          when a run starts and finds an earlier run's files uncommitted

prepare stamps today's date on the guide (published and modified for a new guide, modified for a changed one), gives a
new guide the next order, writes its line in /sitemap.xml and /llms.txt and moves the guides index lastmod on. Then it
runs lint.py, build.py and check.py. If any fails, it puts those files back and stops. If all pass, it marks the queue
entry done, adds the day's line to log.md and prints exactly the files to stage. It never commits or pushes.

The log line is written by prepare, so it goes out in the guide's own commit and the run leaves nothing uncommitted.
The Kids Paint guides share this repo, and their daily run stops if it finds a change here that is not its own.

live waits until the guide answers on devpulse.co.uk with its own title and modified date, then submits /sitemap.xml to
Search Console through gum and prints the page's index status. It changes no file. Submitting the sitemap is the
supported way to tell Google about a new page. Google's Indexing API is only for job postings and livestreams, so it
is not used.

staged checks that what is staged for the commit is only what a guide run may change, since the Kids Paint run
shares this repo's index.

stop undoes a run that could not publish, before its commit. It keeps a new guide as a draft, puts every other file
of the run back as it was committed, removes only AuthSome's own lines from /sitemap.xml and /llms.txt, adds a STOP
line to log.md and prints the files to commit. DAILY.md says when to use it.

recover does the same for a run that ended part way and left its files behind, with no one to say which guide it
was. A new guide goes to drafts/, and changes to guides that were already live are kept as a patch beside it,
drafts/<date>-unfinished.patch, so nothing anyone wrote is lost.

The Kids Paint guides have a daily run of their own here, and both write /sitemap.xml and /llms.txt. prepare and
stop never touch a Kids Paint line there, and prepare will not start while that run's changes are uncommitted.
"""
import datetime, html, json, pathlib, re, subprocess, sys, time, urllib.request

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).parent
SITE = HERE.parent.parent.parent
GUIDES = "https://devpulse.co.uk/authsome/guides/"
PROPERTY = "sc-domain:devpulse.co.uk"
SITEMAP = "https://devpulse.co.uk/sitemap.xml"
TODAY = datetime.date.today().isoformat()

# The files a guide run may change. Anything else in the working tree is not part of the day's guide.
STAGE = re.compile(r"^(authsome/guides/_source/(content/[a-z0-9-]+\.json|drafts/[a-z0-9-]+\.(json|patch)|sources\.json|queue\.json|log\.md)"
                   r"|authsome/guides/([a-z0-9-]+/)?index\.html|sitemap\.xml|llms\.txt)$")


def git(*args):
    return subprocess.run(["git", *args], cwd=SITE, capture_output=True, text=True).stdout


def changed():
    """The paths git shows as changed or new, without the files nobody commits."""
    paths = [l[3:] for l in git("status", "--porcelain", "--no-renames", "--untracked-files=all").splitlines()]
    return [p for p in paths if not p.endswith(".DS_Store") and not p.endswith(".gitkeep")]


def other_run():
    """What another run has in flight: Kids Paint files, or Kids Paint lines in the two shared files."""
    found = [p for p in changed() if p.startswith("kidspaint/") and p != "kidspaint/guides/_source/log.md"]
    for shared in ("sitemap.xml", "llms.txt"):
        diff = git("diff", "HEAD", "--", shared).splitlines()
        if any(l[:1] in "+-" and not l.startswith(("+++", "---")) and "/authsome/" not in l for l in diff):
            found.append(f"{shared} (lines that are not AuthSome's)")
    found += [p for p in changed() if not STAGE.match(p) and not p.startswith("kidspaint/")
              and p != "authsome/guides/_source/lint.py"]
    return found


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


def logged_today():
    """The day's line in log.md, if a guide has already gone out today."""
    for line in (HERE / "log.md").read_text().splitlines():
        if line.startswith(f"- {TODAY} ") and not line.startswith(f"- {TODAY} STOP"):
            return line
    return None


def prepare(slug):
    path = HERE / "content" / f"{slug}.json"
    guide = json.loads(path.read_text())
    others = [json.loads(p.read_text()) for p in (HERE / "content").glob("*.json") if p != path]
    url = f"{GUIDES}{slug}/"
    sitemap_file, llms_file, queue_file, log_file = SITE / "sitemap.xml", SITE / "llms.txt", HERE / "queue.json", HERE / "log.md"
    busy = other_run()
    if busy:
        print("STOP another change is in flight in this repo, so nothing was touched:\n" + "\n".join("  " + p for p in busy)
              + "\nIf it is the Kids Paint run, wait for it to push (DAILY.md, step 1) and run prepare again.")
        return 1
    done = logged_today()
    if done and f" {slug}. " not in done:
        print(f"STOP a guide has already gone out today, one a day at most: {done}")
        return 1
    before = {f: f.read_text() for f in (path, sitemap_file, llms_file)}
    sitemap = before[sitemap_file]
    new = url not in sitemap
    if new:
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
            run(sys.executable, "build.py")   # so the pages match the content files again
            print(f"STOP {script} failed. The guide's dates, sitemap.xml and llms.txt are put back as they were, and the"
                  " queue and the log are unchanged. Fix the content and run prepare again. Nothing is published.")
            return 1

    queue = json.loads(queue_file.read_text())
    for entry in queue["entries"]:
        if entry["slug"] == slug and new:
            entry["status"], entry["published"] = "done", TODAY
    if not new:
        for entry in queue.get("refresh", []):
            if entry["guide"] == slug and "done" not in entry:
                entry["done"] = TODAY
                break
    queue_file.write_text(dump_queue(queue))
    if not done:
        with log_file.open("a") as log:
            log.write(f"- {TODAY} {slug}. {'New guide' if new else 'Refreshed'}.\n")

    paths = changed()
    print("stage exactly these files:")
    print("\n".join("  " + p for p in paths if STAGE.match(p)))
    other = [p for p in paths if not STAGE.match(p)]
    if other:
        print("also changed, not part of a guide run, leave unstaged:\n" + "\n".join("  " + p for p in other))
    return 0


def staged():
    names = git("diff", "--cached", "--name-only").splitlines()
    wrong = [n for n in names if not STAGE.match(n) and n != "authsome/guides/_source/lint.py"]
    lines = [l for shared in ("sitemap.xml", "llms.txt") for l in git("diff", "--cached", "--", shared).splitlines()
             if l[:1] in "+-" and not l.startswith(("+++", "---")) and "/authsome/" not in l]
    if wrong or lines or not names:
        print("STOP do not commit. Staged, and not part of an AuthSome guide run:\n" + "\n".join("  " + x for x in wrong + lines)
              if names else "STOP nothing is staged.")
        return 1
    print(f"{len(names)} files staged, all part of an AuthSome guide run")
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
                if f'<h1>{html.escape(guide["title"])}</h1>' in page and f'Facts last checked <time datetime="{guide["modified"]}">' in page:
                    break
        except Exception:
            pass
        if time.time() > deadline:
            print(f"STOP {url} is not live with its title and date after 15 minutes. Check the GitHub Pages build. The guide"
                  " is pushed, so revert nothing.")
            return 1
        time.sleep(30)
    print(f"live {url}")

    code, out = gum("write", "searchconsole.sitemaps.submit", {"siteUrl": PROPERTY, "feedpath": SITEMAP})
    submitted = "sitemap submitted" if code == 0 else f"sitemap submit FAILED: {out[:300]}"
    print(submitted)
    code, out = gum("read", "searchconsole.urlInspection.index.inspect",
                    {"body": {"inspectionUrl": url, "siteUrl": PROPERTY}})
    match = re.search(r'"coverageState":\s*"([^"]+)"', out)
    print("index status:", match.group(1) if match else ("inspection failed" if code else "no coverage state yet"))
    return 1 if "FAILED" in submitted else 0


def own_lines_back(name):
    """Puts AuthSome's guide lines in a shared file back as committed, and leaves every other line as it is now."""
    file = SITE / name
    ours = lambda line: GUIDES in line
    now, was = file.read_text().splitlines(), [l for l in git("show", f"HEAD:{name}").splitlines() if ours(l)]
    first = next(i for i, l in enumerate(now) if ours(l))
    rest = [l for l in now if not ours(l)]
    at = len([l for l in now[:first] if not ours(l)])
    file.write_text("\n".join(rest[:at] + was + rest[at:]) + "\n")


def undo(slugs, line):
    """Puts a run's files back, keeps its new guides as drafts, and adds one STOP line to log.md."""
    git("reset", "-q", "--", "authsome", "sitemap.xml", "llms.txt")   # unstage, in case the run got as far as git add
    committed = lambda path: bool(git("ls-tree", "HEAD", "--", path).strip())
    for slug in slugs:
        content, draft = HERE / "content" / f"{slug}.json", HERE / "drafts" / f"{slug}.json"
        if content.exists() and not committed(f"authsome/guides/_source/content/{slug}.json"):
            content.rename(draft)             # a new guide, or a draft taken up again: keep the work, out of the build
            page = HERE.parent / slug
            if page.is_dir() and not committed(f"authsome/guides/{slug}/index.html"):
                (page / "index.html").unlink(missing_ok=True)
                page.rmdir()
    pages = [p for p in git("ls-files", "--", "authsome/guides").splitlines() if p.endswith("index.html")]
    git("checkout", "--", "authsome/guides/_source/content", "authsome/guides/_source/queue.json",
        "authsome/guides/_source/log.md", *pages)
    for shared in ("sitemap.xml", "llms.txt"):
        own_lines_back(shared)
    built = run(sys.executable, "build.py") or run(sys.executable, "check.py")
    with (HERE / "log.md").open("a") as log:
        log.write(f"- {TODAY} STOP {line.strip()}\n")
    print("the run is undone and a STOP line is in log.md. Commit exactly these files (DAILY.md, step 6):")
    print("\n".join("  " + p for p in changed() if p.startswith("authsome/") and (STAGE.match(p) or p.endswith("/lint.py"))))
    if built:
        print("STOP build.py or check.py still fails after the undo. Say so in the report, the developer must look.")
    return 1 if built else 0


def stop(slug, reason):
    return undo([slug], f"{slug}. {reason}")


def recover():
    busy = [p for p in other_run() if p != "authsome/guides/_source/lint.py"]
    mine = [p for p in changed() if STAGE.match(p) and p.startswith("authsome/")]
    if busy or not mine:
        print("STOP nothing to recover, or another change is in flight. Nothing was touched.\n" + "\n".join("  " + p for p in busy))
        return 1
    new = [pathlib.Path(p).stem for p in mine if re.match(r"authsome/guides/_source/content/", p)
           and not git("ls-tree", "HEAD", "--", p).strip()]
    patch = git("diff", "HEAD", "--", "authsome/guides/_source/content", "authsome/guides/_source/queue.json")
    kept = ""
    if patch.strip():
        (HERE / "drafts" / f"{TODAY}-unfinished.patch").write_text(patch)
        kept = f" Changes to live guides are kept in drafts/{TODAY}-unfinished.patch."
    names = ", ".join(new) if new else "no new guide"
    return undo(new, f"{names}. An earlier run ended part way and left its files uncommitted.{kept}")


if __name__ == "__main__":
    commands = {"prepare": (prepare, 1), "live": (live, 1), "staged": (staged, 0), "stop": (stop, 2), "recover": (recover, 0)}
    if len(sys.argv) < 2 or sys.argv[1] not in commands or len(sys.argv) - 2 != commands[sys.argv[1]][1]:
        print(__doc__)
        sys.exit(2)
    sys.exit(commands[sys.argv[1]][0](*sys.argv[2:]))
