# Toy Workshop Play — Checklist

Started Dec 27, 2026, in the Toy Workshop Play chat.
Repo: Solid89/toy-workshop-play · Claude: Slack #toy-workshop · Kelvin/Alfred: ios/ + TestFlight/App Store uploads (Kelvin's word)

## Done
- [x] Playable game — 1,000 levels / 20 worlds built; internal TestFlight 1.0 build 3 (Dec 27, 2026); build 3 reportedly targets iOS 16 — confirm with Kelvin/Alfred and set iOS 18 floor (Dec 28 audit)
- [x] Reskin art complete in `design-assets/` — all screens, seasonal stores (12 months), robot animation, gameplay/perimeter, gap assets, final fixes
- [x] `design-assets/ASSEMBLY-SPEC.md` written and posted to Claude in #toy-workshop (Dec 27, unacknowledged)
- [x] Decisions locked Dec 26: no ads ever; all main levels free; coin/item bundles; native StoreKit 2; locked content visible from level 1; free scope in first listing lines. (Dec 26 price ranges $1.99–$2.99 / $4.99–$6.99 and "v1 ships 6–8 worlds" SUPERSEDED Dec 27 — exact prices and first-6-worlds below win; do not build from the ranges.)
- [x] Final fixes Dec 27: 8 iPad landscape mockups; wooden-block splash (studded-brick swap done in art); level nodes, world stations, difficulty placards; train-car variants (Claude picks); App Store art zip in `final-fixes/`
- [x] Final App Store icon Dec 27, 2026: `design-assets/app-icon-1024.jpg` (1024×1024, commit 281a629), supersedes earlier icon art; Claude told in #toy-workshop
- [x] Design calls Dec 27: completed nodes = stars + level number, never checkmarks; robot rides the train car station → level → station and auto-jumps into each world's themed car (no player car selection); achievements pay exactly one reward each (coins, a tool, or a collectible)

## Batch 0 rulings (Kelly, Dec 29, 2026)
- [x] Solver baseline clean: 0/1,000 broken, solutions replay as finger play, 200 tests pass, levels 1–300 clean
- [x] Worlds renamed/re-themed to match art (Toy Workshop, Candy Factory, Frosty Orbit, Dino Jungle, Screwdriver Bay, Layer Cake Peaks); levels/order/mechanics unchanged; listing twist claim removed (mechanics start in world 1)
- [x] Tighter clocks kept (live from level 15); listing timer line corrected to honest wording
- [x] Out of Time: buy-time offer (coins/Sand Timer) + Starter Bundle once at first fail from level 5, then Store only; Try again stays biggest, no ad, no countdown pressure
- [ ] Claude to check black/white blocks in new block art for crowded boards

## Next — assembly (Claude, usage resets Tue Dec 29, 9am)
- [ ] Batch 0 preflight (Dec 28 Duet audit): Claude confirms it read ASSEMBLY-SPEC.md + Dec 27 kickoff + Slack override note (posted Dec 28, 2026), flags any stale spec lines (old prices, 6–8 worlds, feedback/opening), gates build to worlds 1–6, solver baseline on all 1,000 levels; stop for Kelly phone check after each batch
- [x] Kickoff prompt posted to Claude in #toy-workshop Dec 27, 2026 (with all four Dec 27 decisions); Claude reads when Kelly prompts him, usage resets Tue Dec 29 9am
- [ ] Reskin assembly per spec — every screen in the new cartoonish style
- [ ] Manufactured states: Store owned/sold-out badges; splash loading bar
- [ ] Slice the 6-panel background grids (world-map + gameplay-surround pairs); watch empty-states robot cap drift and LEGO-like block studs in assembly
- [ ] Store mockup placeholders (prices, watch-an-ad card) must not be built literally — no ads, real prices only
- [ ] Bookcase shelf bay tiled/stretched full-width; Toy Hunt reveal frame swaps the baked-in truck for the actual prize toy
- [ ] Delete reference screenshots after the reskin lands
- [ ] Achievements (one payout each), item-unlock popups with tutorial, event-complete popup wired
- [ ] Core to native Swift before launch — level data, stored solutions, and solver tests carried across intact (suite runs all 1,000 levels)
- [ ] Build order per spec: design system → gameplay + robot placard → main page/map → popups → meta screens → Store/seasonal theming → splash/icon/loading
- [ ] Robot rig/emotions and code effects (confetti, star bursts, exit bursts on full-viewport overlay, never clipped)
- [ ] Verify every block shape/color/frozen/candy variant at final quality; list missing ones for Kelly
- [ ] Collectible toys in full color for Bookcase — long project, not one sheet (silhouettes done)
- [x] Level Complete stars decision: smiling, matching the mockup (Kelly, Dec 27, 2026); ornate sheet stars not used there; freeze/no-items icons reuse Daily Challenges pieces
- [ ] Manufacture/slice smiling Level Complete stars (work open; decision above is done)
- [ ] Small states: restore purchases, privacy/terms links in Settings, loading states, empty states (no hearts, no events, bookcase empty)

## Decisions still Kelly's
- [x] V1 worlds decided Dec 27, 2026 (Kelly): first 6 worlds ship in v1 (~300 levels) — Toy Workshop, Candy Factory, Frosty Orbit, Dino Jungle, Screwdriver Bay, Layer Cake Peaks (the six the art covers)
- [x] No premium worlds, decided Dec 27, 2026 (Kelly): all main worlds free including drops; revenue from cosmetics, Pro Pack side chapter, Starter/coin/tool bundles
- [x] Drop schedule decided Dec 27, 2026 (Kelly): one free world every 6 weeks, first drop 6 weeks after launch (launch bugs get first update slot); 14 worlds over ~20 months; art for worlds 7+ still to make per drop
- [x] Exact prices approved Dec 27, 2026 (Kelly): Starter Bundle $1.99 one-time; Pro/Bonus Pack $5.99 one-time non-consumable; coin packs 100/$0.99, 350/$2.99, 800/$5.99; tool pack $1.99
- [ ] Exact coin/tool contents per bundle — Claude economy check against item costs before StoreKit setup
- [x] Pro Pack extra-hard chapter kept Dec 27, 2026 (Kelly): a side chapter off the train route, unlocked by the Pro Pack, never gating a station/world; main-progression HARD levels stay free
- [ ] Design the extra-hard side chapter (level count, source — new levels vs hardest variants; not yet built or defined)
- [x] Ratings incentive decided Dec 27, 2026 (Kelly): reward feedback, not the rating — Settings feedback button pays a one-time coin gift, separate from App Store stars; Apple's review prompt may show unrewarded after a happy moment; never reward opening/rating/5 stars. Feedback destination = kelvin@gettribune.com (Tribune defaults, Dec 27, 2026). Feedback coin gift size still Kelly's to set
- [x] Train carts decided Dec 27, 2026 (Kelly): six world carts are free progression rewards earned at stations; cosmetic alternate carts (golden/rainbow/holiday) may be sold later, post-launch, with a selection UI
- [x] Sound/music decided Dec 27, 2026 (Kelly): reuse existing `audio/` (effects.mp3 + w01–w20 world tracks) for v1; origin unrecorded, so rights/LICENSE check must clear them before commercial release — redo only if it can't

## Platform / polish
- [ ] iPad layouts implemented from the 8 landscape mockups (portrait iPhone, both orientations iPad); iOS 18 floor
- [ ] Accessibility basics incl. Colorblind Assist (color never the only clue); no text selection / iOS callout
- [ ] Immediate tap feedback everywhere; exits never leave a loading screen; no whitish overlay in any state
- [ ] 100% offline; rotating events on local clock with bundled boards; local + iCloud Key-Value saves; local notifications only (turn-on-notifications reward popup deferred)
- [ ] English-only with strings externalized; Apple crash reports (dSYMs on Release), no Sentry; privacy-friendly purchase-event analytics only, no IDFA/ATT
- [ ] Solver/reachability checks + batch QA on the 6-world launch slice first (one broken early level can sink reviews)
- [ ] Kelly phone verdict on feel after assembly (builder verification is not confirmation)

## Store / launch (Kelvin's word on uploads)
- [ ] StoreKit 2 products created and tested (sandbox)
- [x] App Store listing copy approved by Kelly Dec 27, 2026 (`workspace/toy-workshop/APP-STORE-LISTING.md`, timer line corrected); screenshots art already in repo
- [x] Privacy + support policies live Dec 27, 2026: gettribune.com/assets/toy-workshop-privacy.html + toy-workshop-support.html, support kelvin@gettribune.com, first-party analytics, no IDFA/ATT (Tribune LLC defaults, Kelvin-approved)
- [ ] Confirm Starter Bundle restore behaviour (restorable after reinstall = non-consumable) and pin down analytics-vs-100%-offline wording
- [ ] Rights/LICENSE check for artwork and music
- [ ] TestFlight batch from the reskin build; Kelly + Kelvin playtest
- [ ] App Store submission
- [ ] Post-launch world-drop plan

## Open questions from Dec 28, 2026 Duet audit (Kelly/Kelvin decisions)
- [ ] Where does the native Swift core live, and who writes it? Is `ios/Game` an agreed drop zone for Kelly-side build scripts despite "Alfred edits ios/ only"? (Kelvin agreement)
- [ ] Confirm build 3 iOS deployment target; set iOS 18 floor (Kelvin's side)
- [ ] What exactly shows as locked from level 1 (worlds 2–6, Pro side chapter, coming-soon worlds)?
- [ ] Does "train-car variants (Claude picks)" mean Claude picks each world's themed cart?
- [ ] Feedback coin gift size; events bundled-board count for v1; Bookcase silhouettes acceptable in v1 where full-color art is missing?
- [ ] Do the 6-panel background grids cover all 6 launch worlds' backdrops?

## Standing rules
- Alfred edits top-level `ios/` only; Kelly's side owns `source/` and finished game files; ask before touching the other's
- Both push `main`, pulling first; explanatory comments on anything added to GitHub
- Claude reads Slack only when Kelly prompts; any Claude-owned board item also goes to #toy-workshop, signed by both
