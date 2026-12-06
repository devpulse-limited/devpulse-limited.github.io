# The daily Kids Paint guide

This is the whole job for one run. A scheduled Claude task runs it once a day, starting with no memory of earlier runs, so everything it needs is here, in `queue.json`, and in `../../README.md` (Guides, Facts, App Store campaign links).

The aim comes from a growth method that works for small apps. The App Store favours old, big apps, but parents also search Google. Each day, publish one guide that answers one search parents actually make, well enough to deserve the top result. Link to it from pages that already have readers, and put the App Store button where a reader stops. Publish one good guide a day, never a batch. A day with nothing good to publish is a day off, not a day to pad.

Work in `~/Developer/Projects/DevPulse/Website`. Never in the Kids Paint app repo's `Website/` folder, which is a stale copy.

## 1. Start clean

First, one guide a day. If `log.md` already has a line starting with `- <today's date>` that is not a STOP line, today's guide is done. End the run and report that. A run that was missed while the Mac was asleep may start late, and that is fine, but never publish twice in one day.

```sh
cd ~/Developer/Projects/DevPulse/Website
git status --porcelain | grep -v '\.DS_Store$' || true
git pull --ff-only origin master
```

The working tree may only show `.DS_Store` files and a change to `kidspaint/guides/_source/log.md`, which is yesterday's live line. No output at all is also fine. Anything else means someone is mid-change. Stop, and add a `STOP` line to `log.md` saying what was there. The AuthSome guides share this repo, `sitemap.xml` and `llms.txt`, so never tidy someone else's changes. If the pull is not a fast forward, stop the same way.

If `_source/drafts/` holds a guide from a failed run (ignore `.gitkeep`), finish that one today instead of starting a new one.

## 2. Choose today's work, with Search Console

```sh
gum read searchconsole.searchanalytics.query --output json --args '{"siteUrl":"sc-domain:devpulse.co.uk","body":{"startDate":"<28 days before yesterday>","endDate":"<yesterday>","dimensions":["query","page"],"rowLimit":1000,"dimensionFilterGroups":[{"filters":[{"dimension":"page","operator":"contains","expression":"/kidspaint/"}]}]}}'
```

Choose in this order.

1. **Refresh from Search Console.** A query with 20 or more impressions, no clicks, and a position from 4 to 20, shown for an existing guide that does not plainly answer it. Improve that guide today. Put the query's words in its `title` (the H1) or `meta_title` (the browser title) or a heading, answer it in the lede, and add a common question. If the query is now the guide's main search, set `query` to it.
2. **New from Search Console.** A query with 10 or more impressions that no guide answers, and that passes the queue rules. Add it to `queue.json` and write it.
3. **A dated entry.** A `next` entry whose notes give a deadline within 14 days, such as a Christmas guide that must go out before 20 December.
4. **A queued refresh, on Sundays only.** The first `refresh` entry in `queue.json` with no `done` date. One a day.
5. **The queue.** The first entry in `queue.json` with status `next`. Skip entries marked `gated`, `refresh-first`, `done` or `skipped`.

Before writing, search for the query and read the top three articles, skipping store listings. Your search tool may not show UK results. Add uk to the query, and if it still returns only app listings, search for the query plus guide. Today's guide must be more useful than they are for a UK parent. It should be more direct, more accurate, better sourced, and kinder to read. If it cannot be, mark the entry `skipped` with the reason and take the next one.

## 3. Write the guide

Read two existing content files first, for example `content/colouring-app-offline.json` and `content/what-age-can-kids-start-colouring.json`, and match them. Read the format at the top of `build.py` and the copy rules in `lint.py`.

- **Where it goes.** One file, `content/<slug>.json`, with the slug from the queue. Set `published` and `modified` to today. `publish.py` stamps them anyway.
- **Campaign name.** For a new guide, set `"campaign"` to a short readable name of at most 20 characters, lowercase words joined by hyphens, such as `car-journeys` or `christmas-toddlers`. It names the guide's App Store links in App Analytics, so never change it once the guide is live.
- **Length.** Four to seven sections, a lede that answers the question in two sentences, and four to six common questions in plain text.
- **Voice.** UK English. Warm and plain, for a tired parent. Short sentences. Practical lists where a parent will act on them. No filler and no hype. No colons, semicolons, dashes, hyphens, brackets, quotes or contractions in the copy. `lint.py` enforces this.
- **Kids Paint.** The app card `{{app}}` goes in once, between paragraphs of the section where Kids Paint honestly fits (the queue's `app_fit`). The end card is added automatically. Kids Paint may also be named in plain text where it is a natural example, two or three times at most, never as an advert. Every fact about it comes from the README's Facts section and nothing else. Do not mention Android.
- **Facts about anyone else.** These include Apple, the NHS, GOV.UK, the WHO, the CDC, the AAP and Development Matters. They come from pages you fetch and read today. Add new pages to `sources.json`, with a short key, the page's own title and its URL. List them in the guide's `sources`. Never state a number, age or rule you have not just read on the page.
- **Links.** Set `related` to two or three existing guides. Then add this guide's slug to the `related` list of at least two existing guides on the closest topics, and where a sentence in an existing guide would genuinely help a reader, link it there too (`<a href="../<slug>/">`). `check.py` fails a guide with fewer than two inbound links.
- **Home page.** It features 7 guides by hand in `../../index.html`, each by its title, and `check.py` allows 4 to 8. Do not add every guide there. Swap one only when Search Console shows the new guide outperforming one that is featured. When you change the title of a featured guide, change its home link text to match. `check.py` fails until they agree.
- **Sources.** If you correct a source's URL in `sources.json` and the page and facts are the same, change no dates.

## 4. Check it, then have it reviewed blind

```sh
cd kidspaint/guides/_source
python3 publish.py prepare <slug>
```

This dates the guide and writes its sitemap and `llms.txt` lines. It marks the queue entry done and runs `lint.py`, `build.py` and `check.py`. Fix anything it reports and run it again.

Then start one fresh subagent with the Agent tool, `model: "fable"` (Fable 5.2), as a blind reviewer. Give it only the following:

- The path of the built page.
- The target query.
- The README's Facts section, pasted in full.
- The path of `kidspaint/guides/_source/sources.json`.
- This brief: *"Review this guide as a strict editor and fact checker for a UK parenting audience. Open every source it cites and check each factual claim against it. Report claims that are wrong, unsupported, out of date or overstated, with the sentence and the source. Then report anything that would stop it being the most useful result for the query, any claim about Kids Paint beyond the facts given, and anything that reads as filler or AI writing. Do not edit files."*

Fix every factual finding and anything else that is right, then run `prepare` again. If there were factual findings, send the reviewer the changed sentences with SendMessage and ask it to confirm each fix against its source. If a factual finding cannot be resolved today, do not publish.

## 5. Publish

Stage exactly the files `prepare` listed under "stage exactly these files", by path. Leave anything it lists as not part of a guide run. Never use `git add -A` or `git add .`, and never stage `.DS_Store`.

```sh
cd ~/Developer/Projects/DevPulse/Website
git add <the listed paths>
git commit -m "<one sentence in the repo's style, such as: Kids Paint has a guide to car journey activities for kids>"
git push origin master
```

End the commit message with the co-author line your harness gives for commits. Then:

```sh
cd kidspaint/guides/_source
python3 publish.py live <slug>
```

This waits for GitHub Pages and checks that the page is live with its title. It submits `/sitemap.xml` to Search Console and records the page's index status in `log.md`. Google usually indexes a new page within a few days, helped by the links from guides it already knows. Search Console has no API for "Request indexing", and Google's Indexing API is only for job postings and livestreams, so neither is used.

## 6. If anything fails

Do not push anything half done. If `prepare` failed, it has already put the dates, sitemap and llms.txt back and left the queue alone. Move a new guide to `_source/drafts/<slug>.json` so the build ignores it, or save a refreshed guide there and restore the original. Restore every other tracked file you changed with `git checkout -- <path>`, and run `python3 build.py` so the pages match. If the queue already says `done` for today's entry, set it back to `next`. Add a line to `log.md`:

```
- <date> STOP <slug>. <what failed and what is needed>
```

If the guide was already pushed and only `publish.py live` failed, write the STOP line all the same, but do not revert anything, because the page is published. Then end the run. A day without a guide is fine. A wrong or broken page is not.

## 7. Report

Finish with three lines:

- The guide's title and live URL, or why nothing was published.
- The query it targets.
- Anything the developer must decide, such as a gated topic or a STOP.
