# The daily AuthSome guide

This is the whole job for one run. A scheduled Claude task runs it once a day, starting with no memory of earlier runs, so everything it needs is here, in `queue.json`, and in `../../README.md` (Guides, Facts for guides, Copy rules).

The aim comes from a growth method that works for small apps. The App Store favours old, big apps, but people also search Google for help with 2FA codes. Each day, publish one guide that answers one search people actually make, well enough to deserve the top result, or make an existing guide better. Link to it from guides that already have readers. The box about AuthSome sits where a reader finishes. Publish one good guide a day, never a batch. A day with nothing good to publish is a day off, not a day to pad.

Work in `~/Developer/Projects/DevPulse/Website`. The AuthSome app's own repo, `~/Developer/Projects/DevPulse/TwoFactorAuth`, is read only for this job. Never change a file there.

## 1. Start clean, and leave clean

First, one guide a day. If `log.md` already has a line starting with `- <today's date>` that is not a STOP line, today's guide is done. End the run and report that. A run that was missed while the Mac was asleep may start late, and that is fine, but never publish twice in one day.

```sh
cd ~/Developer/Projects/DevPulse/Website
git status --porcelain | grep -v '\.DS_Store$' || true
```

The Kids Paint guides share this repo, `sitemap.xml` and `llms.txt`, and have a daily run of their own. The working tree may show `.DS_Store` files and a change to `kidspaint/guides/_source/log.md`, which that run leaves on purpose. No output at all is also fine.

- **Other changes under `kidspaint/`, or to `sitemap.xml` or `llms.txt`**, mean the Kids Paint run is at work right now. Wait for it with the command below, which looks every 30 seconds for up to 40 minutes. A plain `sleep` may be refused, and the command may need to run in the background if your commands have a time limit. If it prints `still busy`, end the run and report it. Write nothing, not even a STOP line.

```sh
for i in $(seq 1 80); do n=$(git status --porcelain | grep -v -e '\.DS_Store$' -e ' kidspaint/guides/_source/log.md$' | wc -l | tr -d ' '); [ "$n" = 0 ] && { echo clean; break; }; perl -e 'select(undef,undef,undef,30)'; done; [ "$n" = 0 ] || echo "still busy"
```

- **Changes only to AuthSome's own guide files** (under `authsome/guides/`, with AuthSome lines in `sitemap.xml` or `llms.txt`), and none of Kids Paint's, are what an earlier AuthSome run left when it ended part way, for example at a usage limit. Left alone they would stop both runs every day. Clear them with the command below, then commit and push exactly the files it lists, as in step 6, and carry on with today's run. It loses nothing. A new guide is kept in `drafts/`, and changes to live guides are kept beside it as a patch.

```sh
cd ~/Developer/Projects/DevPulse/Website/authsome/guides/_source && python3 publish.py recover
```

- **Any other change** means someone is mid change. End the run and report what was there. Write nothing, and never tidy someone else's changes.

Once the tree is clean:

```sh
git pull --ff-only origin master
```

If the pull is not a fast forward, end the run and report it, writing nothing.

This run must also leave the tree clean, because the Kids Paint run stops when it finds a change here that is not its own. So everything this run writes is either committed and pushed or put back before it ends. Steps 5 and 6 say how.

If `_source/drafts/` holds a guide from a failed run (ignore `.gitkeep`), finish that one today instead of starting a new one. Move it back to `content/` with plain `mv`, not `git mv`. The last STOP line in `log.md` says what it still needs. A `drafts/<date>-unfinished.patch` holds a refresh that an earlier run did not finish. Read it for what was being changed, do that guide's refresh today from its sources, and remove the patch with `git rm` in the same commit.

## 2. Choose today's work, with Search Console

```sh
gum read searchconsole.searchanalytics.query --output json --args '{"siteUrl":"sc-domain:devpulse.co.uk","body":{"startDate":"<28 days before yesterday>","endDate":"<yesterday>","dimensions":["query","page"],"rowLimit":1000,"dimensionFilterGroups":[{"filters":[{"dimension":"page","operator":"contains","expression":"/authsome/"}]}]}}'
```

The site is new and its numbers are small, so the thresholds are low. Choose in this order.

1. **New from Search Console.** A query, or a group of queries that mean the same thing, with 5 or more impressions that no guide answers, and that passes the queue's rules. If it is in `queue.json` already, take that entry. If not, add an entry and write it.
2. **Refresh from Search Console.** A query with 10 or more impressions, no clicks, and a position from 4 to 30, shown for an existing guide that does not plainly answer it. Improve that guide today. Skip a guide that `log.md` shows was refreshed in the last 14 days.
3. **A queued refresh, on Sundays only.** The first `refresh` entry in `queue.json` with no `done` date.
4. **The queue.** The first entry in `queue.json` with status `next`. Skip entries marked `gated`, `done` or `skipped`. Obey an entry's `not`, which may say to refresh an existing guide in place of writing a new one.

Before writing, search for the query and read the top three results that are articles, skipping store listings and forum threads. Your search tool may not show UK results, so add uk to the query if the results look American. Today's guide must be more useful than they are. It should be more direct, more accurate, better sourced, and current. If it cannot be, mark the entry `skipped` with the reason and take the next one.

## 3. Write the guide

Read two existing content files first, for example `content/authenticator-app-on-two-devices.json` and `content/export-google-authenticator-to-another-app.json`, and match them. Read the format at the top of `build.py`, the copy rules in `lint.py`, and the Guides, Facts for guides and Copy rules sections of `../../README.md`.

- **Where it goes.** One file, `content/<slug>.json`, with the slug from the queue. A slug never changes once it is live. `publish.py` sets the dates and the order.
- **A refresh.** A guide's `modified` date is shown to readers as "Facts last checked". So a refresh always means opening every source the guide lists, today, and correcting anything that has changed, as well as the change the queue or Search Console asked for. To change a title, change `title` (the H1) and `meta_title` together unless the title is over 60 characters.
- **Length.** Three to six sections. A lede that answers the question in its first two sentences. Three to five common questions in plain text, each saying something the body has not said in the same words. 600 to 1,100 words is typical. Shorter and complete beats longer.
- **Voice.** UK English. Plain words, short sentences, second person. Steps go in `<ol>`. No filler, no hype, no "in this guide". Only commas, full stops, question marks and exclamation marks. No colons, semicolons, dashes, hyphens, brackets, quotes, apostrophes, or contractions. A product or menu name keeps its owner's spelling, and a new one with a mark in it is added to `ALLOW` in `lint.py`, which is then one of the files to stage by hand. Headings are in Title Case. Sentences say "2FA codes", never "codes" alone. Every list of three or more takes a comma before its last "and" or "or".
- **Words.** Say "secret key" and "entry" for other apps, each explained once inside `<dfn>`, as `build.py` requires. AuthSome's own words (account, profile, folder, secret) are lower case and kept for sentences about AuthSome.
- **Facts about anyone else.** Apple, Google, Microsoft, Twilio, 2FAS, Ente, Proton, a service such as GitHub, or a security body. They come from that organisation's own pages, fetched and read today. Add each new page to `sources.json` with a short key, the page's own title in the site's punctuation, and its URL, and list the keys in the guide's `sources`. Never state a menu name, step, date, price, or limit you have not just read on the page. Where a maker does not document something, say so, and tell the reader how to check. Quote no more than a few words from any source.
- **What cannot be claimed.** Nothing was tested. Never write "we tested" or "in our tests", and give no ratings or user counts. A fact that only a real device could confirm is left out. An App Store privacy label is stated only if you read it in a browser on the app's UK page today. A text fetch does not show it reliably, so without a browser, leave it out.
- **AuthSome.** The guide must fully answer the question for someone who never installs AuthSome. Other apps are named fairly, with no scoring and no running them down. AuthSome appears where it is an honest answer, in at most one section (the queue's `app_fit`) and a sentence or two elsewhere. Say where it cannot help. Every fact about it comes from the README's Facts for guides section. If that section does not cover something, read `~/Developer/Projects/DevPulse/TwoFactorAuth/docs/SPEC.md`, and if the spec does not plainly say it either, leave it out. The page already ends with a box about AuthSome, so write no sales ending.
- **Safety.** Where a step can lock someone out (deleting an app, wiping an old phone, turning 2FA off), warn before the step in the guide's one `<p class="caution">`, and tell the reader to keep the old device until every service works on the new one.
- **Links.** Set `related` to two or three existing guides. Then add this guide's slug to the `related` list of at least two existing guides on the closest topics, and where a sentence in an existing guide would genuinely help a reader, link it there too (`<a href="../<slug>/">`). `check.py` fails a guide that fewer than two other guides link to. Adding a link to another guide does not change that guide's `modified` date.

## 4. Check it, then have it reviewed blind

```sh
cd authsome/guides/_source
python3 publish.py prepare <slug>
```

This dates the guide and writes its sitemap and `llms.txt` lines. It runs `lint.py`, `build.py` and `check.py`, marks the queue entry done, and adds today's line to `log.md`. Fix anything it reports and run it again. It refuses a second guide in one day. It also refuses to start while the Kids Paint run has changes uncommitted, so that neither run carries the other's lines. Wait as in step 1 and run it again.

Then start one fresh subagent with the Agent tool as a blind reviewer. It must not see this file or your notes. Give it only the following:

- The path of the built page, `authsome/guides/<slug>/index.html`.
- The target query.
- The README's Facts for guides section, pasted in full.
- The path of `authsome/guides/_source/sources.json`.
- This brief: *"Review this guide as a strict editor and fact checker. Open every source it cites and check each factual claim against it. Report claims that are wrong, unsupported, out of date or overstated, with the sentence and the source. Then report anything that would stop it being the most useful result for the query, any step that could lock a reader out with no warning before it, any claim about AuthSome beyond the facts given, any unfair statement about another app, and anything that reads as filler or AI writing. Do not edit files."*

Fix every factual finding and anything else that is right, then run `prepare` again. If there were factual findings, send the reviewer the changed sentences with SendMessage and ask it to confirm each fix against its source. If a factual finding cannot be resolved today, do not publish. Go to step 6.

## 5. Publish

Stage exactly the files `prepare` listed under "stage exactly these files", by path, plus `authsome/guides/_source/lint.py` if you added a name to `ALLOW`. Leave anything it lists as not part of a guide run. Never use `git add -A` or `git add .`, and never stage `.DS_Store`.

```sh
cd ~/Developer/Projects/DevPulse/Website
git add <the listed paths>
python3 authsome/guides/_source/publish.py staged
git commit -m "<one sentence in the repo's style, such as: AuthSome has a guide to scanning a QR code on the same phone>" -- <the listed paths>
git push origin master
```

Commit only if `staged` says every staged file is part of an AuthSome guide run. The Kids Paint run shares this repo's index, so if `staged` names anything else, do not commit. Wait as in step 1 and look again. Naming the paths after `--` in the commit keeps anything else out of it.

End the commit message with the co-author line your harness gives for commits. If the push is refused because the Kids Paint run pushed first, run `git pull --rebase --autostash origin master` once and push again. If that rebase has a conflict, run `git rebase --abort`, then `git reset --soft HEAD~1` to take the commit apart again, and go to step 6.

Then:

```sh
cd authsome/guides/_source
python3 publish.py live <slug>
```

This waits for GitHub Pages and checks that the page is live with its title and date. It submits `/sitemap.xml` to Search Console and prints the page's index status. It changes no file. Search Console has no API for "Request indexing", and Google's Indexing API is only for job postings and livestreams, so neither is used.

Finish with `git status --porcelain | grep -v '\.DS_Store$'`. It must show nothing of this run's.

## 6. If anything fails

Never push anything half done, and never leave a change behind.

**Before the commit.** One command undoes the run.

```sh
cd ~/Developer/Projects/DevPulse/Website/authsome/guides/_source
python3 publish.py stop <slug> "<what failed and what is needed>"
```

It keeps a new guide as `drafts/<slug>.json`, out of the build, and puts a refreshed guide back as it was. It restores the queue, the log and the built pages, takes only AuthSome's own lines back out of `sitemap.xml` and `llms.txt`, rebuilds, and adds a STOP line to `log.md`. `sources.json` is left as you changed it, because the draft lists its new sources by key.

Then commit and push exactly the files it lists, so the tree is clean and tomorrow's run can pick the draft up. They are the log, and for a new guide the draft and `sources.json`.

```sh
cd ~/Developer/Projects/DevPulse/Website
git add <the listed paths>
python3 authsome/guides/_source/publish.py staged
git commit -m "AuthSome's daily guide stopped, <slug> is kept as a draft" -- <the listed paths>
git push origin master
```

`_source` is not published, so a draft there is not on the site. If even this push fails, leave the commit in place, unpushed, and say so in the report.

**After the push**, if only `publish.py live` failed, the page is published. Revert nothing, write no STOP line, and say in the report what `live` printed.

Then end the run. A day without a guide is fine. A wrong or broken page is not.

## 7. Report

Finish with three lines:

- The guide's title and live URL, or why nothing was published.
- The query it targets.
- Anything the developer must decide, such as a gated topic, a fact that needs a real device, or a STOP.
