# Aegis Browser 0.9.1 alpha

Created by Randall Coulter. Standalone desktop builds use Qt WebEngine. Android uses Android System WebView. The separate Chromium launcher is not required. No signed automatic browser updater is enabled.

## Desktop

- Shield beside the address bar or Ctrl+Shift+S shows session totals and blocked domains. Exceptions apply to the exact HTTPS host on the standard port and persist locally. Video filtering remains separate. Block-all cookies takes precedence. Declaring a site allowed does not guarantee a working sign-in.
- General, Sync, Tabs & toolbar, Privacy and Browser settings. Dark, light and system colors cover the main interface. Some dialogs retain dark styles. WebGL can be disabled and WebRTC public-interface restriction is on by default.
- Address suggestions use local bookmarks. Tracking parameters are removed from addresses entered in the address bar, with exclusions for common signed and authorization parameters. Right-click a tab for copy clean link, duplicate, mute and reopen. Ctrl+Shift+T reopens eligible URLs retained in memory during the session. Form data and full page state are not restored. Eligible inactive tabs can freeze after 15 minutes.
- Move bookmarks to local folders. Drag to change order in the unfiltered All bookmarks list. Bookmark contents can sync, folder organization stays local. Improved matching for username fields. The vault retains existing import and unlock options.
- Built-in PDF viewer and video fullscreen support enabled. Site and codec compatibility varies. Use Esc to exit.
- Ctrl+J shows session downloads. Select Resume from folder and provide the same .torrent or magnet and the matching Aegis subfolder made by this build. Rechecking existing pieces takes time. Only use a trusted directory containing your own partial files. Peers can see your IP and receive pieces. Restart recovery is manual, only for torrents. Web file downloads can pause and resume during a session when supported. No permanent download history is enabled.
- Privacy settings offer manual or opt-in weekly EasyList/EasyPrivacy refresh via curl. Filter updates require network access. Application updates remain manual. DNS-over-HTTPS and a per-site persistent cookie store are not included. Standard Private remains the default for a new desktop profile. Use Continue with email for Claude. Google popup completion is still unresolved.

## Android

The signed APK adds a Shield dialog on the blocked count, per-host filter pausing, tracking parameter cleanup for addresses, video fullscreen handling, browser role selection and incoming HTTP/HTTPS links upgraded to HTTPS. Android does not have the full desktop feature set, including torrents, desktop tab controls and RAM-only profiles. Install over a compatible earlier package without uninstalling first. Keep the existing data if Android reports a signing mismatch.

## Install and verify

On Linux fully close Aegis first. Keep the original AppImage as a backup. Use a stable location such as ~/Applications/Aegis.AppImage and make it executable. Under Settings → Browser set the default browser for HTTP and HTTPS. Windows setup is unsigned and opens Windows Default Apps for browser choice. Verify About shows 0.9.1.

Linux automated tests passed for the packaged browser, private cookie restart, settings scrolling and saves, site exception isolation and block-all priority, address interaction, tracking cleanup, tabs, popup simulation, vault and CSV handling, simulated keyring, XDG registration with an isolated home, and loopback torrent transfers including recovery from partial files. Native Windows and Android interface testing, live Google authentication, external filter downloads and an independent security review remain outstanding. This is an alpha build.

## Source and packaging

See the earlier build guides for dependency staging. Install requirements-linux.txt under Python 3.12. The Windows runtime also needs the win_amd64 libtorrent 2.1.3 wheel. The source archive excludes the signing key and desktop runtime binaries. For packaging, stage desktop assets and dependencies under AppDir/usr/app and win. Regenerate files.nsh with pack.py. Use image.sh with the staged AppImage runtime and squashfs tools. Use makensis setup.nsi for Windows. With Android platform 35 and build tools staged, make.sh requires your own signing keystore preview.jks and PASS environment variable. Create ../v091 before packaging. Updated tests include features_test.py, default_test.py (Linux), resume_test.py and the desktop self-test. Run tests as a normal user with an isolated test home and the desktop directory on PYTHONPATH.

## Previous release notes
