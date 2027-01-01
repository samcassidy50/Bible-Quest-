# Sending test builds (Firebase App Distribution)

Testers get an email with a download link for each new Android build. Currently: myunwantedmail11@gmail.com
(change the `-Testers` default in `scripts/distribute-android.ps1`, or pass `-Testers "a@x.com,b@y.com"`).

Test builds include the Gospel of John, a hidden book that ordinary builds leave out. Both scripts
(`scripts/distribute-android.ps1`, and `npm run distribute:android` on any system) ask for it with
`npm run cap:sync:john`. John is built in, so it works offline and opens after Joseph. The book download
can't be tested this way: it comes from Google Play.

## One-time setup

1. https://console.firebase.google.com → Add project → Add app → Android, package `com.biblequest.app`
   (skip the google-services.json step; App Distribution doesn't need it).
2. Release & Monitor → App Distribution → Get started.
3. Copy the App ID (Project settings → Your apps) and set it: `setx FIREBASE_APP_ID "1:123...:android:abc..."`
4. `npx firebase-tools login`, sign in with the same Google account.
5. The tester opens the invite email on their Android phone and installs the App Tester prompt.

## Each update

```powershell
powershell -File scripts/distribute-android.ps1 -Notes "Added background music"
```

iOS is not covered: ad-hoc iOS builds need a paid Apple Developer account (use TestFlight).
