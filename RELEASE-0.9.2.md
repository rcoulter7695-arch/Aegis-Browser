# Aegis 0.9.2 alpha

Standalone Aegis for Linux and Windows uses Qt WebEngine. The Android app uses Android System WebView. No separate Chromium installation or launcher is required.

## Desktop

* Ctrl+F opens Find on Page. Use Match case, Enter or F3, Shift+F3, and Escape. Search text is cleared when switching tabs or navigating.
* Click Tabs or press Ctrl+Shift+A. Search your open tabs by title or domain, then press Enter or double-click.
* Settings → Privacy → Manage saved Shield rules lists local per-site exceptions and blocking overrides. Remove a selected site or confirm Reset all. Reload the page afterwards. This panel does not clear existing cookies or change separate custom privacy settings.
* Ctrl+J now includes torrent time estimates while downloading and an optional Remember partial torrent folders checkbox. Off by default. When enabled, Aegis saves local folder paths under identifiers derived from the torrent hash. These can reveal the location of your downloads. Clear the checkbox to remove saved paths. No magnet URL or tracker details are added to those settings. A successful download or cancellation removes its matching remembered path.
* To resume after exiting, choose Resume from folder, provide the original .torrent or magnet and confirm the proposed directory. If you saved multiple copies of the same torrent, the last remembered folder is offered. Pick a different one if needed. Transfers started in 0.9.1 can still be resumed manually. Nothing reconnects at launch. Peers may see your network address and receive uploaded pieces.

## Android

Use the menu for Find on page and Saved Shield rules. Tap a host in the rules list to restore filtering. This APK uses version code 22 and keeps the existing package identity. Desktop-only features such as torrents and multi-tab search do not apply to Android.

## Build and limitations

Build output folder ../v092. The desktop staging folders now also include navigation.py. Run navigation_test.py and recall_test.py alongside the 0.9.1 tests. The source archive omits private signing material, desktop runtime binaries and build toolchains. Use your own signing key for independent Android builds.

No claim of production readiness. Windows setup is unsigned. Native Windows and Android UI checks are pending. Google sign-in to Claude remains unresolved. Continue with email is the known workaround. No new DNS or automatic application updater support in this release.

## Earlier release notes
