# App Store Connect sheet for Alfred and Kelvin (Jan 1, from the code in main)

Everything below is read from the game's code or `ios/`. Items marked DECIDE need Kelly's word. Nothing here has been entered in App Store Connect or checked on a device.

## App
- Name: Toy Workshop. Bundle id in `ios/`: `app.toyworkshop.game`. Category: Games > Puzzle (already in Info.plist).
- Copyright: 2026 Kelly Johnson (LICENSE in the repo: all rights reserved).
- Privacy policy: https://gettribune.com/assets/toy-workshop-privacy.html. Support: https://gettribune.com/assets/toy-workshop-support.html. Kelly confirmed both load; their wording has not been compared with the game.
- Export compliance: `ITSAppUsesNonExemptEncryption` is already false.
- Orientation: iPhone is portrait only in Info.plist today; landscape is on Alfred's list. Screenshots must match whatever ships.

## In-app purchases (prices from `app/store.js`, `app/campaign.js`)
Product ids are proposals. The game has no ads and no subscriptions. Seven products, after Kelly's Jan 1 rulings (via Drizzle): the monthly tree and the train car are dropped for version 1 and are gone from the code.
| Proposed id | What | Price | Notes |
|---|---|---|---|
| `app.toyworkshop.game.starter` | Starter Bundle: 5 hearts, 250 coins, 2 of each tool | $1.99 | shown once after level 5 |
| `app.toyworkshop.game.season` | Holiday Special: 1,000 coins, 1 hour unlimited lives, 1 hammer, 1 hourglass, 2 freezes, 3 hints | $4.99 | only while a holiday event is on |
| `app.toyworkshop.game.tools` | Tool Pack: 2 of each tool + 2 hints | $1.99 | |
| `app.toyworkshop.game.coins100` | 100 coins | $0.99 | |
| `app.toyworkshop.game.coins350` | 350 coins | $2.99 | |
| `app.toyworkshop.game.coins800` | 800 coins | $5.99 | |
| `app.toyworkshop.game.backin` | "Back in the game": 5 hearts + 1 hammer | $1.99 | offered when out of hearts |
Refill hearts costs 900 coins, not money: no product.
- Every product above is a consumable, so there is no Restore Purchases button (Kelly, Jan 1: dropped; the game has none).
- Starter Bundle is once per player, enforced by the game: when the purchase succeeds the page must call `own('starter')` (`app/campaign.js`); the store card and the out-of-time offer then disappear. It is kept in the save's `marks`, which the iCloud merge joins, so it follows her across devices. What is not built yet: the messages between the page and StoreKit (ask the app to buy a product, app replies that it went through, page grants the contents). Claude can design and test that page side with Alfred.
- The store still shows "· soon" and "Coming soon" on real-money items. Those words go once StoreKit 2 is wired; Claude will remove them then.

## Game Center (the page sends these ids; `app/native.js`)
Correction: the ids in the code carry the `com.gettribune.` prefix. An earlier plan post in Slack wrote them without it; the code wins.
Achievements, 100 points each (800 total), all `com.gettribune.toyworkshop.ach.<name>`:
`first_win` (win a level), `star_collector` (25 stars), `toy_hunter` (10 toys), `perfectionist` (10 three-star wins), `love_notes` (10 kind things done), `level_50` (clear the first 50 levels), `quick_finish` (win with 30 s left), `workshop_regular` (all three daily challenges on 5 days).
Leaderboards, all-time, higher is better, no time limits: `com.gettribune.toyworkshop.lb.stars` (total stars) and `com.gettribune.toyworkshop.lb.levels` (furthest level). Game Center carries achievements and scores only, never the save.
Message formats: `HANDOFF.md`, "Game Center, reminders, iCloud".

## Capabilities to turn on
Game Center, iCloud (carries the save; never Game Center), local notifications (no push server needed), In-App Purchase.

## Privacy answers (App Privacy "nutrition label")
- Data collected: none. Tracking: none. No accounts, no ads, no analytics, no network calls of the game's own.
- Her save and the notes and photos he hides in the game stay on the device (notes and photos are not in the iCloud save). The camera/photo string in Info.plist says so.
- Purchases and Game Center are handled by Apple.
- A draft privacy manifest is in `source/docs/PrivacyInfo.xcprivacy`.

## Age rating questionnaire
Kelly's ruling (Jan 1): answer honestly, accept whatever rating Apple gives, and keep the prize wheel and scratch cards. No violence, horror, mature, medical, alcohol, drug, contest or user-to-user content; no unrestricted web access; no user-generated content shared with others. In-app purchases: yes. The wheel and scratch cards give free prizes earned by playing and cannot be bought with money; answer the simulated-gambling question as it honestly reads to you.

## Review notes (paste into App Review Information)
"Toy Workshop is a sliding-block puzzle game for one player. No account or sign-in is needed and it works offline. In-app purchases are optional coin and bundle packs (no ads, no subscriptions). Game Center is used for achievements and two leaderboards; iCloud keeps the player's progress across her devices; local reminders are opt-in and asked for only after the first win. The camera/photo access is only for a private photo the player keeps in the game; it never leaves the device. To see the store, tap the shop button on the map."

## Still open on the code side (not App Store Connect)
StoreKit 2 purchase code, Game Center/iCloud/notification code in `ios/`, launch image (`source/docs/launch-image/`), privacy manifest (`source/docs/PrivacyInfo.xcprivacy`), landscape in Info.plist, copying the current game files into `ios/`.
