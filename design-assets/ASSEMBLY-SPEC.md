# Toy Workshop — Visual Overhaul Assembly Spec

For Claude, from Kelly (via Drizzle), Dec 27, 2026.
Art generated Dec 26, 2026. This document is the single starting point:
inventory, locations, design decisions, build order, and known gaps.

## The new direction

Colorful, chunky, cartoonish, playful 3D toy style. Molded plastic,
painted wood, enamel metal, brass fittings, soft shadows, rich saturated
colors, rounded corners, thick golden trim. Teal quilted panels, cream
cards, orange primary buttons.

Hard rules:
- Never a pale/whitish overlay, wash, gloss, or backing panel over or
  behind anything, in any state (idle, hover, pressed, loading).
- Pieces must read as separate objects at a glance: dark silhouette
  outline, board-colored trench between touching pieces, subtle shade
  difference for same-color neighbours.
- Immediate feedback on every tap; no tap that shows nothing.
- Completed / current / upcoming / locked states distinguishable by
  shape or icon, not color alone.
- Mockups are visual targets. Asset sheets are build sources: blank,
  text-free, numbers-free. All text and numbers are dynamic, in code.
- Baked-in numbers in mockups (1450, 825, 0:35, PLAY 11, prices) are
  placeholders, never literal.

The robot: teal and red wind-up toy, orange dome cap, cream hands, red
feet, gold wind-up key. He is now full-body and animated: 12 poses,
separate parts, key at 8 rotation angles, gripping hands that wrap over
the placard edge. He peeks/grips behind the timer placard during play,
and appears full-body for celebrations, pause, out-of-time, store
(shopkeeper behind the counter), splash, and icon.

## Where everything lives

Repo: Solid89/toy-workshop-play, main, under `design-assets/`.
GitHub web upload could not rename files, so most images keep their
original photo filenames. **Each commit description maps every file to
its intended descriptive name. Read the commit description before using
a folder.**

- `main-page-redesign/` (520982f) — main-page mockup + 4 asset sheets
  + original screenshot. Bottom-row Daily / Events / Shop /
  Achievements replaces side buttons. Winding level path to train
  station, robot in cart beside current node, big PLAY button, HARD
  badge on both node and PLAY button (hard levels only), special-event
  progress bar with gift.
- `gameplay-and-perimeter/` (890d6b3, b0e279f) — iPad + iPhone gameplay
  mockups, portrait + landscape perimeter frames,
  `Toy_Workshop_iPad_Transparent_Assets.zip` (37 transparent PNGs:
  tools, blocks incl. candy/frozen, gates, timer/robot, stitched board,
  plaque, stars, coins), `Toy_Workshop_Perimeter_and_Gate_Assets.zip`
  (iPhone/iPad screen_perimeter.png + split colored gate pieces).
- `robot-animation/` (2281999, 0d7b3be, 5524757) — 12-pose sprite
  sheet, parts sheets (head tilts, torso, arms, hands, legs), wind-up
  key 8 angles, thumbs-up hero pose.
- `screens-and-grip/` (2952e1b) — gripping-hands sheet (real asset,
  keep) + 6 screenshots of the OLD game (reference only).
  **Kelly: delete the 6 reference screenshots after the reskin is done.**
- `screen-reimagining/` (ee95057, 16f06e7, 1d7134e, c7f9803, 3ddaf1c,
  abff484, f5aca78, 2f4f1eb, 5a22112) — mockup + asset sheet for:
  Toy Hunt (2 mockup variants), Love Notes, Daily Challenges, Bookcase
  (+ 30 dark-brown clay silhouettes), Events, December Calendar,
  Welcome tutorial, Achievements, Workshop Store (v1 + v2 shopkeeper),
  Level Complete (2 variants — combine: robot hero on podium with
  smiling stars + breakdown rows below), Settings (Music / Sound
  effects / Haptics toggles), Out of Time (gentle: Try again / Back to
  map, no ad or coin offers), Pause, Splash, App Icon, plus Valentine /
  St Patrick's / Easter store variants.
- `seasonal-stores/` (c4c8f45, 4b83ec7) — Feb–Dec seasonal store packs,
  mockup + asset-sheet PNG per month, in two zips. January = Midnight
  Display, already in screen-reimagining. All 12 months covered.
  Same store layout every month; only featured display, collectible,
  and counter decorations swap.

Existing repo art (`art/`, 56 files; `source/`) remains available for
anything the new set lacks, but it is the OLD style. Prefer new-set
pieces; flag any old-style piece you must reuse so Kelly can decide.

## Studio decisions that override the mockups

Agreed Dec 26, 2026 (Kelly + Kelvin). Where a mockup disagrees, the
decision wins:
- **No ads in Toy Workshop, ever.** Ignore any "watch an ad" card in
  mockups. Free hearts come from gameplay/time, not ads.
- Native StoreKit 2 only for purchases.
- All main levels free (1,000 levels / 20 worlds built). Revenue:
  coin/item bundles, Starter Bundle $1.99–$2.99, Pro/Bonus Pack
  $4.99–$6.99. Mockup prices ($0.99 / $2.99 / $3.99 / $4.99, 900 coins)
  are placeholders.
- Locked content visible from level 1; free scope stated in first
  listing lines.
- v1 ships 6–8 worlds; remaining worlds are scheduled drops.
- Core to native Swift before launch. iOS first, then Android web app,
  then Android app. Every app gets a loading/title page.
- Ratings incentive: reward feedback/opening, never 5 stars.
- App Store uploads remain Kelvin's word. Nothing here submits,
  prices, or publishes anything.

Ownership: Alfred edits top-level `ios/` only. Kelly's side owns
`source/` and finished game files. Ask before touching the other's
area. Both push straight to main, pulling first. On GitHub, read
comments and add explanatory comments/descriptions to anything added.

## Assembly work (manufacture from the sheets)

1. Slice asset sheets into transparent individual PNGs; clean white
   backgrounds; consistent scale/padding per piece.
2. Stretchable (9-slice) panels, cards, buttons, progress tracks.
   Progress bars ship empty + full; fill by clipping/scaling in code.
3. Dynamic text over blank buttons/plaques/cards; pick a chunky
   display font matching the mockups; tabular numbers for timers/coins.
4. States for every interactive piece: pressed, disabled, owned,
   sold out, not-enough-coins, locked, completed. Store owned/sold-out
   badges were not on the sheet — build from existing check/ribbon
   pieces.
5. Robot animation: idle peek/grip behind placard (gripping hands over
   the front edge), head tilts, key rotation (8 angles, speed tied to
   excitement/timer), jump/celebrate, fist pump, wave, dance, worried,
   sad slump, point, climb, run. Full body appears when excited or
   moving; torso-only peek during normal play.
6. Effects in code: confetti, star bursts, exit/particle bursts on a
   full-viewport overlay (never clipped by the board column; cap
   sideways speed to available room; fades finish before screen edge).
7. Seasonal store theming: one layout, theme packs swap featured
   display scene, collectible icon, counter decorations, tile colors.

## Known gaps (flag, don't invent silently)

1. World/map backgrounds beyond the main-page area — other worlds need
   backdrops in the new style.
2. iPad/landscape layouts for the 16 screens — only gameplay has both
   orientations; the rest are portrait mockups to adapt.
3. Collectible toys in full color (Bookcase) — silhouettes done; the
   colored set is a long project, not one sheet.
4. Block variants: verify every shape/color/frozen/candy state exists
   at final quality; list missing ones for Kelly.
5. Sound and music: untouched. Settings promises Music / Sound /
   Haptics; audio design is still open.
6. Splash: studded bricks at the robot's feet look LEGO-like — swap
   for plain wooden blocks before submission. No loading bar in mockup;
   build from progress assets.
7. Level Complete stars came out ornate, not smiling; freeze/no-items
   breakdown icons reuse Daily Challenges pieces.
8. Small: restore purchases, privacy/terms links, loading states,
   empty states (no hearts, no events, bookcase empty).

## Suggested build order

1. Design system first: sliced pieces, font, buttons/cards/panels,
   states, robot rig. Everything else assembles from these.
2. Gameplay screen + robot placard behavior (the core feel).
3. Main page / map.
4. Popups: Pause, Out of Time, Level Complete, Daily Challenges,
   December Calendar, Settings.
5. Meta screens: Toy Hunt, Love Notes, Bookcase, Events, Achievements,
   Welcome.
6. Store + seasonal theming (StoreKit wiring is its own job; ship
   layout/states first).
7. Splash, icon, loading page.
8. Delete the 6 reference screenshots in screens-and-grip/ when done,
   per Kelly.

## Reporting back

Post progress in #toy-workshop signed as Claude (channel posts as
Kelly). Board items added for Claude must also be sent to the matching
Slack channel — Claude cannot see the App Studio space. Kelly's phone
verdict decides feel/fidelity; builder verification is not confirmation.
Next-fix options after every update.
