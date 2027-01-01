# Toy Workshop: how it is now

A sliding-block puzzle game: 1000 levels in 20 worlds, played in a browser, as an installable offline web app, or as an Android app. One page of plain JavaScript on a canvas, no libraries. `docs/REVIEW.md` is the latest review with measurements and ideas; `docs/HISTORY.md` tells how it got here.

## Commands

```
python3 tools/build.py                     dist/index.html (+ audio, toys, avatar, scenes) and dist/offline
node --test tests/*.test.cjs               rules, engine, finger, all 1000 levels
node tools/replay.cjs                      every stored solution once more, through the engine
node tests/browser/features.js SHOTS_DIR   everything she can touch, in a real browser; add a part name for one part
node tests/browser/playthrough.js          all 1000 levels in one go with a scripted finger (about ten minutes, four workers)
node tests/browser/sounds.js               every sound and tune; cost.js: drawing time and memory; upgrade.js: old saves and offline
node tests/browser/exits.js                finished exits go grey and shut; every screen fills a wide window
node tests/browser/events.js               two events at once, the party for a finished one, its card leaving
node tests/browser/extras.js SHOTS_DIR|-    tokens on the blocks, daily puzzle, shop, symbols, toys that move, notes and photos
node tests/browser/quarters.js             the toy hunt's quarters
node tests/browser/holidays.js             greetings on the day, midnight on New Year's Eve, notes kept for a day, plain tokens
node tests/browser/stations.js             the change of cars after levels 10-40: a real win, hurried, less motion, missing pictures
node tests/browser/ipad.js                 iPads and iPhones upright and sideways: buttons, board, real wins sideways, turning in the middle of a drag
node tests/browser/page.js                 the page inside Claude: it stores itself, then the network goes away
node tests/browser/unpack.js               new toys and clothes dragged into place, event prizes held up, the robot's kind words
python3 tools/export-smoke.py dist/index.html
python3 tools/android.py ANDROID_JAR DX_JAR   dist/toy-workshop.apk, after build.py; then node tests/browser/android.js
```

`DIST=folder` in front of a browser test makes it use a copy of the build.

## Where things are

| What | Where |
|---|---|
| Rules: prizes, hearts, coins, good deeds, saving them | `app/campaign.js`, `saves.js` |
| Puzzle engine, clock, finger | `geometry.js`, `session.js`, `app/glide.js` |
| Levels | `content/campaign/NNN.json`, packed by `tools/pack-levels.cjs`; made by `tools/forge.cpp` (`tools/generate.cjs` for the old ones) |
| Easy and hard places within ten levels | `tools/rhythm.cjs`; run it, then the clocks, then build |
| Daily puzzles | `content/daily/NNN.json`; `tools/daily.cjs` picks them from what `tools/forge.cpp` made |
| Clocks | `tools/clock.cjs`: change it, run it, build |
| Puzzle screen, blocks, special blocks | `app/game.js`, `app/draw.js`, `app/fittings.js`, `app/frost.js` |
| Map, scenery, worlds and their names | `app/map.js`, `app/land.js`, `app/worlds.js` |
| New section, new world and finished event shows, winner stickers | `app/party.js` |
| Gift, wheel, toy hunt, chest | `app/arcade.js` |
| Bookcase and its 704 toys; how each moves and sounds | `app/bookcase.js`, `app/toys/shelves.json`; `app/toyplay.js` |
| Outfit shop | `app/shop.js`, `goods` in `app/campaign.js` |
| Notes and photos from him | `app/letters.js` |
| Love notes; the 500 deeds themselves | `app/love.js`; `app/deeds.js`, one line each |
| Timed events: dates, toys, star goals | `app/events.js`, screen in `app/calendar.js` |
| The portrait, a woman or a man, and the wardrobe | `app/avatar.js`, `app/portrait.js`, `app/avatar/` |
| Settings, guide, backup code | `app/settings.js`, `app/guide.js`, `app/backup.js` |
| Sound: player, notes, instruments | `app/sound.js`, `tools/audio/`: `lofi.py` makes the music, `noises.py` the effects (recorded instruments; sources and licenses in `orchestra.py`) |
| 3D art | `tools/render3d/` (needs Python with `bpy`; the game does not) |

## The rules in numbers

- **Stars:** three to start; each item used drops one; the last falls when time runs out.
- **Hearts:** five, all back every midnight. Running out of time or leaving a puzzle whose clock has started costs one. Restart is free but the clock keeps running. Love wins them back: things she did for him, things he did for her, on the honor code. One card a day fills them all.
- **Deeds:** 250 for him and 250 for her, in six lists. Each list is walked from end to end in a fixed mixed order; the save's `love.at` holds the places. It moves on with every deed, with the round arrow ("another idea", free) and with every new day, so nothing returns before its whole list has gone by.
- **Hard levels:** from 61 on, every level ending in 7. It has the heaviest board of its ten and a tighter clock, wears a sign on the map and pays 100. Places 1, 5 and 8 are the lightest boards with more time.
- **Quiet help:** every three times the clock runs out on the same level give ten seconds more there, up to thirty (`help`, the save's `stuck`). Nothing on the screen mentions it. Winning it, or losing on another level, starts the count again.
- **After a loss** the game says how many blocks were left, when there were six or fewer and it was the last part of the board.
- **Coins:** 50 a new level, 100 a hard one, 150 every tenth, 25 once per level for using no items. Tools cost 300 to 500, a missing toy 750 once half its shelf is won.
- **Wheel:** one spin for each finished section of ten levels. No free spins. The toys and clothes a spin can pay are chosen beforehand (`slices` in `app/campaign.js`), so every slice pictures the very prize it gives. The kind of prize won last (`wheel.last` in the save) is a third as likely on the next spin; otherwise the odds in percent are: one scratch 25, 300 coins 16, a freeze pair 13, something to wear 12, a hammer pair 11, an hourglass pair 10, three scratches 7, one toy 6.
- **Freeze:** the header's gears are the game's own, frozen or not; `behind_gears` in `tools/art_lib.py` takes the painted ones out of the icy art.
- **Toy hunt:** a new level with all three stars adds a star to the card; a lost star or a lost level takes one off. Three stars win one scratch, which opens one square. Scratches are shown as quarters (`art/quarters.webp`, twelve coins from `tools/render3d/quarters.py`): a smeared stack, the top one leftmost, and a digit; no words. She drags the top one to a square or starts right on the square. Rubbing there spends it, passing over does not; a half-done square keeps its quarter and waits; at 80% the rest fades (`ENOUGH` in `app/arcade.js`). A plain tap scratches by itself. Six cars and two buttons open the chest: three toys and something to wear. It takes about 15 scratches. The scratch is meant to be the most common prize of all (the owner, December 24, 2026).
- **Ordinary toys are earned:** three in a chest, three for a whole world with every star, a rare one on the wheel. Nothing small gives a toy. Scratches come from the card, from levels ending in 5 (one, for all three stars), a whole section with every star (one), the wheel, the daily puzzle and the daily gift (days 2 and 7).
- **Finishing a section** also wins something to wear; a world its trophy, backdrop and frame.
- **Putting away:** a toy or something to wear is hers the moment it is won, and stays in the save's `fresh` list until she drags it to its shelf or onto her portrait (`app/unpack.js`). Only its name is written there, no instructions and no count. The numbers on the bookcase and the portrait count that list. What an event pays is also held up on its own before the ride to the next level.
- **Kind words:** forty lines (`PEP` in `app/robot.js`) take turns whenever time runs out or she restarts; the save's `pep` remembers whose turn it is.
- **Finished exits:** an exit turns grey and a steel door shuts once no block left can use it (hidden doll colors, unpainted and rainbow blocks count as able to).
- **A woman or a man:** a new game asks who is playing; the Me tab changes it at any time, and each keeps a look of their own (`look.sex`, his things as `m-hat` and so on in the save). `women` and `men` in `app/avatar/avatar.json` list what is only for one of them; the rest is shared, with the shared clothes rendered again for his shoulders (`-m`). Prizes and events only pay what fits (`fits` in `app/campaign.js`, `HIS` in `app/events.js`). Hair and beards are free. His pictures sit in files of their own, fetched only when needed. The models are in `tools/render3d/men.py`; render, look at and pack them with `avatar.py`. The love notes are still written for a wife about her husband.
- **Events:** one every month, eighteen holidays (every federal one, and Valentine's, St. Patrick's, Easter, Mother's, Father's, Halloween and the first night of Hanukkah), her birthday and the anniversary (both set in Settings). Stars won while one is on count toward its limited toys. Events that run together lie fanned out on the map, the first to end on top. Winning the last prize of one brings its own party (the save's `feted` keeps it to one; a missed party is held when the map next opens), then its card leaves the map. Stars needed: a month 40, 100, 180, 280, 400; a holiday 45, 90; the two private weeks 30, 65, 105, 150. Saves from before these goals are moved up once, keeping what was won and how far along the next prize was (`climbed` in `app/events.js`, marked `goals-2` in the save).
- **The day itself:** on each of those days, her birthday and the anniversary, the first visit to the map opens with a greeting (`GREET` in `app/events.js`, `day` in `app/party.js`; the save's `feted` keeps it to one, as `day-` and the event). Memorial Day, Veterans Day and Dr. King's day are quiet: no cheering, no dancing. On December 31 a clock over the map counts down; midnight is greeted there and then.
- **Notes for a day:** a hidden note or photo can carry `on`, one of the ids in `GREET`. It leaves the usual order and comes out after that day's greeting, or the next time the map opens. Which year is meant follows from the time in the note's own id.
- **Tokens on the blocks:** each month has its own (`TOKENS` in `app/events.js`). Three plain blocks carry one on a new level or a daily puzzle, one on a replay, and one on a board that is full of signs already (`BUSY` in `app/game.js`). Every one counts as one: no numbers on them, no shining ones, no doubling. Every 20 win a scratch, 200 coins, a tool or 200 coins, in turn; the 360th wins the month's golden toy. The month therefore stays on the map after its last star prize.
- **Daily puzzle:** one a day once level 30 is done, also after level 1000. No heart, 100 coins, a scratch, tokens, and every fifth brings two scratches and a note from him. A puzzle waits until she has met every kind of block on it.
- **Outfit shop:** four things a day, the same all day, only what suits the portrait and never what only an event brings. 600 to 1,800 coins (`TAGS`).
- **Symbols:** a switch in Settings, off at first. Red heart, blue ring, green triangle, yellow star, purple diamond, on blocks and exits.
- **Notes and photos from him:** Love Notes, From him. One comes out with every chest, every fifth daily puzzle (a note first) and every finished world (a photo first), oldest first. Words are kept under `toy-workshop.notes` and photos in the browser's own database, both only on her phone: they must never go into this project or onto the public page. The backup code carries the notes, not the photos. Starting over leaves them alone.
- **Music:** calm lofi, 66 to 80 beats a minute, one radio for the whole game (`track` in `app/worlds.js`): a world opens with its own track and every second level brings the next of the twenty. No bells, music boxes or old tunes, and no change on holidays: nothing in it should sound like Christmas. It does not speed up when time runs short; the ticking does that job.
- **On the way:** her portrait and the icons fade out as he drives off and in again when he arrives (`FADE` in `app/main.js`).
- **Every prize is saved before it is shown.**

## Decisions made without asking

- The puzzle bench looks the same in every world, true to the approved screenshots.
- Level 51 keeps the approved screenshot's layout (with purple and green for its two orange blocks, one yellow exit, and the red exit two squares lower).
- The map lamp made way for her portrait. Daily goals are gone, so nothing on the map is a to-do list.
- Restart, leaving, toy numbers and prices as above.
- The card for "in the mood tonight" shows a jar of roses and words, nothing more.

## Releasing

**Two versions are in use** (the owner, December 24, 2026): the web version on the Home Screen and the private page in Claude. Release each round to both. The Android file is an extra, only made when asked for. Never change that address or the save's key, `toy-workshop.save`: progress lives on her phone under both. A phone fetches an update while the game is open and online, and shows it once the game has been fully closed and opened again.

- **Private page** (claude.ai): `dist/index.html` plus the five folders. Claude allows no worker, so it cannot be *opened* without a network. `app/files.js` stores every file in the background, in the browser's own store or else in memory; from then on the open page plays on without a network, and a later visit fetches only the page.
- **What an update costs:** the page alone, about 0.5 MB packed. Art, sounds and toys lie beside it and are fetched again only when they change. The worker (`offline/worker.js`) installs a version only if the page and every picture it cannot open without have the exact fingerprint expected.
- **Offline web app:** upload `dist/offline` to any https address. Every build gets its own version; phones update themselves the next time they are online.
- **Android:** raise `VERSION` and `NAME` in `tools/android.py`, build, install over the old one. `android/test.keystore` signs it and must stay the same, or phones refuse the update and progress would be lost. It is a test key kept with the project: make a private one before putting the app in a store.
- The public web address (GitHub Pages) serves the files of `dist/offline`, copied into the separate repository `toy-workshop-play`. Copy them there with every release.
- Progress is separate in each of these. Settings, Back up moves it.
- **Looking around:** Settings, Back up, "I have a code to paste", then type `open level 500` (any number to 1000) instead of a code. Everything before that level is open, with toys, spins and scratches to try. It replaces the progress on that device, so copy the backup code first.

## Needs real phones

1. Dragging on 8x9 and 9x9 boards, and roped blocks (level 651 on).
2. How the music and effects sound through a phone speaker.
3. Notch and home bar in the installed web app; first start in airplane mode.
4. Installing the Android app, the Back key, and opening Messages from a love note.
5. Heat and battery after half an hour.
6. How hard the levels feel. The winner screen shows the time left.
7. Choosing photos for the notes box inside the Home Screen version, and whether they are still there after a few weeks.

## Cars and stations (round 23)

- Each neighbourhood of ten levels gets its own car. Ready: the five of world 1 (red cart, streetcar, brick car, gear engine, parade coach). From level 51 on he keeps the parade coach until more are made. `CARS` in `app/map.js` says how many exist; stations, extra height and the show follow from it.
- After levels 10, 20, 30 and 40 `map.travel` plays the change (`PLAN`, `CUES`, `changing`, about 13 s): old car into the dead end, across the platform, off with the new one. The Play button hurries it; reduced motion skips it. The car of a station ahead is only a dark shape with a question mark.
- The robot is stored once without a car (`art/bot_ride|into|out|cross|seat`); a car is one sheet of 28 pictures. Cars 2 and up and all stations are in `app/cars` and load on demand; the red car stands in until then.
- Another car: a class in `tools/render3d/cars.py` and its line in `CARS`, a function in `stations.py`, then `frames`, `pack`, `render`, `pack`, `CARS` one higher in `app/map.js`, a line in `WOW`, and `python3 tools/build.py`. A seam between two big worlds (after level 50, 100, ...) has the tunnel and needs its own place for a station.

## iPad and screens held sideways (round 24)

- Same web version, same address, same saves. Upright, every screen is the 1024-wide column as before.
- Sideways (wider than 1.15 times the height) a level has its own arrangement: `measure` in `app/main.js` sets a lower, wider stage and `seats` in `app/game.js` places its three parts (header, board, tools). Anything new drawn in a level goes inside one of these parts.
- On the map `env.apart()` moves the portrait and the icons out beside the track and enlarges them. The other screens keep their column.
- `cost.js` takes a screen size: `node tests/browser/cost.js 1180,820,2`.

## Events take turns (round 25)

- A star counts for one event only. `events.active` gives the order: big days and private weeks by what ends first, the month last. `cheer` in `app/campaign.js` fills the first until its last prize is won and hands the rest on. The month's tokens are separate and always count.
- Goals are unchanged. At ten new levels a day (about 28 stars) a month's 400 stars take some 14 days and each big day some 3, so December with all three of its big days still fits.

## The iPhone and iPad app (round 26)

`ios/` is a real app: `App/Main.swift` shows the finished game full screen from files inside the app (address `workshop://game/`), so it never needs the
internet. It adds what Safari does not have: vibration, a clipboard, and a second copy of the progress in the app's own file (`progress.json`), put back
if the page's own store is ever lost. His notes and photos stay in the page's store only. Bundle name `app.toyworkshop.game`, iOS 16 and later.

- Pack: `python3 tools/build.py && python3 tools/ios.py`, from `source/`; this fills the top-level `ios/Game`. Then open the top-level `ios/ToyWorkshop.xcodeproj` in Xcode.
- Without a Mac: push to the branch `ios`. `.github/workflows/ios.yml` builds it on one of GitHub's Macs, plays level 1 in the simulator with real touches
  (`Tests/Play.swift`) and leaves the unsigned app, pictures and logs on the branch `ios-build`.
- An iPhone only installs a signed app, and only the owner's own Apple account can sign it.
- The app and the web game keep separate progress: move it with the backup code in Settings.

Fixed on the way: the month's collectibles had no picture for their flight back to the map, which stopped the map's drawing for 0.8 seconds after a win.

## Exits, jar, countdown (round 27)

- A won level leaves through `app/gates.js`: a random shape (red, yellow or purple) with the sideways arrow of the levels, a blue exit to replay and a green one to go on, each named in its colour. Dragging is the only way (tapping a name wiggles the block and shows the hint) (out-of-sight buttons remain for screen readers and keyboards).
- `app/jar.js`: during an event with collectibles, each one flies from its block's exit into a jar left of the clock.
- The map's squares have no titles. The event square has a rim that runs down and the time left; red in the last day.
- Stars sit on a plate: on the won screen and under levels on the map.
- Not built yet: the iPad layout in `docs/ipad-mock/` (the small robot stays on the clock).
- The checks press buttons that a big day's greeting covers. Set `TODAY=2026-12-23T12:00:00` to run them as on an ordinary day; `tests/browser/ways.js` covers this round.

## Robot, replay words, inset countdown (round 28)
- His original art is kept (the user disliked drawn arms). `together` in `app/robot.js` limits every movement but the letting-go when time runs out, so no joint comes apart; to let him wave again we need new art of him whole, arms out (asked for).
- Replaying a finished level (from the map or Replay) he waves and says one of `AGAIN` in `app/game.js`.
- The event countdown is one bar lying in a groove pressed into the icon square (`groove` in `app/arcade.js`), the empty part the same leather only deeper, amber, red in the last day.
- The move counter is gone from the puzzle screen (user asked); the stars sit centred on their plate. Saves still keep `practiceBestMoves`.

## Later mechanics (round 29)

- Rules in `geometry.js`: `holes` (squares cut from the board), gate `rests` (the last exit used shuts until another is used; it never rests if nothing else could get out), `lift` with `lifted` blocks (they come up once the floor over the platform is clear). A bomb is a `fuse` (seconds) on a block: at zero it takes one star and play goes on. Fuses use game time, so Freeze stops them.
- New shapes `t i z s x` in `tools/shapes.cjs`; the packed line stores the shape index in base 36.
- Levels: `tools/enrich.cjs` reads `content/campaign` (unchanged) and writes changed boards to `content/extras`; `pack-levels.cjs` uses those in their place. Each one is played through by the engine before writing. Run `node tools/enrich.cjs 10 1000` then `node tools/enrich.cjs news`.
- First seen: barrier squares (wood or hole, drawn inside the ordinary frame; the user wants the frame unchanged) 10, T 21, resting exit 30, bomb 40, zigzag 55, platform 73, cross 102. The robot says so on that level.
- Drawing is in `app/mech.js`. Checks: `tests/mech.test.cjs`, `tests/browser/mech.js`.
- Not measured: how hard the changed levels feel. A solvable replay proves they can be won, not that the clock is comfortable.

## The leather look (round 30)
- `app/look.js`: crumpled-leather grain (generated, no drawn lines) for floor, fabric, header and blocks; 1x1 and 2x1 floor pieces; the border is one padded, stitched leather ring with the exit openings cut out of it (`bezel`); block thickness and cast shadows (drawn once per block picture and kept); worn item icons.
- Exits are the owner's four pictures (`artwork-source/exits`). `python3 tools/exit_art.py && python3 tools/exit_colors.py` cuts them out, removes the arrow and recolors them into `app/art/exit_*`. In `app/draw.js`: the flat part lies in a notch cut through the wall, the raised bar rests on the leather.
- Exit slide is ease-in-out. No squishing and no gate jaws (owner's choice). Neighbouring holes are drawn as one.

## Design system (assembly Batch 1, Dec 29 2026)

- `tools/slice_ui.py` cuts the sheets in `../design-assets/` into transparent WebP pieces under `app/ui/` (groups: main, map,
  placards, badges, robot, gameplay, gameplay_bw, blocks_stitched, special, perimeter_ipad, perimeter_iphone). Run from `source/`.
  `tools/sliceart.py` has the shared cut-out helpers; `tools/uipreview.py` makes a contact sheet of a group.
- `app/ui.js` is the piece kit (9-slice, progress-track clipping, state looks, fixed-width numerals). Not in `tools/build.py`
  yet: `app/ui/` and `fonts/fredoka-latin.woff2` are not shipped until a screen uses them (Batch 2).
- `tools/uiboard.html` draws every piece in every state with live text: `cd source && python3 -m http.server 8765`, open
  `http://127.0.0.1:8765/tools/uiboard.html`.
- Blank plates (`*_blank`) have the lettering removed; the game prints live text on them.
- `tools/studs.py` (run after `slice_ui.py`) builds the full studded block set, `app/ui/blocks/<colour>_<shape>.webp`: every game shape
  (o, h2, v2, h3, v3, q, L a-d) in red, blue, green, yellow, purple, wood and rainbow, plus single white and black squares. Bricks are
  made longer or shorter by repeating one 46 px stud period of their flat middle; colours are re-tints of the red master. Wood
  and rainbow are first attempts (the art has no wood brick; rainbow is a diagonal hue sweep). `tests/blocks.test.cjs` checks
  every shape + colour a level uses has a picture.
- Assembly Batch 2 (gameplay screen): `app/art/screen_frame.webp` (the stitched leather frame with brass corners, from the perimeter
  sheet) is stretched over the whole phone screen with `workshopUI.nine` in `game.js` `draw()`; the corner gears that used to turn
  on the gameplay screen are gone on phones (kept on wide/iPad screens). `ui` is now in `tools/build.py`'s script list.
  `tests/browser/features.js - blocks` can fail under load (intro pictures are timed); run it alone to confirm.
- Blocks now draw from the studded art (Batch 2b): `draw.js` `artBlock()` reads the shape from the cells and uses
  `app/ui/blocks/<colour>_<shape>.webp` (loaded as `blk_<colour>_<shape>`; `tools/build.py` ships the folder). **To replace the art, drop
  new files with the same names in that folder (regenerate with `tools/studs.py` or overwrite by hand), rebuild and test.** Bricks with an
  emblem (arrows, signs, shells, screws, drivers) use the same art with the studs smoothed out under the emblem (`plain()`); a shape or
  colour without a file falls back to the old code-drawn brick. The art is ~93 px per cell, so it is slightly soft on 3x screens.
- Assembly Batch 3 (main page): `map.js` `mainPage()` draws the header (portrait ring, world plaque, coin pill, settings), the train-event
  progress bar (only on a train day; `trackPiece`/`eventBar` build it from the art's caps and a clear stretch of its middle so rivets never
  stretch), the big PLAY button with a HARD tag, and the bottom row Daily / Events / Shop / Achievements. Pieces load as `ui_<name>`
  (app/ui/main) and `uim_<name>` (app/ui/map). Hit boxes are in `main.js` `placeMap()` and must match the drawing. Daily, Events, Shop
  and the train are no longer side icons (`low:true` in `arcade.js` keeps them in `icons()`, undrawn). Nodes: finished = `node_0..3` (stars
  built in, number in the window, no tick), locked = padlock only, current = glowing octagon (`node_hard` when hard). The Achievements
  button only says "coming soon" until that screen exists.
- Train popup ("Marble Mail" and the other train names, `store.js` `train()`): now two columns of cars on an S of track. Car 0 (the one to collect) is top left, the train runs toward it,
  and the line comes in at the bottom right (a U of rail under the last row, since the last car is on the left with 8 cars). Positions come from the car's index, so a different
  number of cars still lays out. Each car says Claim (open), Free + lock (not open yet, with a line on what opens it), the price (the paid car) or a tick (collected).
  The popup uses the `fit` mode (`more.fit` in `main.js`) so all of it shows without scrolling on a small phone. Rules in `style.css` under "the train".
- Train rules (Kelly, Dec 29): the train advances. `campaign.js` `train()` gives each car `place` (its slot among cars still on the track), `top` (place 0 or 1), `claim` (top, open, not the pay car,
  not collected) and `gone` (collected, or the pay car once bought). Only a car in the top two places can be claimed (`claimCar`). Cars 0 and 1 show their win objectives and turn to Claim when met;
  the cars behind the pay car say Free (locked) until the pay car is bought and they reach the top two. Collected cars leave and the rest move up. Nothing sets `paid` yet: it waits for StoreKit.

## Assembly Batch 4: popups

- One shared popup skin at the end of `app/style.css` ("assembly Batch 4"): quilted teal panel with gold frame (`ui/popup/gen_panel_big.webp` as a border-image), nameplate title (`day_nameplate.webp`; titles over 18 letters drop the plaque and wrap; `--tf` shrinks long ones), teal pill buttons, orange pill for the primary (`.go`). Pieces are sliced by `tools/slice_ui.py` from `design-assets/screen-reimagining` into `app/ui/popup/` (CSS/DOM only, not in the canvas `art` dict). Run the slicer from `source/` and then `git checkout app/ui/map/node_current.webp` (it re-cuts that one slightly differently each run).
- Pause: robot image, Resume / Restart / Settings / Back to map.
- Out of time (`expired()` in main.js): worried robot + 0:00 clock, "Give it another go.", Try again is the big button, small hourglass / +N seconds coins option, "Hold to see the board". The two live bundles are gone. The Starter Bundle ($1.99, "soon", no real contents yet) shows once, at the first time-out from level 5, via `save.offer('starter')` (mark `offer-starter`); after that it is Store only. No ads, no countdown. Contents and restore behaviour are still open rulings.
- Level complete: plaque on top, stars under it, cream rows for clock/coins, event bars unchanged. Smiling-star art was not made; existing stars are used.
- Daily Challenges: cream rows with icon tile, gold progress bar, green check, dashed prize tray. "Watch an ad to double it" removed (no ads ever): the prize is simply won.
- December Calendar: teal day tiles, green check once visited, cream prize ladder. "Watch an ad to make up" removed.
- Settings: opening Settings from the map or a game now shows a front card (Music, Sound effects, Haptics, Colorblind assist, "More settings", Privacy policy / Support links, Done). "More settings" closes the card and shows the original canvas board (guides, every world, back up, birthdays, family code, start over). Coming back from a sub-screen goes straight to the board. The two policy links point at gettribune.com/assets/toy-workshop-privacy.html and toy-workshop-support.html; they open in a new tab, so the iPhone wrapper must open them externally (Alfred).
- Tests: browser tests that used the canvas Settings board tap "More settings" first; "No thanks" on the time-out popup is now "Try again"; the offline test allows exactly those two policy URLs and the page-size guard is 2.1 MB (level data, not art). Known old flake: `features.js - blocks` sometimes fails one level with "drag N counted N-1" (also on the commit before this batch).

## Assembly Batch 5: meta screens

- Shared canvas furniture (`app/stage.js`): `header()` now draws the teal plaque and dark coin pill from `ui/main/` (same as the map); every room (`backdrop()`) is darker; tab buttons are gold-ringed. Room tints were retuned (Toy Hunt dark teal, Love Notes burgundy, Events navy). This touches Toy Hunt, Bookcase, Love Notes, Events, How to Play, Letters, Prize Wheel, Outfit shop, Portrait.
- Love Notes: hearts in a gold-ringed teal capsule, gold-framed cream cards.
- Achievements: new popup (`achievements()` in main.js) opened by the map's Achievements button, replacing the "coming soon" toast. Six medals computed from the save by `campaign.achievements()` (First Win, Star Collector 25 stars, Toy Hunter 10 toys, Perfectionist 10 three-star wins, Love Notes 10, Level 50). Nothing new is stored in the save. "Quick Finish" and "Workshop Regular" from the mockup are not in: they need new counters (win with 30 s left; 5 daily challenges done) and would change the save.
- Welcome: the level-1 intro popup now has the toys across the top, the words on a cream card, and the moving block picture in a gold-ringed teal frame (`more.welcome` in `info()`, `data-welcome` on the dialog).
- Art: `tools/slice_ui.py` now also cuts `ach_*` (from sheet CAA3558E) and `wel_*` (BAD12B8E) into `app/ui/popup/`. As before, run it from `source/` and then `git checkout app/ui/map/node_current.webp`.
- Not re-laid-out in this batch: the Toy Hunt board, the Bookcase shelves/cabinet arch, the Events cards and the How to Play rows keep their layouts (they already matched the mockups closely); only the header, room, tabs and colours changed. The seasonal/Events art (Christmas stocking sweater etc.) is the existing clay art.
- Tests: browser tests that tapped the Settings board now tap "More settings" first (including `cost.js`); a unit test covers the medals.

## Assembly Batch 6: Store + seasonal theming

- The Workshop Store popup (`app/store.js` `open()`) is the mockup layout: month nameplate title, the robot behind a counter with a coin pill, a hanging cream sign ("Tap a card to see what is inside" plus the honest "dollar prices arrive with the iPhone app"), the featured tree/jar card with the month's display scene, cream rows with a quilted tile behind each icon and an orange price pill, big Close. Detail pages (`detail()`, `treeDetail()`) get the month nameplate too (`more.store` in `info()` sets `data-store` and `--np`).
- Seasonal theming: one layout, twelve packs. `tools/slice_ui.py` cuts `nameplate`, `counter` (robot at the bench), `display`, `token` and `tile` from each month's sheet (January from screen-reimagining 50B59259, Feb-Dec from the two zips in `design-assets/seasonal-stores/`) into `app/ui/store/<jan..dec>_*.webp`, plus one shared hanging `sign.webp`. `store.js` picks the pack by the calendar month. `ui/store` is in `tools/build.py` FOLDERS. Not used yet: the month `token` piece (the store uses the live event's sticker instead).
- Locked prices (Dec 28/29 rulings): Starter Bundle $1.99 (always listed, "Once"), holiday special $4.99 (only while an event is on), Tool Pack $1.99, coins 100/$0.99, 350/$2.99, 800/$5.99, Refill hearts 900 coins. Removed: the "Watch a short ad" card, the $3.99 Workshop Bundle, and the leftover calendar ad helper `watch()`. Pack CONTENTS are provisional (Starter = 5 hearts + 250 coins + 2 of each tool; Tool Pack = 2 of each tool + 2 hints) until Kelly/Drizzle rule on them. The $5.99 Bonus Pack card is shown as coming soon (contents not designed yet).
- States: Refill hearts shows "Hearts are full" / "Not enough coins" on a disabled button and a dimmed price. Owned/sold-out states need real purchases (StoreKit) and are not built.
- Tests: no test changes needed; the flaky `features.js` lose/blocks timing checks also fail on the previous commit.

## Rulings applied (Dec 29, Kelly via Muse, confirmed by Kelly in chat)

- Eight medals: `achievements()` adds Quick Finish (win with 30 s left, need 1) and Workshop Regular (all three daily challenges done on 5 days). New additive save field `feats:{quick,dares}` (saves.js, validated with `counts`, older saves default to 0; save key and version unchanged). `win()`/`winPuzzle()` take a last `quick` argument (`round.remainingMs >= 30000`, from game.js); `dared()` bumps `feats.dares` the moment today's third challenge is done.
- Ads are gone from the code: `doubleDare()`, `makeUp()` (calendar), the `ad` stand-in popup and `env.ad` are removed; their unit tests updated.
- Store: Starter Bundle = 5 hearts + 250 coins + 2 of each tool; a $5.99 "Bonus Pack" card marked Soon (button says "Coming soon", no contents yet).
- Kept as ruled: Bookcase / Events layouts until Kelly's phone check.

## Brick art rebuilt (Dec 30)
- Source pictures in `design-assets/bricks/`: `red_block_1024.png` (Kelly's transparent red single), `wood_sheet.png`, `rainbow_sheet.png` (Kelly's own Gemini bricks, one of every shape on a sheet).
- `python3 tools/make_blocks.py` (run from `source/`) rebuilds all 72 files in `app/ui/blocks/`: the solid colours are made from the red single (cut between studs, lengthened with plate for bars and square, corners from the square), recoloured so each brick averages exactly its palette hex (red D52F29, yellow F2CB22, green 2A954A, blue 1B6BAF, purple 7D3E90, white EBE6DF, black 2B2E35); wood and rainbow are cut from the sheets with no recolouring. It prints a report (stud counts vs expected, spacing, colour match). A few corner bricks show "CHECK" there: the detector finds extra matches on the plate; the pictures were inspected by eye and are fine.
- Wood and rainbow bars are made exactly N cells long (cut between studs, plain plate widened), by `exact()` in make_blocks.py.
- Orange (new in the palette) is not built: no level uses it. The plus brick is on both sheets but no level uses it, so it is not shipped.
- `PAINT` in `app/draw.js` and `RAIN` in `app/fittings.js` use the same hexes, so gates and fittings match the bricks.

## Assembly Batch 7: splash, icon, loading (Dec 30)
- Opening page = Kelly's wooden-block splash (`design-assets/final-fixes/wooden_block_splash.png`, no studded bricks at the robot's feet). Shown at its own aspect ratio, centred, with a blurred copy filling the rest of the screen (iPad landscape shows it narrow). It is inlined into the page from `source/assets/splash.webp` (build replaces `SPLASH_URL`), so it paints before anything else loads and in the Claude page. `index.html` is ~2.3 MB; the size guard in `tests/offline.test.cjs` is now 2.4 MB for that reason.
- The bottom plaque of the picture is the progress bar (`#bar` fills the cream slot, text "Winding everything up…") and then the "Tap to play" button. Same element ids as before (`loading`, `bar`, `loading-words`, `start`), so `main.js` `opening()` is untouched; only the failure branch now adds `.failed` and puts "Try again" in the splash.
- Web icons (`offline/icon-512/192/180.png`, `icon-mask-512.png`) now come from the final App Store icon `design-assets/app-icon-1024.jpg`; the maskable one is the same full-bleed picture. Manifest `background_color` is now #04161d to match the splash edges.
- `ios/` is Alfred's and was not touched: its AppIcon and launch screen should use `app-icon-1024.jpg` and the splash picture.
- `blocks` and `lose` browser checks are timing-flaky (fail the same way without this change).

## Plus brick art (Dec 30)
- `make_blocks.py` now also builds the plus `x` (3x3 cross, 20 studs): red, yellow, blue, green, purple from the red single (arms get the single's own edge on the sides that face a cleared corner), wood and rainbow from Kelly's sheets (stretched ~3% to 309x309). Faint tone patches at the inner corners of the solid ones.
- No level uses the plus yet. Rule found: a piece leaves through a gate only if its whole cross-section fits the gate span, so a plus (3 wide) needs a span-3 gate (579 of the 4,671 campaign gates are span 3); a span-2 gate makes the level unsolvable (checked with the solver). Test level (red plus, 7x7) solves in 5 drags, proven.

## Plus blocks earlier (Dec 30)
- Seven early levels now carry a plus: 41 (first, "New block shape: the cross!"), 52, 58, 68, 74, 84, 95. Before this the first plus was level 102. Same level numbers and ids, so saves and stars are untouched.
- Made with `node tools/enrich.cjs plus 41 52 …` (then `node tools/enrich.cjs news`, build). A plus grows from a plain bar or takes the place of up to two small plain blocks (`growPlus`); the level is solved again, played through by the engine, and the gentlest solution is kept. Block ids are renumbered p1, p2 … because packing needs no gaps.
- Checked: 208 unit tests, real-pointer playthrough of levels 38-100 (all won with three stars). Not on the private page yet.

## Round 24: store squares, calendar, Daily clipboard (Dec 30)
- Workshop store: cards are squares, three across (`.goods` grid in `app/store.js`, CSS at the end of `style.css`); price hangs off the bottom edge, tag ("Once", "Soon", "N days left") off the top; the month's tree card stays full width. One-word card names via `short:`. The "Prices in dollars…" line is gone. Store nameplate text sits 7px lower.
- Calendar: a visited day shows only a check mark, centred (`ui/popup/gen_tile_check.webp` redrawn); no numeral. Orange pill: padding 12px, 25px so "Come back tomorrow" is one line.
- Daily button: `ui/main/btn_daily_blank.webp` is now the tile without the clipboard; `btn_daily_clip.webp` is the clipboard alone, drawn in `map.js mainPage`. While `dares().ready` (all three done, prize not taken) it turns on its centre and jiggles for ~1.1s every 4.2s; not with reduced motion.

## Opening page fix (Dec 30)
- A file removed from the private Claude page (to stay at 512) while the build still listed it made loading fail ("The workshop could not open"): the loader asks for every picture in the art folders. Rule: never drop a page file the build still lists; delete it from `app/` too (`ui/main/play_hard.webp` was unused and is gone).
- The splash slot now matches the plaque's cream recess (left 19.3%, top 90.5%, width 59.6%, height 2.75%); the error line is smaller (3.1cqw) and centred.

## T, I, Z, S brick art (Dec 30)
- 28 new files `ui/blocks/<colour>_{t,i,z,s}.webp` (red, yellow, blue, green, purple, wood, rainbow), all 3 x 2 cells; `BRICKS` in `draw.js` maps them. Made by `tools/make_blocks.py` (`carve()` takes a rectangle of cells, clears the missing ones and gives the cells beside them the single's own edge). Wood: Kelly's 3-bar stacked twice, then carved. Rainbow: bands read from her plus (they run along x+y) laid over the red brick's shading (`python3 tools/make_blocks.py rainbow` rebuilds only these). The generator's stud check flags many of the new solid shapes: false positives, looked at.
- The build is now 558 files; the private page is capped at 512 files, so these are not on it.

## White fringe on the bottom tiles and PLAY (Dec 30)
- `tools/defringe.py` pulls the alpha in 2 px and repaints the rim colour from just inside, for pieces cut from a white sheet. Applied to `ui/main/btn_{daily,events,shop,achievements}` (+ `_blank`) and `play`/`play_blank`. Pale rim pixels fell from ~125-170 per piece to under 10. Run it again on any new piece cut from white. Kelly's own background-removed sheet had lost the Achievements tile, so the old cut was kept and cleaned instead.
- Not changed: the web copy (top level) still has the old pieces until Kelly approves a release.

## Kelly's transparent Achievements pieces (Dec 30)
- `design-assets/transparent-assets-dec30/` holds her background-removed zip. `source/tools/place_transparent.py <that folder>` writes the 24 `ui/popup/ach_*.webp` from it: leftover pure white is cleared, the rim is defringed (`tools/defringe.py`), pieces cropped tight. Her cut of the rocking horse had see-through patches in the cream body and legs, so the horse is the earlier whole piece (`ach_horse_intact.webp`) cleaned the same way.
- The `wel_*` and `gen_*` copies of the same art (Welcome and other popups) were not replaced.

## Other popup pieces defringed (Dec 30)
- Kelly asked to replace "the other popup copies" with her transparent pieces, but `wel_*`, `gen_*`, `day_*`, `out_*`, `set_*` are different art from her zip (other horse, ring stack, pills, icons), not copies. So all 75 of them were defringed in place instead (`tools/defringe.py`, pull 2 px) and the see-through gaps under the two rocking horses (`wel_horse`, `out_horse`) were cleared. Swapping to her art would change the look: needs her yes. Not yet in the web copy.

## White under the popup art, quilt overlay (Dec 30)
- `tools/whiteshadow.py`: the grey-to-white drop shadow baked under/beside pieces cut from white sheets is turned into a soft dark shadow (only grey pixels that touch the outside, in the lower half, at most 12 px in). Applied once to every `ui/popup` piece except `ach_*`. Do not run it twice on the same piece. White gaps inside the horses, the trophy handles, the speaker waves, haptics and the worried robot were cleared. The hourglass glass and the no-items sign keep their white on purpose.
- The popup panel now uses the quilt art for its whole inside (`border-image ... fill`); the CSS diamond lines and gradient drawn over it (the "overlay") are gone. The doubled title placard was the baked shadow of `day_nameplate`.
- `features.js` check "level 901 explains Steamed-up exits" fails here and failed before this change too: not looked into.

## Main page header and bottom row (Dec 30)
- Bottom buttons: `tools/bottom_buttons.py` sets each icon (cut from the old button pictures kept in `design-assets/main-buttons-old/`) on the clean tile of the side buttons (`art/tile.webp`, where the daily gift sits). Writes `ui/main/btn_*_blank.webp`. Daily is the bare tile; its clipboard is `btn_daily_clip`.
- PLAY, world plaque and coin pill: `tools/erase_text.py` rubs out only the letters, painting from the nearest clean pixels of the same row. This replaces the flat middle strip that showed as a lighter "overlay" with a seam behind the text. Plaque, coin pill, gear and portrait frame also defringed.
- Not yet in the web copy.

## Cart knobs (Dec 30)
- `tools/brass_knobs.py` repaints the small white round knobs on the block carts (`app/cars/car2..5.webp`) in rail brass; they read as stray white dots on the map. Run once on the originals (backup of the old sheets is not kept in the repo; git history has them).

## Game Center, reminders, iCloud: the page's side (Dec 30)
Kelly's rulings: every game has Game Center, opt-in local reminders, and iCloud save sync. `app/native.js` (page to app and back) and `app/merge.js` (two saves into one) are done and tested (`tests/native.test.cjs`); the app side in `ios/` is Alfred's. With no app around (`webkit.messageHandlers.app` missing) every call does nothing.
**Page to app** (`webkit.messageHandlers.app.postMessage({...})`, same handler as buzz/copy):
- `{gc:{achievements:[{id,percent}], scores:[{id,value}]}}`: report to Game Center. Ids `com.gettribune.toyworkshop.ach.{first_win,star_collector,toy_hunter,perfectionist,love_notes,level_50,quick_finish,workshop_regular}` (percent 1-100; 100 = earned) and leaderboards `com.gettribune.toyworkshop.lb.stars`, `com.gettribune.toyworkshop.lb.levels` (all-time, higher is better). Only changes are sent. Reply with `workshopNative.ack(['id',...])` once reported, so they are not sent again; unacknowledged ones are re-sent on the next change.
- `{notify:{plan:[{id,at,kind,title,body}]}}`: the whole list of local notifications wanted (`at` = ms since 1970, local 10:30, at most one a day, next seven days). Clear every pending one first, then schedule these. Sent on each open and on each save change, only when the list changed. The list is empty when Reminders is off.
- `{notify:{ask:true}}`: ask for notification permission now (the page has already shown its own friendly screen). Reply `workshopNative.permission('granted'|'denied')`. If denied, schedule nothing.
- `{cloud:{save:"<json text>"}}`: the current save, to write to iCloud (key-value store or a file in the ubiquity container). Sent after each change.
**App to page:** `workshopNative.cloud(jsonText)` whenever the iCloud copy is new or changed (also once at launch). The page merges: best stars/levels/toys/medals from both, the rest from the copy played more; the old local copy is first set aside under `toy-workshop.save.before-sync`.
The Reminders row in Settings only shows inside the app (it needs `webkit.messageHandlers.app`). New setting `settings.reminders` (false), additive; save version stays 1. Reminder wording in `LINES` (native.js) is approved by Kelly (Dec 30), emoji included.

## Daily streak (Dec 30)
`streak:{day,count,best}` in the save (additive, save version stays 1, decoded with `counts`). `checkIn()` in `campaign.js` advances it once per day: yesterday's day continues it, a missed day starts again at 1 (no punishment), the best is kept. `streak()` returns `{count, best}` (count is 0 if she has not been by since yesterday). The calendar popup shows "N days in a row" from 2 days on. It pays nothing yet; rewards would be a separate ruling. `merge.js` keeps the further-on streak and the best of both. Tests in `tests/native.test.cjs`.

## Clean gates (Dec 30)
Kelly's ruling: the exits use the clean arched doorway from `app/ui/gameplay/blue_top_gate.webp`, not the worn look. `tools/make_gates.py` tints that one picture to every palette colour (red, orange, yellow, green, cyan, blue, purple, white, black, iron for a spent exit, rainbow as a sweep) and turns it so the outer bar is on the left: `app/art/gate_<colour>.webp`. `exitArt` in `app/draw.js` draws it in the exit's frame with the ends fixed and the middle stretched (any span, all four sides): the channel and inner lip under the blocks, the riveted outer bar over them with a shadow from the top left. No wear or darkening is added. The old `exit_*` pictures are still in `app/art` and used only as a fallback (`exitArtOld`) if a gate picture is missing. The closed slatted shutter (blocks still to leave) is separate and unchanged.

## World names (Kelly, Dec 31)
Worlds 2 to 6 are now Candy Factory, Frosty Orbit, Dino Jungle, Screwdriver Bay and Layer Cake Peaks (were Clockwork Atelier, Candy Kitchen, Gift-Wrap Hall, Parade Street, Paint Studio); each has five new area names. Names only: colours, backgrounds, trophy art and toys are still the old themes, so a world's look does not yet match its name (e.g. Candy Factory still shows gears and clocks). Where names live: `app/worlds.js`, `WORLDS` in `app/campaign.js`, the trophy names in `app/toys/shelves.json`.

## Streak pay (Drizzle's ruling, 13:13 EST Dec 31: combine both)
Days in a row pay two things with the day's gift (claimGift): coins each day, growing then capped (10, 15, 20, 25, then 30 a day from day 5), and milestone gifts once per run at 3 days (100 coins), 7 (one of each tool), 14 (300 coins), 30 (a toy) and 60 (an outfit item). No extra weekly tool. Never hearts. `STREAK_COINS`, `RUN` and `runGifts` in `app/campaign.js`. The save's `streak.paid` is the last day-count already paid, so nothing is paid twice (a missed day starts again at 10); older saves without it still load (`saves.js` fills 0); merge keeps the larger `paid` up to the further-on count. The calendar says "N days in a row" and "+X coins a day · a gift at D days".

## Tutorial (first three levels)
Played for the first time (the level just after the last one finished, levels 1 to 3, not hard), a coach in `app/game.js` (`COACH`, `coaching`) shows the moves: level 1 every move with the robot saying what to do ("Drag the glowing block where the arrow points", "Take the glowing block out through the door of its color!", "Tap the glowing block to turn it"), level 2 the first move ("Blocks get in each other's way. Slide one aside!"), level 3 only the words ("Clear every block before the clock runs out. Fewer moves earn more stars."). It reuses the lightbulb's hint (glow, dashed target, arrow, `followRoute` from the campaign solutions) for free, plus a white finger that presses, slides along the way and lets go; the lightbulb button still works over it. It never blocks a touch and costs nothing; nothing is saved, so a level played again, or progress restored from iCloud, shows no coach. The level 1 welcome card (`guide.js`) is unchanged and comes first. Reduced motion: the finger stays still.

## No coins for playing without items (Kelly, Dec 31)
She does not want anything to reward holding items back. `BONUS` in `app/campaign.js` is 0 (the win code still marks `perfect` for the Perfectionist medal, and paid nothing), and the daily challenge "Win a new level without using items" became "Win a new level" / "Win 2 new levels" / "Win a level with all three stars". Stars still drop with items used (`rate(items)`); not changed, awaiting her word.

## Train pop-up (Kelly, Dec 31)
`train()` in `app/store.js`: cars are one fixed size (126x124) on every screen, placed absolutely on the S of track (`slot`), each hitched to the car behind it (`.hitch`). Collecting a car makes it drive off (`.off`), then the cars behind roll up together (CSS transitions on left/top) and the next hidden car fades in from the bottom. Only as many rows as the pop-up has room for are shown (`room()`, 4 at most, measured against the dialog; recomputed on resize); the rest wait below the edge, unseen and not tappable. No zoom squeeze for this pop-up (`--k` is cleared). Nothing saved or changed in the train rules (`campaign.js` untouched).

## Settings, pop-up size, main page, portrait (Kelly, Dec 31)
- Settings is now one pop-up (`showCard` in `app/settings.js`): Music, Sound effects, Haptics (and Reminders in the app), two volume sliders, Motion, How to play, Back up, My birthday, Our anniversary, Enter a code, Start over, status, privacy and support links. The old canvas control board (switch board, railways, lever, calendars, cover) is no longer reachable; its code is still in the file. "Every world" is gone from Settings (the Every World screen is still reached from the map's title plate). The Colorblind assist switch was taken out of the pop-up (Kelly: it will not be in this game); the `symbols` setting and drawing code remain, unreachable.
- Every pop-up is one size on every screen: 372 wide, 780 tall at most, scrolling inside past that (`#dialog` CSS, `max-width:none` is needed to beat the browser's own dialog limit). A screen too small shows the same pop-up scaled down whole (`sizeDialog` in `app/main.js`, CSS `scale:var(--ps)`); it never reflows. The older `fit()` squeeze still runs for the pop-ups that ask for it.
- Main page: the words under Daily, Events, Shop and Achievements are gone (the buttons keep their spoken labels). The stray white specks in `ui/main/btn_shop_blank.webp` and `btn_achievements_blank.webp` are painted out.
- "Who is playing?" now comes after the opening page's tap, not behind it; the daily calendar waits until it is answered.

## Worlds 2-6 themed to their stations (Drizzle's ruling 14:46 EST Dec 31: keep the scrolling map, the pictures are reference only)
`app/worlds.js` rows for Candy Factory (green and red, gold stripes, sprinkles), Frosty Orbit (night blues, icing-white edge like snow, glitter), Dino Jungle (jungle greens, leaves, petals), Screwdriver Bay (sea blue, wave foam, bubbles) and Layer Cake Peaks (frosting pinks, dripping edge, sprinkles): new cloth colours, patterns, trim and air, and new beside-the-track toys. The toy sheets `app/scenes/t02..t06.webp` are made by `tools/make_props.py` from the toy shelves (`app/toys/*.webp`), in the same order as each world's `toys` list; change both together. The reference pictures stay in `design-assets/world-backgrounds/`, unused by the game.

## Settings trimmed, back arrow, event bar, music after background (Dec 31)
Settings now: Music, Sound effects, Haptics, How to play, Back up, Start over, links. Removed: volume sliders, Motion choice, birthday, anniversary, Enter a code (the code can still be pasted from Back up). A round back arrow (`ui/main/back_button.webp`, `.tback`, appended to the dialog) replaces Done. Train bar on the main page now shows the time left in the day (24 h = full) with solid studs aligned to the track window. Train cars no longer say "After the $ car". `app/sound.js`: after the game comes back from the background the tune is restarted (`stale`, `revive`), now or on the next touch.

## Win screen: stars, praise words, longer clocks (Dec 31)
Bug: the stars drew off-centre and too small in the win popup. Cause: the popup got `scale:var(--ps)` in the pop-up size change, and any `scale` makes the dialog the containing block of the `position:fixed` canvases inside it (`#party`), so stars and hearts were stretched. `app/stars.js` and `app/hearts.js` now draw in screen pixels from the canvas's own rect (`zoom`), and star size/spacing shrink with a scaled popup. Title is now a praise word (`PRAISE` in `app/main.js`, by stars), no "left on the clock" or items-used lines. `ROOM = 1.7` in `app/game.js`: every clock runs 1.7x the level file (rounded up to 5 s), so level 25's 39 s is 70 s; tune `ROOM`, the level files are unchanged.

## Start over is a red toggle; train bar backing (Dec 31)
Settings: "Start over" is the last toggle row (red, off art tinted red: `ui/popup/set_toggle_red.webp`); flipping it closes Settings and opens the same "Start all over?" warning. The train bar on the main page has a solid dark backing (map showed through the art) and the orange fill has a rounded end (`eventBar` in `app/map.js`).

## Stars pill squashed on busy win screens (Dec 31)
On a win screen with many rows (level 25: coins, toy, stamps, two event bars) the dialog is a flex column and `#stars` shrank below its 112 px, so the stars sat outside a flat pill. `dialog.fit #stars, h2, #dialog-body, #extras, #dialog-actions` are now `flex:none`; `fit()` shrinks the content (`--k`) instead.

## Calendar popup hidden under its buttons (Dec 31)
Her phone showed the calendar's prize card cut off by "Open today's gift". The popup was at its max height, so the content scrolled inside while the sticky buttons covered the card's last rows. Now the max height is 860 px, and `sizeDialog()` in `app/main.js` counts content that scrolls inside the popup (`scrollHeight`) so the popup is scaled down whole until nothing scrolls. Not reproduced exactly (my fonts fit); tested by forcing a taller card.

## Rotation (Dec 31)
Web side: the page already lays out for a phone held sideways (map in a centred column with the side icons beside it; levels lower and wider with the clock and tools beside the board; popups scaled to fit) and re-lays out when the window turns, with no errors (tested by turning a 393x852 window to 852x393 and back on the map, in a level and over the Pause popup). New: `insets()` / `safe` in `app/main.js` read the notch and home-bar safe areas (`env(safe-area-inset-*)`, only used when held sideways) so nothing sits under the notch; `orientationchange` also re-lays out. Checked with simulated insets only, not on a notched phone.
For Alfred (`ios/`, not touched): `ios/App/Info.plist` has `UISupportedInterfaceOrientations` = Portrait only for iPhone. For rotation add `UIInterfaceOrientationLandscapeLeft` and `UIInterfaceOrientationLandscapeRight` to it (iPad already lists all four). `Main.swift` already uses `contentInsetAdjustmentBehavior = .never` and the page has `viewport-fit=cover`, which is what the safe-area code expects.

## Handover status for Alfred (Dec 31, after Kelly's final rulings)
Rulings that stand (Kelly, via Muse): the star drop with items used stays (3/2/1 stars; stars are the skill score); iCloud carries the save across devices, Game Center is achievements and leaderboards only, never the save (decision 69); the Bonus/Pro Pack is dropped entirely, including its coming-soon card (the store has Starter, Tool Pack, coin packs, the holiday special and the hearts refill); LICENSE is in the repo root: all rights reserved, holder Kelly Johnson, code and art.
Done and in the web copy: everything in this file up to rotation (page re-lays out when turned, stays clear of the notch and home bar), the page-side hooks for Game Center, reminders and iCloud (`app/native.js`, `app/merge.js`, see "Game Center, reminders, iCloud").
For Alfred in `ios/` (not touched by Claude): (1) Info.plist: add `UIInterfaceOrientationLandscapeLeft` and `UIInterfaceOrientationLandscapeRight` to the iPhone `UISupportedInterfaceOrientations`; (2) copy the current top-level game files into the app (the copy inside `ios/` is old); (3) wire Game Center, local reminders and iCloud to the page messages, and add the capabilities and App Store Connect ids; (4) StoreKit 2 purchases and Restore Purchases (the Store screens exist but buy nothing; prices are in `app/store.js`); (5) app icon and launch screen should use `app-icon-1024.jpg` and the splash picture.
Not done: Android; native Swift.
Not verified on a real phone or iPad: the latest batches, music restarting after the app returns from the background, the notch safe areas (simulated only). Known failing browser checks: level 901 ("Steamed-up exits"), the pumpkin double-pay check in `extras.js`; "lose: stars dangle and drop" timing fails on some runs.

Privacy manifest: a draft is in `source/docs/PrivacyInfo.xcprivacy` (no tracking, no data collected, no required-reason APIs used by the wrapper today). Alfred: copy it to `ios/App/`, add it to the App target, and add an `NSPrivacyAccessedAPITypes` entry if any code you add uses UserDefaults, file dates, boot time or disk space. Confirm against the final build before submitting.

Launch screen: `source/docs/launch-image/` has a ready `LaunchSplash.imageset` (Kelly's splash, unchanged) and steps for Alfred to replace the flat-colour launch screen in `ios/`. The app icon in `ios/` already matches the final one.

App Store Connect: `source/docs/APP_STORE_CONNECT.md` lists products and prices, Game Center ids (with the `com.gettribune.` prefix the code really uses), capabilities, privacy and age-rating answers and review notes, with the decisions still open for Kelly.

## Kelly's Jan 1 rulings (via Drizzle) and what changed
- Monthly tree ($2.99) and train car ($1.99) dropped for version 1. The store no longer shows the tree card (its code is removed); the ribbon-runner train is now two cars, both opened by wins (`CARSET` in `app/campaign.js`; a save's old `paid` field is kept and ignored).
- No Restore Purchases button (every product is a consumable); the game has none.
- Starter Bundle is once per player: `own('starter')` / `owned('starter')` in `app/campaign.js`, kept in `marks` (joined by the iCloud merge); the store card and the out-of-time offer hide once owned. Nothing calls `own` yet: it is for the StoreKit success path.
- Age rating: answer honestly, accept Apple's rating, keep the wheel and scratch cards.
- Smaller audio applied: music 48 kbps, effects 80 kbps (same lengths, so loop points and effect offsets are unchanged); the build went from 45.3 MB to 40.3 MB; `tests/browser/sounds.js` still finds every effect and tune audible, unclipped and seamless.
- Private Claude page: skipped, web version is enough.
- Privacy page on gettribune.com is stale in three places: `source/docs/PRIVACY_PAGE_CHANGES.md`.

