# App Store Connect sheet for Alfred and Kelvin (Jan 1, from the code in main)

Everything below is read from the game's code or `ios/`. Items marked DECIDE need Kelly's word. Nothing here has been entered in App Store Connect or checked on a device.

## App
- Name: Toy Workshop. Bundle id in `ios/`: `app.toyworkshop.game`. Category: Games > Puzzle (already in Info.plist).
- Copyright: 2026 Kelly Johnson (LICENSE in the repo: all rights reserved).
- Privacy policy: https://gettribune.com/assets/toy-workshop-privacy.html. Support: https://gettribune.com/assets/toy-workshop-support.html. Kelly confirmed both load; their wording has not been compared with the game.
- Export compliance: `ITSAppUsesNonExemptEncryption` is already false.
- Orientation: iPhone is portrait only in Info.plist today; landscape is on Alfred's list. Screenshots must match whatever ships.

## In-app purchases (prices from `app/store.js`, `app/campaign.js`)
Product ids are proposals. The game has no ads and no subscriptions.
| Proposed id | What | Price | Notes |
|---|---|---|---|
| `app.toyworkshop.game.starter` | Starter Bundle: 5 hearts, 250 coins, 2 of each tool | $1.99 | shown once after level 5 |
| `app.toyworkshop.game.season` | Holiday Special: 1,000 coins, 1 hour unlimited lives, 1 hammer, 1 hourglass, 2 freezes, 3 hints | $4.99 | only while a holiday event is on |
| `app.toyworkshop.game.tools` | Tool Pack: 2 of each tool + 2 hints | $1.99 | |
| `app.toyworkshop.game.coins100` | 100 coins | $0.99 | |
| `app.toyworkshop.game.coins350` | 350 coins | $2.99 | |
| `app.toyworkshop.game.coins800` | 800 coins | $5.99 | |
| `app.toyworkshop.game.backin` | "Back in the game": 5 hearts + 1 hammer | $1.99 | offered when out of hearts |
| `app.toyworkshop.game.tree` | Monthly featured tree | $2.99 | button exists, disabled; DECIDE if it ships |
| `app.toyworkshop.game.traincar` | Third car on the ribbon-runner train | $1.99 | the train shows this price on one car |
Refill hearts costs 900 coins, not money: no product.
- Every product above is a consumable (nothing is permanent). Apps with only consumables need no Restore Purchases button; the board lists Restore Purchases, so DECIDE: keep a Restore button anyway (harmless) or drop the item.
- DECIDE: the Starter Bundle is meant to be bought once. As a consumable the game must enforce "once" itself (it already remembers the offer in the save); a restore would not bring it back.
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

## Age rating questionnaire (DECIDE before answering)
No violence, horror, mature, medical, alcohol, drug, contest or user-to-user content; no unrestricted web access; no user-generated content shared with others. In-app purchases: yes.
The one to think about: a prize wheel and scratch cards give free rewards earned by playing, and cannot be bought with money. If the questionnaire's "simulated gambling" question is read as casino-style play, the answer could be "infrequent". Kelly/Alfred to decide; Claude is not sure how Apple will read it.

## Review notes (paste into App Review Information)
"Toy Workshop is a sliding-block puzzle game for one player. No account or sign-in is needed and it works offline. In-app purchases are optional coin and bundle packs (no ads, no subscriptions). Game Center is used for achievements and two leaderboards; iCloud keeps the player's progress across her devices; local reminders are opt-in and asked for only after the first win. The camera/photo access is only for a private photo the player keeps in the game; it never leaves the device. To see the store, tap the shop button on the map."

## Still open on the code side (not App Store Connect)
StoreKit 2 purchase code, Game Center/iCloud/notification code in `ios/`, launch image (`source/docs/launch-image/`), privacy manifest (`source/docs/PrivacyInfo.xcprivacy`), landscape in Info.plist, copying the current game files into `ios/`.
