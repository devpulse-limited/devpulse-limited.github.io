# Office Meltdown site

`https://devpulse.co.uk/office-meltdown/`: self-contained static pages in the game's own look (no CDN, no trackers,
cookies or analytics, local fonts). GitHub Pages serves each folder's `index.html`, so `/office-meltdown`,
`/office-meltdown/privacy`, `/office-meltdown/terms`, `/office-meltdown/support` and `/office-meltdown/guides` work
without `.html`. The game is not playable on the site: the owner does not want that.

| Path | What |
|---|---|
| `index.html` | The home page, kept short on purpose. On a phone the game comes first: the name, the gameplay clip filling most of the first screen, one line and the See How It Plays button, which scrolls to the next band. Then how it plays in three panels, each with one link to a guide or to the bosses, the ten staff (a strip that slides sideways on a phone, each with a line on how they play), the five bosses, five screenshots in a strip of one height (the two landscape ones share a column), and one closing band with the coming soon card, the next step (the beginner guide) and three questions. One or two short lines a section. It is about 4,800 px tall at 390 px wide and 5,600 px at 1280, and should stay there. The words no ads appear twice on it at most, which the build also checks. The words coming soon appear twice on it, in the hero stamp and in the closing band, and the build fails on a third. The detail lives in the guides. |
| `privacy/`, `terms/`, `support/` | The privacy policy, the terms of use and the support page, in the same design. |
| `guides/` | The guides index and fifteen guides, each in its own folder. Five are general (`kind` is `wider`: what a twin stick shooter is, portrait or landscape and touch controls, kiting, choosing upgrades, getting better) and lead the index in their own group. Ten are about the game (beginner tips, characters, bosses, upgrades, coins and the Shop, Overtime, weapons, enemies, missions, areas). The index lays each group out so no row is left part full, which `build.py` asserts by count (five and ten): change the `lead-one` and `lead-two` grids in `styles.css` if the counts change. |
| `styles.css`, `script.js` | One stylesheet and one small script for every page. Both are written by `build.py` from the readable copies in `_source/` with comments and spare white space taken out, so edit `_source/styles.css` and `_source/script.js`, never these. The script reveals panels on scroll, plays the hero clip only while it is on screen (and never by itself under reduced motion, data saver or a 2g connection, which a small inline script on the home page decides before the clip can load), runs the Pause clip button (which stops the clip, the rays and the word bursts together), the previous and next buttons of the screenshot strip, gives a strip or table marked `data-scroll` a tab stop and a label only while it is cut off, keeps one question open at a time and folds the list of sections shut on a phone. Every page reads fully without it. On a wide screen the list of sections is a rail that stays beside the page. |
| `assets/images/` | Art captured from the game itself: screenshots in portrait and landscape, the ten staff (`staff-*.webp`, each cut out and set on a flat tint of their own with halftone dots, 480 px square), the five bosses, the nine kinds of staff you fight, three larger pieces for the top of the privacy, terms and support pages (`art-*.webp`), the four areas, the four office guns, three comic strip panels, a thumbnail (`thumb-*.webp`) and a 1200 x 630 share card (`og-*.jpg`) for each guide, the poster of the hero clip and the main social preview. |
| `assets/video/` | A 28 second silent clip of real play for the hero, 16 shots of 1.0 to 2.5 seconds, 720 x 1566 at 30 fps. `hero-play-av1.webm` (AV1, 2.14 MB) is listed first and `hero-play.mp4` (H.264, 2.93 MB) is the fallback. It loops without a visible join. |
| `assets/app-icon*.png`, `assets/favicon.png`, `assets/apple-touch-icon.png` | The game's icon (`godot/icon.png`) at the sizes the pages use. |
| `assets/fonts/`, `assets/licences/` | Bangers and Figtree (SIL OFL 1.1), as in the game, with their licence files. The fonts are TTF only, both with `font-display: swap`, and only the display font is preloaded. Converting them to WOFF2 needs fontTools with brotli, which was not installed when this was last built. |
| `_source/` | What the pages are built from, and this file. See the note on publishing below. |

### Is `_source/` published?

The repository has no `.nojekyll` and no `_config.yml`. If GitHub Pages builds the site with Jekyll (its default
when it deploys from a branch), folders that start with an underscore are left out, so `_source/` is not served.
If Pages is ever switched to a GitHub Actions deploy that uploads the folder as it is, or a `.nojekyll` file is
added, `_source/` would be served. Nothing in it is secret, but check `https://devpulse.co.uk/office-meltdown/_source/build.py`
returns 404 after any change to how the site is deployed.

## The pages are generated

Every HTML file here is written by `_source/build.py`, so the header, footer, metadata and JSON-LD are the same
everywhere. Do not edit the HTML by hand, it will be overwritten.

```sh
cd office-meltdown/_source
python3 build.py --check   # only runs the copy rules
python3 build.py           # runs the copy rules, then writes every page
```

- `build.py` holds the page shell, the home page, privacy, terms and support.
- `guides.py` holds the guides. To add one, add an entry to `GUIDES` with its own `art` (a key in `GUIDE_ART` in
  `make_assets.py`, which makes its thumbnail and share card), its own `promo` line and its own lead image,
  link to it from at least two other guides (`related`), rebuild, then add its address to `/sitemap.xml` and
  its line to `/llms.txt`. The build fails if two guides share a promo line or a figure. Tables with four or
  more columns fold into short entries on phones (the row's name, then its cells run on as labelled text), tables with three or fewer stay as tables. A general guide is 700 to 1,100 words, names no other game, and uses Office Meltdown as its only worked example. Guides are published
  by hand. Nothing here runs on a schedule.
- `facts.json` is written by `read_facts.py` from the game's code, never by hand:

  ```sh
  python3 read_facts.py <path to godot folder>
  ```

  It reads `SHOP`, `UPS`, `EVOS`, `BOSSES`, `WEAPONS`, the enemy table and the wave order in `scripts/game.gd`,
  `HERO_TRAITS` and `HERO_JOBS` in `scripts/hud.gd`, `LIST` in `scripts/missions.gd`, the area names and rules,
  each character's hearts and speed, and a set of single numbers (`NUM`: seconds of Overtime, coffees needed,
  combo step and timers, coins for a boss and for the CEO, how often upgrades and bosses come, and so on). Each
  single number is found by a pattern, and the script stops with an error if a pattern no longer matches, so a
  change in the game cannot slip through as a stale number. Every count, price, table and number in a sentence
  is read from this file. When the game changes, run `read_facts.py`, rebuild, then read the pages: `build.py`
  has a few asserts that fail if a hand written sentence disagrees with the facts, but sentences that describe
  behaviour (how a boss attacks, what an area does) are still written by hand.
- Each guide says "Written before release, numbers may change." under its byline. Remove that line at launch.
- `assets.json` is written by `make_assets.py` and gives `build.py` the image sizes.

## Facts and what not to say

- The game is not released. The site says "Coming soon to iPhone and Android" and nothing more: no price, no
  store badges or links, no release date, no email sign up, and it never says or hints what the game costs.
  "Coming soon" is a badge, never a button. Say "no purchases inside the game" and "sells nothing inside the
  game", not "nothing to buy" or anything about real money. The price is only mentioned on the support page, which says
  it has not been announced yet.
- The JSON-LD describes the game as a `VideoGame` only, with no `offers`, `installUrl`, rating or operating
  system version. `FAQPage` is only on the home page and on guides whose questions add something the page does
  not already say. The home page also carries a `VideoObject` for the clip (`CLIP_DATE` and `CLIP_SECONDS` in
  `build.py`: change them when the clip changes). Breadcrumbs run DevPulse, Apps, Office Meltdown.
- No invented numbers, ratings, reviews, awards or download counts.
- The game has no ads, no purchases, no accounts, no network code and collects no data. Unlike the other games on
  this site, "no ads" is true here and is a selling point, so the pages say it.
- The cast is described by name, job and how each plays. Nothing about how anyone looks, and no jokes about where
  anyone is from. Image alt text follows the same rule and says who it is and how they play ("Dave, Accounts. Good at
  everything.").
- No other games, films, brands or companies are named. The five general guides give advice for any twin stick
  shooter and use Office Meltdown as the only example. The exceptions are the privacy policy and terms,
  which have to name GitHub Pages as the host, Apple and Google, the App Store and Google Play, and the
  Information Commissioner's Office.
- In its code the game still uses the toy names it started with (tock, zip, brick, scrap, battery, overwound,
  nails, king). None of them may reach a page, an alt text or a file name. `build.py` maps them to the names
  players see and its lint fails on them.

## Copy rules

Copy uses commas, full stops, question marks and exclamation marks. No colons, semicolons, dashes, hyphens,
brackets, quotes or symbols, apart from email addresses and URLs. Two things are allowed because the copy read
badly without them: an apostrophe inside a word (don't, Rosa's) and a percent sign straight after a
number (20%). Headings are in title case. British spelling. Titles, meta descriptions and alt text count as
copy. `build.py` checks all of this on every build and prints each problem. It also fails on a short list of
banned phrases (`BANNED`): real money, nothing to buy, nothing for sale, clock in, latest version, free to play, for free.

Three of the game's own on screen names keep their punctuation, because that is how players see them: CD-ROM,
Cc'd Everyone and Health & Safety.

## Art

All images come from the game. From the game's `godot/` folder, one process at a time and always muted:

```sh
timeout 60 /Applications/Godot.app/Contents/MacOS/Godot --audio-driver Dummy --path . --resolution 804x1748 -- --wur-shot <dir>/p <scene> [level]
timeout 60 /Applications/Godot.app/Contents/MacOS/Godot --audio-driver Dummy --path . --resolution 1704x786 -- --wur-shot <dir>/l <scene> [level]
```

Scenes used: `menu`, `shop`, `heroes`, `death`, `pause`, `pads 3`, `over_wind`, `cast`, `play 12` and `boss 25` into `p/`,
`play 4`, `boss 5` and `boss 15` into `p_play4/`, `p_boss5/` and `p_boss15/` (they reuse file names, so each level
needs its own folder), and `menu`, `over_wind`, `play 9`, `boss 20` into `l/` with `boss 5` into `l_boss5/`. The
guides also use the four gun scenes `marble`, `rocket`, `disc` and `glue` (the code's names for the hole punch,
toner rockets, CD-ROM and correction fluid) in portrait into `p_marble/`, `p_rocket/`, `p_disc/` and `p_glue/`,
`rocket` and `disc` in landscape into `l_rocket/` and `l_disc/`, and `zones`, `pause`, `death` and `win` in
landscape into `l_zones/`, `l_pause/`, `l_death/` and `l_win/`. A shot sometimes fails to save, so check for the
`SHOT` line and run it again, and the folder given to `--wur-shot` must already exist or nothing is saved. Three
captures are not the plain scene. The Shop picture on the pages is `shop_owned.png` from the `shop_owned` scene, saved
as `p/shop.png`, because it shows the Best level line on a card. The landscape Area Manager picture
(`l_boss5/boss_fight.png`) was taken at 5.8 seconds, not 7, by changing that one number in a scratch copy of
`devtest.gd`, as at 7 seconds the boss is white from being hit. The four area pictures are now `l_q_zones/`, the `zones` scene with
`--reel-quiet`, so no banner covers them. Every page preloads the two fonts, and the home page also preloads the
poster of the clip with `fetchpriority="high"`.
Three more sets were added for the second round of art. All three need the scratch copy of the game described under
the hero clip, as they use what `hero-clip.patch` adds to `scripts/devtest.gd`.

- `p_portraits/portrait_<key>.png`, the ten staff for `staff-*.webp`. The `portraits` scene picks each member of
  staff in turn, hides the HUD and the floor marks, stands them in front of a flat magenta wall and floor, turns the
  head and body a little differently for each, and takes a close picture. `make_assets.py` keys the magenta out with
  Pillow alone and sets the figure on that person's tint. Take it at `--resolution 1600x1748`.
- `p_castbig/cast_<key>.png`, the `cast` scene again at `--resolution 1600x1748`, for the `art-*.webp` pieces.
- `p_q_pads/pads.png`, `p_q_play/`, `l_q_over/overwound.png` and `l_q_zones/zone_*.png`, the `pads`, `play`,
  `overwound` and `zones` scenes with `--reel-quiet`, so no tutorial banner sits over them, and `reel3/<clip>_<frame>.png`,
  1080 x 2349 frames of the current clip's recordings for the four office gun figures and the Overtime screenshot.
- `l_quiet/play_a.png` and `play_b.png`, the landscape `play` scene with `--reel-quiet` after the scene's arguments,
  which stops the tutorial captions, and `reel/<clip>_<frame>.png`, single frames of the hero clip's recordings
  (`ffmpeg -i p16.avi -vf "select='eq(n,325)'" -frames:v 1 reel/p16_325.png`). The guide thumbnails and four figures
  are cut from these, so none of them has a caption or half a line of HUD text in it.

Then, with Pillow installed:

```sh
python3 _source/make_assets.py <dir> <path to godot folder>
```

The title screen capture shows a line of keyboard help when it is taken on a computer. `make_assets.py` crops it
out, as a phone shows the touch controls there instead.

## The hero clip

The clip is real play recorded by Godot's movie writer, then cut down hard. The movie writer records at the project's
own viewport size and ignores `--resolution`, so record from a scratch copy of the game with an `override.cfg`, never
from the game's own folder. `hero-clip.patch` changes two files in the scratch copy. In `scripts/devtest.gd` it adds
the scenes `reel` (a bot run of 29 seconds with a build, an office gun, Overtime and a pair of pads), `bossreel` (a
whole boss fight with the bot kept close under the boss, chewed down in steps so every act shows) and `portraits` (see Art). In `scripts/hud.gd` it makes
`caption()` do nothing when `--reel-quiet` is given, so no tutorial caption sits over the footage. Both reels keep the
player alive. With the gun given as `kill`, `bossreel` ends the fight at 16 seconds, which is how the shot of the CEO
going down was made.

```sh
rsync -a --exclude build --exclude .git <godot folder>/ <scratch>/gcopy/
cd <scratch>/gcopy && patch -p1 < <site>/_source/hero-clip.patch
mkdir -p <scratch>/rec/shots
# --wur-shot <existing dir> reel <level> <gun> <seed> <score> --reel-quiet
#   or   bossreel <5|10|15|20|25> <gun|none|fast|kill> <seed> <score> --reel-quiet
printf '[display]\n\nwindow/size/viewport_width=1080\nwindow/size/viewport_height=2349\nwindow/stretch/scale=1.2796\n\n[editor]\n\nmovie_writer/mjpeg_quality=0.97\n' > override.cfg
timeout 400 /Applications/Godot.app/Contents/MacOS/Godot --audio-driver Dummy --path . --write-movie <scratch>/rec/p04.avi --fixed-fps 30 -- --wur-shot <scratch>/rec/shots reel 4 marble 11 900 --reel-quiet
rm override.cfg   # or every later screenshot is taken at the movie's size
```

The recordings are 1080 x 2349, one and a half times the size of the clip, with the stretch scale set to the width
over 844 so the HUD is laid out exactly as on a phone. Do not use `window_width_override`: the window is clamped to the
screen and the recording comes out blocky. The MJPEG quality is raised from the default, which was one cause of the
soft first clip. The score argument sets the score a recording starts with, so the score climbs through the clip. In
`bossreel` the bot stays just below the boss and aims at it, so the boss fills the frame.

One Godot at a time, always with the Dummy audio driver. The clip is cut from fourteen recordings. Shots run from 1.0
to 2.5 seconds, bosses are cut in between bright crowd shots, each boss shot ends on a hit or a defeat, and the score
goes from about 1,500 to 110,000. A wide shot (`w`) is the whole frame scaled to 720 x 1566. A `g` shot is the same
with 16 px taken off each side first, which removes the coloured border the game draws while an office gun is held.
A close shot (`c x y w`) is a crop of that share of the width, centred there, with no HUD in it. The 16 shots, as
recording, start in seconds, length in seconds and kind:

```text
p24  reel 24 glue 99 45000        17.5  1.5  c .34 .51 .64   Overtime close up, staples fan into a crowd
p04  reel 4 marble 11 900         10.2  2.0  g               hole punch into a crowd of copiers
b05  bossreel 5 none 1 2250       19.3  1.5  c .5 .55 .8     the Area Manager goes down
p08  reel 8 disc 22 4200           7.0  1.3  g               the CD-ROM
p14  reel 14 disc 66 9000          6.5  1.8  g               toner rockets
b10  bossreel 10 marble 2 8000    18.4  2.0  c .55 .55 .8    the Paper Shredder saws its ring and goes down
p16  reel 16 glue 44 15000        10.0  2.3  g               correction fluid pools
b15  bossreel 15 none 3 21000      9.2  1.0  c .42 .5 .75    the Mega Copier slams
p19  reel 19 rocket 55 24000      10.5  2.0  g               toner rockets in the cubicles
b20  bossreel 20 rocket 4 30000   10.0  1.2  c .42 .52 .72   the HR Director lands
p12  reel 12 rocket 33 7000       26.6  1.7  g               rockets into a pile of staff, combo of twelve
p19                               16.2  1.6  w               Overtime
b25k bossreel 25 fast 6 52000     17.4  1.8  c .45 .58 .8    the CEO on the rails as the mail bot comes round
p22  reel 22 marble 77 33000      16.0  2.5  w               Overtime in the cubicles
b25w bossreel 25 kill 8 60000     15.5  2.2  c .5 .56 .8     the CEO goes down
p24                               16.3  1.2  c .34 .51 .64   the 1.2 seconds before the first shot
```

The last shot is the 1.2 seconds of `p24` that come straight before the first shot, with the same crop, so when the
clip loops the picture carries on without a cut. Both are close shots with no HUD, so the score does not fall back in
view. Keep that if the first shot changes. Cut by frame number (`trim`, `setpts`, crop, `scale=720:1566:flags=lanczos`
for each shot, then `concat`) into a near lossless master, hard cuts, no sound, no text, no speed changes. Then encode:

```sh
VF="scale=720:1566:flags=lanczos:out_range=tv,format=yuv420p"
XP="aq-mode=3:aq-strength=0.8:rc-lookahead=60:bframes=8:b-adapt=2:ref=8:me=umh:subme=10:merange=24:keyint=300:min-keyint=30:psy-rd=1.0,0.15:deblock=-1,-1"
C="-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart -r 30"
ffmpeg -y -i cut.mkv -an -vf "hqdn3d=1.5:1.5:4:4,$VF" -c:v libx264 -preset veryslow -b:v 860k -x264-params "$XP" -pass 1 -r 30 -f mp4 /dev/null
ffmpeg -y -i cut.mkv -an -vf "hqdn3d=1.5:1.5:4:4,$VF" -c:v libx264 -preset veryslow -b:v 860k -x264-params "$XP" -pass 2 -profile:v high $C hero-play.mp4
ffmpeg -y -i cut.mkv -an -vf "$VF" -c:v libsvtav1 -preset 3 -b:v 520k -svtav1-params "tune=0:keyint=300" -r 30 hero-play-av1.webm
ffmpeg -y -i cut.mkv -frames:v 1 -vf "scale=720:1566:flags=lanczos" hero-play-poster.png
```

The poster is the first frame of the cut, so the picture does not jump when the clip starts. Put `hero-play.mp4`,
`hero-play-av1.webm` and `hero-play-poster.png` in the capture folder given to `make_assets.py`, which copies the clips
to `assets/video/` and makes the poster. Keep the H.264 file under 3.0 MB. The halftone dots and flying debris are
costly to encode. Judged by 1:1 crops of the HUD text and ink lines against the master, the AV1 file is clearly the
sharper of the two and 27% smaller (svt-av1 would not go lower at this size), so it is listed first with its codec in the `type`, and a browser that
cannot play it takes the H.264 file. HEVC was tried again (x265 in two passes and by quality, and VideoToolbox) and
was softer than H.264 at the same size, so there is no HEVC file. Change `CLIP_WORDS`, `CLIP_SECONDS` and `CLIP_DATE`
in `build.py` and the video entry in the root `sitemap.xml` when the clip changes: the label on the `<video>` and the
description in the page data must say what the clip shows. Inside the `<video>` element the fallback is a text link,
not an image, so nothing extra is fetched. The page shows the poster until the clip loads and pauses the clip when it
is off screen. Under reduced motion, data saver or a 2g connection it does not load the clip at all until Play clip is
pressed. The inline script after the `<video>` tag does that by taking the `<source>` elements out and keeping them on
the element (`held`), and `script.js` puts them back on the first play. Setting `preload` alone was not enough, the
browser had already started.

## At launch

- Launch checklist: add company number and registered office to privacy, terms and footer. They are not on the parent site
  today, so none were invented here.
- Replace the coming soon stamp in the hero and the coming soon card in the closing band of the home page
  (`#coming-soon` in `build.py`) with store buttons, and add `MobileApplication` to the type of `GAME_NODE` along with `installUrl`,
  `sameAs`, `operatingSystem` and `offers` once the price is public.
- Update the three answers in `HOME_FAQ`, the first section of the support page (which still says the price has
  not been announced), the notes under the dates of the privacy policy and the terms ("The game is not out yet",
  "These terms apply from the day the game is released"), the future tense in both, the promo line of each guide and the footer line, and
  remove "Written before release, numbers may change." from the guide byline.
- Update the Office Meltdown lines in `/llms.txt` and the card in `/apps/index.html`.
- The privacy policy and terms were written without legal advice for the game as it is now. Have them read by
  whoever is responsible before the game goes on sale, and again if the game ever gains ads, purchases, accounts
  or network code.
