# Toy Workshop Play — Checklist

Started Dec 27, 2026, in the Toy Workshop Play chat.
Repo: Solid89/toy-workshop-play · Claude: Slack #toy-workshop · Kelvin/Alfred: ios/ + TestFlight/App Store uploads (Kelvin's word)

## Done
- [x] Playable game — 1,000 levels / 20 worlds built; internal TestFlight build 2
- [x] Reskin art complete in `design-assets/` — all screens, seasonal stores (12 months), robot animation, gameplay/perimeter, gap assets, final fixes
- [x] `design-assets/ASSEMBLY-SPEC.md` written and posted to Claude in #toy-workshop (Dec 27, unacknowledged)
- [x] Decisions locked Dec 26: no ads ever; all main levels free; coin/item bundles; Starter Bundle $1.99–$2.99; Pro/Bonus Pack $4.99–$6.99; v1 ships 6–8 worlds, rest scheduled drops; native StoreKit 2; locked content visible from level 1; free scope in first listing lines
- [x] Final fixes Dec 27: 8 iPad landscape mockups; wooden-block splash (studded-brick swap done in art); level nodes, world stations, difficulty placards; train-car variants (Claude picks); App Store art zip in `final-fixes/`
- [x] Design calls Dec 27: completed nodes = stars + level number, never checkmarks; robot rides the train car station → level → station and auto-jumps into each world's themed car (no player car selection); achievements pay exactly one reward each (coins, a tool, or a collectible)

## Next — assembly (Claude, usage resets Tue Dec 29, 9am)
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
- [x] Level Complete stars: smiling, matching the mockup (Kelly, Dec 27, 2026) — Claude slices/manufactures smiling stars, ornate sheet stars not used there; freeze/no-items icons reuse Daily Challenges pieces
- [ ] Small states: restore purchases, privacy/terms links in Settings, loading states, empty states (no hearts, no events, bookcase empty)

## Decisions still Kelly's
- [x] V1 worlds decided Dec 27, 2026 (Kelly): first 6 worlds ship in v1 (~300 levels) — Toy Workshop, Candy Factory, Frosty Orbit, Dino Jungle, Screwdriver Bay, Layer Cake Peaks (the six the art covers)
- [x] No premium worlds, decided Dec 27, 2026 (Kelly): all main worlds free including drops; revenue from cosmetics, Pro Pack side chapter, Starter/coin/tool bundles
- [x] Drop schedule decided Dec 27, 2026 (Kelly): one free world every 6 weeks, first drop 6 weeks after launch (launch bugs get first update slot); 14 worlds over ~20 months; art for worlds 7+ still to make per drop
- [x] Exact prices approved Dec 27, 2026 (Kelly): Starter Bundle $1.99 one-time; Pro/Bonus Pack $5.99 one-time non-consumable; coin packs 100/$0.99, 350/$2.99, 800/$5.99; tool pack $1.99
- [ ] Exact coin/tool contents per bundle — Claude economy check against item costs before StoreKit setup
- [x] Pro Pack extra-hard chapter kept Dec 27, 2026 (Kelly): a side chapter off the train route, unlocked by the Pro Pack, never gating a station/world; main-progression HARD levels stay free
- [ ] Design the extra-hard side chapter (level count, source — new levels vs hardest variants; not yet built or defined)
- [x] Ratings incentive decided Dec 27, 2026 (Kelly): reward feedback, not the rating — Settings feedback button pays a one-time coin gift, separate from App Store stars; Apple's review prompt may show unrewarded after a happy moment; never reward opening/rating/5 stars. Feedback destination = support email (still to fill)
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
- [ ] Privacy policy + purchase policy drafted Dec 27, 2026 (`workspace/toy-workshop/POLICIES.md`) — approved by Kelly Dec 27, 2026; fill developer name, support email, effective date, analytics provider, hosting URL; confirm Starter restore behaviour
- [ ] Rights/LICENSE check for artwork and music
- [ ] TestFlight batch from the reskin build; Kelly + Kelvin playtest
- [ ] App Store submission
- [ ] Post-launch world-drop plan

## Standing rules
- Alfred edits top-level `ios/` only; Kelly's side owns `source/` and finished game files; ask before touching the other's
- Both push `main`, pulling first; explanatory comments on anything added to GitHub
- Claude reads Slack only when Kelly prompts; any Claude-owned board item also goes to #toy-workshop, signed by both
