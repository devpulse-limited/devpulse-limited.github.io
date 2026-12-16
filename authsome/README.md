# AuthSome landing page

`https://devpulse.co.uk/authsome/`: a self-contained static page in the app's own look (no build step, no CDN, no
web fonts, no trackers, cookies or analytics). GitHub Pages serves each folder's `index.html`, so `/authsome`,
`/authsome/privacy` and `/authsome/support` work without `.html`.

| Path | What |
|---|---|
| `index.html`, `styles.css`, `script.js`, `accounts.js` | The page, kept short on purpose: the app's main screen, a six-row list of what it does, three captures and a footer. "How the home page works" below has the detail. |
| `privacy/`, `support/` | The privacy policy and the support page, as the app's sub-screens look: the system's grouped background with plain plates. They load no script. |
| `assets/` | `favicon.png` (64px), `header-logo.png` (102px, the header's logo on all three pages, shown at 34px and sharp on a 3x screen), `apple-touch-icon.png` (180px), `app-icon.png` (512px, named in the JSON-LD), `app-icon-112.png` (the About AuthSome box on the guides, shown at 56px) and `app-icon-256.jpg`, which the Apps page's card shows. The last three were made from the published icons with `sips`. |
| `assets/images/` | Captures of the app on iPhone (`shot-*.jpg`, 540 x 1173), taken with its screenshot Accounts, and `social-preview.jpg`, the link preview. The page uses `shot-personal`, `shot-work-list` (`shot-work-list-dark` when the device is in dark mode, each inside a link to its own file, with `styles.css` showing one of the two) and `shot-side-projects-dark`. Only files a page uses are kept here. Others can be captured again from the app. |

The Apps page (`../apps/index.html`) has AuthSome's card (`.as-feature`) and names it in its title and descriptions. Its JSON-LD entry for AuthSome carries the same `@id` as the home page's (`https://devpulse.co.uk/authsome/#app`), so the two describe one app. The card's turning colour and spheres rest while it is off screen. Its label and paragraph are full white with a soft shade behind the letters, because they can lie over the lightest sphere (`#9d6bff`), where white alone measures about 3.5 to 1. The shade is not counted in that figure.

## How the home page works

- **Header.** It sits outside `main`, laid over the top of the band (`.over-band`, with `--bar-height` keeping the
  band clear of it), so "Skip to content" passes it.
- **The screen.** The top of the page is a working copy of the Grid, following `docs/SPEC.md` in the AuthSome repo:
  the chosen Account and its 2FA code sit on a band in its Brand colour, the other Accounts are tiles below, and
  choosing a tile or a Profile recolours the whole screen. Violet is only the accent.
- **Colours.** They are worked out as the app works them out: `brandPalette` in `script.js` is a port of
  `BrandPalette.swift`, and the hero's shades, spheres, glow, faded logo and grain follow `HeroBackground.swift` and
  `GrainTexture.swift`, the icons `BrandIconView.swift` and the wash `AppBackground.swift`. If the app's numbers
  change, change them here too.
- **Changing colour.** The new colour fades in over the last, and a timer settles it as well as the end of the fade,
  so a browser that is not painting still ends on the chosen Account's colour and logo.
- **Screen readers.** The chosen Account's Issuer and Account name are a `role="status"`, written only when they
  change, so a screen reader hears the choice and not every new 2FA code.
- **2FA codes.** They are plain samples, one digit repeated (`111 111`, then `222 222`, round to `000 000`), that
  turn every 30 seconds with the countdown ring. Each Account starts from a digit of its own, its place in its Profile, so two services show different samples at the same moment. The page does not work real codes out. The ring is run down by the
  browser's own animation, not redrawn each frame, and steps once a second with Reduce Motion.
- **Links in the list.** The rows of What AuthSome Does link the words they already have to the guide or policy that says more. Each row is one line, and the page gets no new sections for this. Every question on the support page has an id made from its words, so reword a question and its links together. `check.py` finds a link whose id is gone.
- **No instructions.** The page says nothing about how to use the page itself. The screen can be tried without being told, and the visually hidden heading ("Sample Accounts") tells a screen reader the Accounts are samples.
- **On a phone** (760px and under) the chosen Account sits above the App Store badge, by `order` in `styles.css`,
  so the 2FA code is on the first screen. At 375 by 812 the 2FA code ends 491px down and the tiles start 652px
  down. Tab still reaches the badge before the Profile button there, as in the HTML. At 359px and under the header's links take less padding on all three pages, and on
  the home page the header also takes a little of the page's margin and its links are 14px, so the wordmark, which
  never shrinks, and the two links fit side by side. The line under the headline takes three lines at 375px. Each extra line pushes the 2FA code and the tiles down by 31px, so measure again if it changes.
- **Folder names** are `h3` headings, as in the app, under a visually hidden `h2` ("Sample Accounts") in the HTML.
- **Resting.** The spheres stop drifting while the band is off screen (`script.js` sets `resting` on `.band`).
- **Room kept for the script.** `.account:empty` and `#tiles:empty` in `styles.css` hold the height of what
  `script.js` draws there, so the page below does not move down when it arrives. `#tiles` must stay empty in the
  HTML, with nothing between its tags. The tiles' heights (one for the phone layout, one for the wider one) were
  measured for the first Profile, so measure again if its Accounts or Folders change.
- **Without `accounts.js`**, if it fails to load, `script.js` sets `no-demo` on the page, which then stands as it
  does without scripts, and puts an iPhone capture in itself. The App Store badge is a plain link, so it works either way.
- **Without scripts** an iPhone capture (`shot-personal.jpg`) stands in for the tiles, the pitch stands in one column
  and the App Store badge is a label on glass, not the black button. Those styles are a `<noscript><style>` in the
  head of `index.html`, not in `styles.css`, so none of it shows for a moment before the scripts run.
- **Contrast on the band.** The Brand's own shades hold white text to 3 to 1 (black text to 4.5 to 1), which is
  enough for large text only, and the glow in the top corner lightens them further, at any width. So the line under the headline
  is 24px, which counts as large text, the headline has a soft shade behind white letters, and the header's
  wordmark and links sit on glass. The chosen Account's name and the Next line are small text with no glass, so
  they keep the whole text colour. In the dark the Next line is at .9 strength until its last five seconds, which
  still measured above 4.5 to 1 there. In the light .9 measured under it, so it is not used. Folder headings on the
  wash are the text colour at three quarters strength, because the muted grey measured under 4.5 to 1 in the light.
- **Captures.** The three sit three across at every width, in line with the list above them. On a phone they are a
  strip to glance at, which keeps the page short there, and each one is a link that opens it at full size, and says so in hidden text for a screen reader. They have no captions, as the pictures show what they are, and each has `alt` text.
- Text is the system font, and light or dark follows the device.

## Guides

`guides/` holds the guides: one page per search query ("Do Authenticator Apps Transfer to a New iPhone?"), written
to be found on Google and quoted by AI assistants, with a box about AuthSome where the reader finishes. The search
data that says what to write next comes from Google Search Console (the `sc-domain:devpulse.co.uk` property).

- **Source.** `guides/_source/content/*.json` holds each guide's text, and `guides/_source/build.py` renders them
  into `guides/<slug>/index.html` and the index. Change a content file, never the rendered page, then run
  `python3 lint.py && python3 build.py` in `_source`. The rendered pages are committed, so the site still has no
  build step. GitHub Pages does not publish a folder whose name begins with an underscore.
- **Shared pieces.** `guides/_source/sources.json` holds each source's one name and URL, and a guide lists sources
  by key. Guides say "secret key" and "entry" for other apps. "Secret" on its own, and "account" meaning a
  service the user added, are AuthSome's words. A guide that uses either word explains it in a sentence of its own, where the word is first needed and
  never inside a warning or a one line answer, and marks that first use `<dfn>secret key</dfn>` or
  `<dfn>entry</dfn>`. The build fails if the word is used with no such mark, or before it. A guide that can do
  without the word "entry" ("each service you added") should. The build also checks the punctuation of the
  rendered pages and the lengths of titles and descriptions, and writes nothing if it finds a problem.
- **Cautions.** The one paragraph that warns before a step that could lock a reader out is written
  `<p class="caution">`, and the build sets it on a plate with the label Caution and `role="note"`
  (`.caution` in `guides.css`). One a guide at most, and none where no step can lock anyone out.
- **Section ids** come from the heading's words. Give a section an `"id"` in its content file when another page
  links to it, so rewording the heading does not break the link.
- **More Guides** under a guide lists only its `related` guides, then a link to the index.
- **Adding a guide.** Add a content file (copy an existing one for its shape), link to it from at least two
  guides that already get visits, in their text or their `related` list, then run `python3 publish.py prepare <slug>`
  in `_source`. It dates the guide, gives it the next `order`, writes its line in `/sitemap.xml` and under "AuthSome
  Guides" in `/llms.txt`, and runs the three scripts. After the push, `python3 publish.py live <slug>` waits for the
  page and submits the sitemap to Search Console.
- **One guide a day.** A scheduled Claude task (`authsome-daily-guide`) follows `guides/_source/DAILY.md` once a
  day: it reads Search Console, takes a query from there or the next entry in `queue.json`, writes or refreshes one
  guide, has it fact checked by a reviewer that sees only the page, and publishes it. `log.md` has a line for each
  day. The Kids Paint guides have a run of their own in this repo, and each run stops if it finds the other's
  changes uncommitted, so both leave the tree clean. To pause it, turn the task off in the app's Scheduled list.
- **`check.py`** (`python3 check.py` in `_source`, plain Python, nothing to install) checks what is kept in step
  by hand, and changes nothing: the copy rules on the home, privacy and support pages and the Apps card, every
  JSON-LD block, titles and descriptions, the support page's `FAQPage` against its questions, canonical addresses
  against the sitemap and its dates, the guides' lines in `/llms.txt`, that every guide is linked from two others, the one sentence about the app on the home
  page, its social description and the Apps card, and every link and file inside the site. Run it after any change
  to those pages: `python3 lint.py && python3 build.py && python3 check.py`.
- **Rules.** A guide answers one question, in its first two sentences, for someone who never installs AuthSome.
  A fact about another company's app comes from that company's own pages, read on the day, and is listed under
  Sources. Where a maker does not document something, the guide says so. Nothing claims testing that did not
  happen. A step that could lock a reader out has a warning before it. The Copy rules below apply, and a product or
  menu name keeps the punctuation its owner gives it. `lint.py` checks the punctuation.
- **Keeping them true.** Other companies change their apps. When a guide's facts are checked again, change its
  `modified` date, and its `lastmod` in the sitemap. The byline shows that date as "Facts last checked". An App
  Store privacy label is read in a browser, on the app's UK page, since a text fetch does not show it reliably.
- **Links both ways.** The About AuthSome box links to the App Store and the home page, and three support
  answers link to the guide that is the long form of the same answer. Keep those in step when a guide is renamed.
- **The App Store link.** The About AuthSome box's button goes to the App Store (`STORE` in `build.py`), and `APP`
  there carries the same `offers` as the home page.

## Facts for guides

What a guide may say about AuthSome. The lines come from `/llms.txt` and from `docs/SPEC.md` in the AuthSome repo,
and were read against the spec on 9 December 2026. A guide says nothing about AuthSome that is not here or plainly
in the spec. When the app changes, change this section, `/llms.txt` and the pages together.

- **What it is.** A free authenticator app for iPhone and iPad, made by DevPulse in the UK. One app for
  both. It makes 2FA codes on the device. It is on the App Store now.
- **Price.** Free. No ads, no subscription, no purchases, and no sign up.
- **Devices.** iOS 26 or iPadOS 26, or later.
- **No native Mac version yet.** The App Store has no macOS version of AuthSome, as the developer confirmed on
  16 December 2026. A Mac with macOS 26 or later and an Apple M1 chip or later can install the iPad app, which the App
  Store labels as not verified for macOS. The spec and the app's code describe a native Mac app with a menu bar panel.
  Claim none of that until the developer says it is live, then change the places listed under "The same facts in
  several places", the support page and the guides together.
- **Profiles and folders.** Each profile, such as Personal or Work, holds its own accounts, and the user sees only
  the profile they are in. Inside a profile, accounts can be sorted into folders.
- **Adding an account.** Scan a QR code with the camera, choose an image of a QR code from Photos or Files or paste
  one, paste a setup link, or type the setup key.
- **2FA codes.** Standard time based codes (TOTP) and counter based codes (HOTP), of 6, 7, or 8 digits. It shows
  a countdown, and can show the next 2FA code. It does not make Steam Guard codes.
- **Import.** Google Authenticator's export QR codes, scanned or read from screenshots, including an export split
  over several codes. A 2FAS backup file with no password. An Aegis backup file, plain or encrypted. A text file of
  otpauth setup links. An AuthSome backup. Nothing else, so not Authy, Microsoft Authenticator, Ente Auth, Proton
  Authenticator, 1Password, or Bitwarden.
- **Export.** A file protected with a password, holding everything, or a plain list of otpauth setup links behind
  a warning. Either asks for Face ID, Touch ID, or the passcode first.
- **Backup and sync.** Accounts back up privately to the user's own iCloud and appear on their other devices signed
  in to the same Apple Account. Everything the user adds is end to end encrypted, including secrets and recovery
  codes. Apple cannot read it and neither can DevPulse. With iCloud off the app still works, on that device only.
- **AutoFill.** It suggests the 2FA code above the keyboard when a sign in page asks for one, and the user confirms
  with Face ID or Touch ID.
- **Lock.** The app is locked, and opens with Face ID, Touch ID, or the device passcode.
  Secrets are kept in the device Keychain.
- **Recovery codes.** A service's recovery codes can be kept with its account. Seeing them needs Face ID, Touch ID,
  or the passcode each time.
- **Recently Deleted.** A deleted account stays there for 30 days.
- **Privacy.** AuthSome collects nothing. No servers of its own, no tracking, no code from other companies.
- **Languages.** 44.
- **What it does not have.** No native Mac, Android, Windows, or Apple Watch version, no widgets, no push sign in approvals, and
  no sync with Android. It keeps no passwords or passkeys, as the spec describes neither.

## Being found

- **Search engines.** Each page has its own title, description, canonical URL, Open Graph tags and JSON-LD: the home
  page describes the app (`SoftwareApplication`, with its features and screenshots), the support page lists its
  questions (`FAQPage`, made from the questions on the page, so change both together, and `check.py` says when
  they differ). The privacy and support pages carry breadcrumbs that start at AuthSome, as the guides' do, and show
  the same trail above their heading (`.trail` in `styles.css`). The home page is the root of that trail, so it
  has none. The `FAQPage` holds every question on the support page, with each answer's text exactly as shown.
  DevPulse is the same `Organization` node, with its logo, on every page, and every page links to `/llms.txt`.
  Titles have no closing full stop and fit 60 characters, and descriptions fit 155.
  The site-wide `/sitemap.xml` lists these pages and `/robots.txt` points to it. Update a page's `lastmod` there,
  and `dateModified` in its JSON-LD (all three pages have one, on the `WebPage`), when its text changes.
- **The same facts in several places.** What the app is and the devices it needs are written by hand in
  `index.html` (the pitch, the meta and social descriptions and the JSON-LD), `guides/_source/build.py` (`ABOUT`,
  `ABOUT_SHORT` and `APP`), `/llms.txt` and the Apps page (the card and its JSON-LD entry). Change all four together.
  The pitch's second sentence, "Free for iPhone and iPad.", appears word for word in the social descriptions and the
  Apps card (`check.py` compares them). The pitch must stay at
  least two sentences, as `check.py` compares what follows its first full stop. The JSON-LD says the same at more
  length, says "the short codes" and spells out two factor authentication for search engines. The devices are
  always written "iOS 26 or iPadOS 26, or later".
  The home page's `featureList` names only what the visible list says.
- **AI agents.** `/llms.txt` at the site root is a plain summary of DevPulse's apps with AuthSome's facts in full
  (price, platforms, features, privacy, status), and the date those facts were last checked, which changes when
  they are checked again. Keep it true: it is what an agent will quote. It follows the
  llms.txt layout: prose and plain bullets come before the first `##` heading, and each `##` section holds only
  links, so AuthSome's facts sit at the top and "## AuthSome" lists its three pages.

## The App Store link

AuthSome is on the App Store at `https://apps.apple.com/app/authsome-2fa-authenticator/id6835941768`. The address
has no country in it, so each visitor lands in their own country's store. Keep it that way.

- It is written by hand in `index.html` (the badge and the app's JSON-LD, as `offers`, `installUrl` and `sameAs`),
  `guides/_source/build.py` (`STORE`), `/llms.txt`
  and the Apps page's JSON-LD entry. Change them together.
- The home, privacy and support pages carry the Smart App Banner (`<meta name="apple-itunes-app">`), which Safari
  on iPhone and iPad shows above the page.
- The App Store listing needs the privacy policy URL (`https://devpulse.co.uk/authsome/privacy/`) and the support
  URL (`https://devpulse.co.uk/authsome/support/`).

## Keep in step with the app

- **Privacy.** The policy and the home page's Free and Private row ("Nothing collected") say what the in-app Privacy page says (SPEC §4.14 and §5):
  nothing is collected, and usage notes stay in the system log. The policy also says DevPulse runs no servers. If an analytics provider is ever chosen (ADR 0012),
  update `privacy/index.html` and its date, and the Free and Private row on the home page, before that version ships.
- **Facts quoted on the pages**: iOS and iPadOS 26 (the home page's footer, and the support page), no
  Android or Apple Watch version (the support page), 44 languages (`/llms.txt` only), Face ID or Touch ID to
  confirm AutoFill, the lock with Face ID, Touch ID or the passcode, 30 days in Recently Deleted, the five seconds before the next 2FA code is copied, the
  import sources (Google Authenticator, 2FAS, Aegis, setup links, AuthSome backups), and, on the support page, how a
  2FA code is copied in the Grid and the List, and recovery codes kept in the Account details.
- Only what v1 has is claimed. No native Mac app, Apple Watch, Android or widgets.

## Copy rules

- Use the app's vocabulary from `GLOSSARY.md` in the AuthSome repo (account, profile, folder, issuer, secret,
  brand, website, theme). App words are lowercase in sentences, headings are Title Case ("How Do I Add an
  Account?"). Capitals stay only at the start of a sentence, for names (AuthSome, Apple Account, Face ID, a profile
  called Personal or Work) and for the label of a screen, button, or field quoted from the app (Recently Deleted,
  New Profile, Import Accounts, Recovery codes). Sentences say "2FA codes", not "Codes".
- Every list of three or more takes a comma before its last "and" or "or": "iPhone, iPad, and Mac", "Face ID,
  Touch ID, or your passcode". `lint.py` flags the lists the pages repeat most when the comma is missing.
- As on the other DevPulse pages, copy uses only commas, full stops, question marks and exclamation marks (no colons,
  semicolons, dashes, hyphens, apostrophes or contractions), apart from email addresses and URLs. So it is "end to
  end encrypted" and "sign in page". Headings are in title case, on all three pages and including the support
  page's questions ("How Do I Add an Account?"). The one exception is the home page's headline, "Awesome 2FA without
  the faff", which is a slogan in sentence case with no full stop. The social preview image still shows the old
  tagline, "Every 2FA code in its place.", until it is redrawn.
- Keep it short and to the point. Say a thing once, on the page where it belongs, and never explain how to use the
  site itself (no "try it", no notes on how to read a page). The app's words need not be defined on every page that uses them. Where a
  support answer needs one, a few words in the answer are enough. Visible text says "2FA" and need not spell out two
  factor authentication. The structured data spells it out for search engines. A folder is a "section" of a
  profile, never a "group", as `GLOSSARY.md` asks.
- On the support page the `+` button is a `kbd`, so the symbol does not read as punctuation. The names of controls
  (Scan QR Code, Set Up Codes In, Move to) are plain text with their own capitals.
- "Account" is never used for a sign up, since an account is a service the user added. Say "sign up". Another
  company's product keeps its name (Apple Account, Google Account, Proton Account).
- The support page's headings are all questions, because each one is a `Question` in the `FAQPage`.
- The home page's rows began as the app's own sentences (onboarding, AutoFill setup and the Privacy page) and were
  rewritten for a visitor who has not installed it yet. They need not match the app's wording, but every fact in
  them must stay true to `docs/SPEC.md`.
- The live screen shows real services with their logos, the same Accounts as the app's screenshots (`accounts.js`,
  made from `ScreenshotAccounts.swift` and the app's Brand catalogue, whose logos are Simple Icons, CC0; no script
  that makes it is kept in either repo, so when the app's screenshot Accounts change, copy each Account's Issuer,
  Account name and Folder from that file, and its Brand's colour and logo path from the catalogue). CC0 covers
  the drawings, not the trademarks, so the footer says AuthSome is not affiliated with the services shown. Keep that line while any service is shown, and drop a service from `accounts.js` if its owner asks.
