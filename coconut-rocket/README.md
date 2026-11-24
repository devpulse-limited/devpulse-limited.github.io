# Coconut Rocket landing page

`https://devpulse.co.uk/coconut-rocket/`: a self-contained static page in the game's own look (no build step, no CDN,
no trackers, cookies or analytics). GitHub Pages serves each folder's `index.html`, so `/coconut-rocket`,
`/coconut-rocket/privacy` and `/coconut-rocket/support` work without `.html`.

| Path | What |
|---|---|
| `index.html`, `styles.css`, `script.js`, `poison.js` | The page. The hero is a jungle level at game scale (390 x 844 game px, `--s` sets the scale) with Kiko hovering, coins drifting and the poison rising below. The poison is live, a port of the game's tide (`tide_sim.dart` and `tide_layer.dart`), a damped wave equation over 80 columns at a fixed step, clipped to the jungle walls (`WALLS` in `script.js`). Coins splash into it and sink. It pauses when the scene is out of view or the tab is hidden and draws one still frame for reduced motion. `poison.png` stays as the fallback without scripts. It is a picture, not playable: the owner does not want the game playable on the site. Phones get a full-bleed copy of the home screen, desktops a framed phone beside the copy. |
| `privacy/`, `support/` | The privacy policy and the support page, in the same design. The plain text draft of the policy lives in `docs/store/privacy-policy.md` in the CoconutRocket repo; keep the two in step. |
| `assets/images/` | Art drawn by the game itself: Kiko (still and four flame frames), eight crew pilots, the poison (lined up with the jungle zone walls) and its portrait, the three zones, the coin sheet, store screenshots and the social preview. |
| `assets/fonts/`, `assets/licences/` | Lilita One and Nunito (SIL OFL 1.1), as in the game. |

## Regenerating the art

All images come from the game's own drawing code. In the CoconutRocket repo run
`flutter test tool/site/export_site_art_test.dart`; it writes straight into this folder's `assets/` (override the
target with `SITE_ASSETS`). The pilot canvas is 278 x 589 with the pilot's visual centre at (139.5, 174.5), which is
why `.pilot` uses `translate: -50% -29.6%`.

## Store links

- The game is on the App Store. The link is in `storeLinks` in `script.js`, and in the buttons and JSON-LD in `index.html`. Keep it without a country: on an iPhone a `/us/` link is passed to the App Store app with the country, and a link without one opens the player's own storefront.
- Android is not out. When it is, put the Google Play URL in `storeLinks`. Until then that button opens the "coming soon" dialog.
- In `index.html`, the JSON-LD says `"gamePlatform": "iOS"`; add Android when it ships.
- AdMob's `app-ads.txt` is at the site root and already lists the publisher ID.

## Copy rules

Copy uses only commas, full stops, question marks and exclamation marks (no colons, semicolons, dashes, apostrophes
or contractions), apart from email addresses and URLs. Headings are in title case. The site does not mention ads
outside the privacy policy, which has to describe them.

The game's world is called a level on the site, never a shaft.
