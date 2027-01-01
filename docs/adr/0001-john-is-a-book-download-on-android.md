# John is a book download on Android and built into the iPhone app

The first store release holds Genesis only. `john` merges into `main` now, hidden from players, and store
builds leave its files out until it is finished and reviewed. On Android, John (about 75 MB at first, about 105 MB once its cards move and its monsters are in) is then fetched
from Google Play when the player reaches it: over Wi-Fi only, as a whole book, with John's map locked until it
is complete and the rest of the app usable meanwhile. On iPhone it is built into the app (about 230 MB in all).

This gives up "works fully offline" on Android: each later book needs Wi-Fi once. We accept that to keep the
first download small.

## Considered options

- **Everything inside the app on both:** simplest and fully offline, but about 230 MB before the first battle.
- **Our own file storage:** one system for both phones, but an account, a cost and a host to run.
- **Apple's own delivery:** the old system is deprecated from iOS 27 and the new one is meant for iOS 26 or
  newer, while the app supports iOS 14. Look again once several more books are added.

## Consequences

- This replaces the rule in `docs/john-plan.md` (on `john`) that John waits for its backgrounds before merging.
- Test builds sent through Firebase don't come from Google Play, so they need John built in. The download
  itself has to be tested through Google Play.
