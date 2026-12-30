# Toy Workshop: art inventory (from the code, Dec 30)

Counts come from scanning `source/app/**` (what the game loads). "Clean" = has transparency with clear corners. I cannot tell from a file whether it was once cut from a white background; where a source is known it is named. Sizes are the file's pixels; the game scales them.

## 1. Bricks (`ui/blocks/<colour>_<shape>.webp`, 79 files)
Shapes the engine can place: `o` single, `h2`/`v2` bar of 2, `h3`/`v3` bar of 3, `q` square, `a b c d` corners, `t` T, `i` long-stem I, `z`/`s` zigzags, `x` plus.
| Colour | have art | missing art |
|---|---|---|
| red, yellow, blue, green, purple | o h2 v2 h3 v3 q a b c d x | **t i z s** |
| wood, rainbow | o h2 v2 h3 v3 q a b c d x | **t i z s** |
| white, black | o only | h2 v2 h3 v3 q a b c d (+ t i z s, x) |
| orange | none (no level uses it; old stitched set has it) | everything |
- T/I/Z/S are used by many levels (Z in 166). They are drawn in code, in colour, with no brick art: the biggest gap.
- Needed size: 192 px per cell, tight crop at exact cell aspect (e.g. T = 576×384). One transparent picture per shape and colour.
- Source: built by `source/tools/make_blocks.py` from Kelly's red single + wood/rainbow sheets. Clean.
- White and black bars/shapes: `ui/gameplay_bw/` has 8 older pictures (h2, v2, L), `ui/blocks_stitched/` (48 files, o h2 h3 h4 q a t v2 in 6 colours + orange) is the old fallback set, not loaded for shapes that have new art.
- Plus art was in the files but not wired into `draw.js` until today (fixed, commit follows this note).

## 2. Gates / exits (`art/exit_<side>_<colour>.webp`, 44 files)
4 sides (top, bottom, left, right) × 11 colours (red blue yellow green purple orange cyan white black rainbow iron). One picture per side and colour; the game stretches it to the gate span (1 to 4 squares) in two parts (flat piece + rail). Spans over 2 are stretched art, not their own pictures. Gaps: none for the 11 colours; a real span-3 piece (needed by plus blocks) is stretched. Clean transparent.

## 3. Special and emblem blocks, tools (`ui/special/`, 15, and `art/`)
bomb, bulb (hint), candy_green/pink/red, crate_star, gear, gift, heart, ice_cube, ice_gem, ice_shards, lock, rainbow, stone. In `art/`: key, lock, chest, gift_box, gift_lid, hammer, freezeIcon, sand (hourglass), bulb, restartIcon, frost/frost_ice frames, icicles, buffer, wheel, pointer. All clean except `art/frost.webp`, `art/ferns.webp` (overlay textures). Bomb has no separate fuse spark piece (fuse is drawn in code).

## 4. Coins, hearts, stars, medals (`ui/badges/` 24, `ui/main/`, `art/`)
coin_one, coin_pile, coin_stack, gem, heart_full, heart_pair, burst, check, crown_seal, flame, key, laurel, lock, ribbon, snowflake, stopwatch, tag, ticket; medals bronze/silver/gold; trophies bronze/silver/gold. `art/coins`, `art/heart`, `art/heart_empty`, `ui/main/coin`, `ui/main/coin_pill`. Stars: `art/ui_*` and `popup/ach_star`, `wel_star`, `day_icon_star`. All clean. 8 achievement medals: `popup/ach_medal_*` (6 variants) + `ach_trophy`, `ach_wreath`: 8 medals are not each distinct yet (bronze cup/horse/star, gold clock/star only).

## 5. Holiday and event items
Candy canes (`ui/gameplay/candy_cane`, candy blocks green/purple/yellow, `ui/special/candy_*`), monthly store sets `ui/store/<month>_{counter,display,nameplate,tile,...}` (12 months × 5 = 60) + `sign.webp`. Event tokens: `art/tokens`, `workshopStickers` drawn in code. Gaps to check with Kelly: per-month event token art (tokens are code-drawn); `oct_display`, `dec_display` have non-clear corners.

## 6. Collectibles
`toys/` 67 pictures (clay toys, 500+ drawn from them by category sheets), `avatar/` 16 layers (body, face, hair, hat, beard, ears, neck, skin, crests, male variants), `cars/` car2–5 (28-frame sheets) + station1–5, `ui/map/station_*` 7. Cars and stations come from my own renderer (`tools/render3d`), not hand-made; clean.

## 7. UI pieces
- `ui/main/` 22: header plaque, play button (normal/hard), bar, 4 bottom buttons (+ blank versions), profile frame, settings, coin pill, **btn_daily_clip** (new: clipboard alone).
- `ui/popup/` 99: the pop-up kit (cards, pills, nameplates, tiles, panels, toggles, bars) from Kelly's sheets. Clean.
- `ui/gameplay/` 37 + `ui/robot/` 32 (limbs, heads, poses, keys) + `art/bot_*` animated sheets; `ui/map/` 23 (nodes, carts, stations); `ui/placards/` 4; `ui/perimeter_iphone|ipad` 11 each (one `screen_perimeter` not clear-cornered by design).
- Backgrounds `scenes/` 38 (20 opaque world backdrops w01–w20, 18 clear scenes), `art/fabric`, `art/wood` opaque tiles.

## 8. Needed next, in order of payoff
1. Studded T, I, Z, S in 7 colours (28 pictures) — largest visible gap.
2. White and black in all shapes (18) if black/white levels keep shipping.
3. Orange brick set only if a level ever uses it.
4. A true span-3 gate piece per colour (optional; stretching works).
5. Bomb fuse/spark piece, event token art (optional).
