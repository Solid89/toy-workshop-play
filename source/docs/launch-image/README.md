# Launch screen for Alfred (ready to drop in, ios/ untouched)

The game opens on Kelly's wooden-block splash, so the launch screen should be the same picture. Today `ios/App/Info.plist` has a flat colour (`UILaunchScreen` with `Ground`, #06262B), which flashes dark before the splash.

1. Copy `LaunchSplash.imageset` into `ios/App/Assets.xcassets/`. `splash.png` is Kelly's `wooden_block_splash.png` unchanged (941x1671, the bottom plaque is empty on purpose: the page draws the progress bar on it).
2. In `Info.plist` change `UILaunchScreen` to:
   `<key>UILaunchScreen</key><dict><key>UIColorName</key><string>Ground</string><key>UIImageName</key><string>LaunchSplash</string><key>UIImageRespectsSafeAreaInsets</key><false/></dict>`
   The colour stays as the background around the picture.
3. Check on an iPhone and an iPad that the picture is not stretched. If it sits at its own size with bars, a launch storyboard with the image set to Aspect Fit over the `Ground` colour does the same as the page (the page also fills the sides with a blurred copy; a storyboard cannot blur, use `Ground`).
4. The app icon in `ios/` is already the final `app-icon-1024.jpg` (same pixels, 1024x1024, no alpha): nothing to do.

Not checked in Xcode or on a device.
