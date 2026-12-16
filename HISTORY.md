# Aegis 0.9.3 alpha

Linux and Windows now offer Aegis Player (beta) and Open in mpv in the Video menu. The FreeTube launcher, VPN toolbar button, VPN visibility setting and Ctrl+Shift+P shortcut were removed.

Android keeps NewPipe and removes the Proton VPN menu item, package query and network status permission. Passwords, Find on page and Saved Shield rules now follow NewPipe.

Aegis has no built-in VPN. You can still use a system VPN independently. This update does not uninstall external apps.

Linux offscreen checks cover menu contents, local playback, address entry, search, tabs and Shield settings. The Windows installer is unsigned. Native Windows and Android UI testing remains pending.

Standalone Aegis for Linux and Windows uses Qt WebEngine. The Android app uses Android System WebView. No separate Chromium installation or launcher is required.

## Desktop

* Ctrl+F opens Find on Page. Use Match case, Enter or F3, Shift+F3, and Escape. Search text is cleared when switching tabs or navigating.
* Click Tabs or press Ctrl+Shift+A. Search your open tabs by title or domain, then press Enter or double-click.
* Settings → Privacy → Manage saved Shield rules lists local per-site exceptions and blocking overrides. Remove a selected site or confirm Reset all. Reload the page afterwards. This panel does not clear existing cookies or change separate custom privacy settings.
* Ctrl+J now includes torrent time estimates while downloading and an optional Remember partial torrent folders checkbox. Off by default. When enabled, Aegis saves local folder paths under identifiers derived from the torrent hash. These can reveal the location of your downloads. Clear the checkbox to remove saved paths. No magnet URL or tracker details are added to those settings. A successful download or cancellation removes its matching remembered path.
* To resume after exiting, choose Resume from folder, provide the original .torrent or magnet and confirm the proposed directory. If you saved multiple copies of the same torrent, the last remembered folder is offered. Pick a different one if needed. Transfers started in 0.9.1 can still be resumed manually. Nothing reconnects at launch. Peers may see your network address and receive uploaded pieces.

## Android

Use the menu for Find on page and Saved Shield rules. Tap a host in the rules list to restore filtering. This APK uses version code 23 and keeps the existing package identity. Desktop-only features such as torrents and multi-tab search do not apply to Android.

## Build and limitations

Build output folder ../v093. The desktop staging folders now also include navigation.py. Run navigation_test.py and recall_test.py alongside the 0.9.1 tests. The source archive omits private signing material, desktop runtime binaries and build toolchains. Use your own signing key for independent Android builds.

No claim of production readiness. Windows setup is unsigned. Native Windows and Android UI checks are pending. Google sign-in to Claude remains unresolved. Continue with email is the known workaround. No new DNS or automatic application updater support in this release.

## Earlier release notes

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

# Aegis 0.8.6 Linux diagnostic build

Replaces the generic check HTTPS warning with Qt loading status, category and numeric error when available. Includes the last five sign-in popup outcomes and the original tab status. Entries are in memory and omit addresses and credentials. Also handles about:blank fragments in the sign-in popup. No new filter exceptions. Simulated tests include an intentionally blocked POST. This build does not establish whether a real Google login succeeds. Linux package only. Desktop source updated. Android unchanged. Output path ../v086.

# Aegis 0.8.5 desktop diagnostic build

With AI compatibility enabled, opening a Google sign-in popup from Claude or ChatGPT temporarily permits filtered HTTPS requests from Google Accounts pages to accounts.google.com, www.google.com, play.google.com, apis.google.com, accounts.gstatic.com, www.gstatic.com and ssl.gstatic.com. This includes some telemetry. The exception is profile-wide for Google Accounts pages only and ends when the popup is destroyed or after five minutes per popup. Cookie settings and insecure-connection blocking are unchanged. Disable AI compatibility to opt out.

Sign-in check now groups script errors and filter decisions into fixed categories. Counts can include other Google Accounts tabs. Categories are hints, not proof of the root cause. No URLs or raw console messages are included in this report. Tests use local simulated requests and a popup fixture. Live Google sign-in is unverified. Windows setup is unsigned. Android remains at 0.8.2. Output path ../v085.

# Aegis 0.8.4 desktop diagnostic build

With ChatGPT and Claude compatibility enabled, the AI sign-in popup also permits canvas readback on accounts.google.com. Selected Google Identity resources on Google Accounts pages get filter exceptions. The block-all rule continues to take precedence. Sign-in check provides aggregate counts, mode and window connection state. Counts include other Google Accounts tabs during the same time interval. No URLs, cookie values or script messages are included in this dialog. A connected opener does not guarantee authentication.

The simulated popup tests do not establish whether the live Google flow succeeds. Windows setup is unsigned. Android remains at 0.8.2. Build desktop packages into ../v084.

# Aegis 0.8.3 desktop alpha

Windows and Linux preserve the original user-initiated Google sign-in popup from Claude and ChatGPT. Enable ChatGPT and Claude compatibility in Settings to permit Google Identity /gsi/ resources and Google Accounts cookies on those sites. Block all cookies still takes priority. Open a fresh login page after updating. Existing Android code remains at 0.8.2.

popup_test.py uses inline fixtures and locally intercepts the form submission. It tests popup messaging, closing and the HTTP POST method without a Google account. Live login remains unverified. Windows setup is unsigned. Build desktop packages into ../v083.

# Aegis 0.8.2 desktop and Android alpha

Click or tap the address bar once to replace the address. Click or tap again to edit. On Android, the first tap after navigation selects the URL even when focus stayed in the field. Android uses version code 20. Supply your own signing key when building from source. The private key is excluded.

Windows includes the Linux torrent destination picker. The desktop torrent client is not included on Android. Run address_test.py with desktop on PYTHONPATH. Windows setup is unsigned. Output directory for all builds is ../v082.

# Aegis 0.8.1 Linux alpha

Open Downloads → Torrent folder to select a mounted drive, browse for a writable folder or enter an absolute path. Confirm the destination before each transfer. Clear the remember option and confirm to forget a saved folder. Existing transfers remain in their original locations. Run ssd_test.py on Linux with writable /dev/shm and the desktop dependencies. Build the AppImage into ../v081. Windows and Android packaging is unchanged.

# Aegis 0.8.0 desktop alpha

Windows x64 and Linux x86_64. Android source is unchanged from 0.7.10.

Standard Private starts with one shared off-the-record Qt profile. Cookies and site storage work across tabs for that session. The browser uses an in-memory HTTP cache. On first launch of this version the browser switches existing profiles to temporary storage. Previous site data remains on disk. To opt into persistent storage select Settings → Privacy & cookies → Remember logins, save, and restart. Custom cookie rules remain available. Downloaded files, settings, password vault contents, and bookmarks persist. This is not a guarantee against traces in swap, OS logs, temp files or crash dumps.

Use Downloads (Ctrl+J) to open a .torrent or paste a magnet link. The address bar also accepts magnet links. When saving a torrent from a site the metadata file remains where you save it. Confirm before contacting peers and choose a parent directory. Aegis creates a separate Aegis- folder per transfer. Peers can see your network address and receive pieces while downloading. BitTorrent uses its own network connections and does not inherit browser proxy settings. No bundled VPN. Only download files you have permission to share. Aegis removes completed transfers from the torrent session on the next status check. Cancel and quit leave partial torrent data. There is no automatic resume after exit. No OS magnet handler is registered.

## Build and verification notes

Use Python 3.12 x64. Install the matching libtorrent 2.1.3 wheel with pip --target AppDir/usr/app on Linux or --target win on Windows in addition to the previous dependencies. Retain LIBTORRENT-LICENSE.txt. Stage the original runtime dependencies and filter lists before packaging. The source archive excludes binary dependencies. Regenerate files.nsh with python pack.py after staging Windows files. Create ../v080 before running bash image.sh and makensis setup.nsi. The Windows installer is unsigned.

Run torrent_test.py with desktop modules on PYTHONPATH and Qt installed. It transfers synthetic data from a loopback-only seed. For private_test.py use an isolated disposable home and XDG directories. Run once with SET_TEST_COOKIE=1 and again without that variable using the same test directories. Run desktop/test.py with the staged browser environment. Use a regular user with the Chromium sandbox enabled.

## Previous releases

# Aegis 0.7.10 alpha • ChatGPT and Claude compatibility
Enable Settings → ChatGPT and Claude compatibility, leave JavaScript enabled, save, and reload the site. This option defaults to off. The browser continues filtering other sites. The exception can allow some analytics and feature configuration requests. On desktop it also permits canvas readback on these pages and selected authentication and verification cookies. Android allows DOM storage while on the two services, including under Strict. Block all cookies takes precedence over the cookie exception. Android still uses the existing third-party cookie policy.

Automated tests cover filter decisions and domain matching. Live pages could not be verified because the test network returned empty responses and certificate errors. No certificate checks were disabled. Native Windows and Android testing is pending. Windows setup is unsigned. Build scripts target ../v0710.

# Aegis 0.7.9 alpha • Desktop uninstall
Windows setup registers Aegis Browser under Installed apps for the installing user. Close Aegis before uninstalling. The earlier installer already placed Uninstall.exe under %LOCALAPPDATA%\Programs\AegisPreview. Running it removes the program without needing this update. Windows builds are unsigned and require testing on Windows.

On Linux open Settings → Uninstall Aegis in the running AppImage. Check the list before confirming. Aegis moves its current AppImage and the matching ~/.local/share/applications/aegis.desktop launcher to Trash. Renamed packages other than Aegis*.AppImage and custom launchers may need manual removal.

Both desktop methods retain the local profile including bookmarks, cookies, saved logins, device unlock data and settings. This is not a wipe of personal data. Choose another default browser before removal. Android remains on 0.7.6.

# Aegis 0.7.8 alpha • Desktop window controls

Windows and Linux now open maximized with normal window controls. On the first launch, earlier Full screen preferences change to Maximized. A saved Windowed preference is preserved. Choose Settings → Open Aegis in to change future launches.

Use F11 to enter or leave full screen. Esc or the Exit full screen button in the bottom bar returns to the previous desktop window mode.

Android remains at 0.7.6. Desktop packages build in ../v078. Linux offscreen tests exercised startup migration, the exit button, Escape, F11 and saved preferences. The Windows installer is unsigned and native Windows testing is outstanding.


# Aegis 0.7.6 alpha • Remember this device

Select Autofill on a supported HTTPS login page or open Passwords. Check Remember this device for Autofill before entering the master passphrase. On future visits select Autofill. Choose an account if several match. No automatic submission. The full manager and saving or editing logins still require a passphrase. Choose Forget this device from the Passwords unlock screen to disable this shortcut.

Enable only on a personal device. Anyone with access to the unlocked OS account may fill credentials, and local programs with access to your account's key storage could access your vault. Keep the master passphrase. Device unlock cannot recover a lost vault. The feature is local to each device and not included in sync.

Windows uses current-user DPAPI. Android wraps the vault key with a dedicated Android Keystore key. Linux uses /usr/bin/secret-tool with the desktop Secret Service and a separate random share. The keyring may prompt separately. If system storage fails, desktop Aegis reports session-only access. The next launch after a session-only unlock requires your passphrase. Android falls back to manual unlock. Closing the password dialog doesn't turn off a remembered device.

The Linux flow was tested with simulated keyring storage, synthetic credentials and forms. Windows and Android require native testing. The Windows installer is unsigned. Independent security review is outstanding. Use test accounts first. Package scripts target ../v076.

# Aegis 0.7.5 alpha • Login prompts
On supported HTTPS pages, Aegis offers login actions in a bar below the page. Disable Show autofill and save prompts in Settings or dismiss the bar on the current page.

For a new login, enter both fields on the website, choose Save login before submitting, unlock or create your local vault and confirm. Aegis reads the entered values for this action only. It cannot verify that the password works. Existing login replacements require confirmation. For a saved login, choose Unlock & autofill (Autofill on Android) and unlock. A single exact-site match fills automatically. If multiple entries match, choose one and use Fill. Submit the form yourself. Sites can read fields once filled. Verify the domain before unlocking.

This release supports one visible password field on the main page. Embedded forms, multi-step flows, passkeys and custom controls may require manual entry. No background password capture, automatic submission or password sync. Vault recovery is unavailable. This experimental feature has not had an independent security review. Use test credentials first.
Linux Qt tests covered local simulated forms and secret storage. Windows installer integrity and Android signing were checked. Native Windows and Android testing remains outstanding. Windows setup is unsigned. Build output goes into ../v075.

# Aegis 0.7.4 alpha • Desktop Settings

Windows and Linux Settings now use a scrollable form with a fixed Save and Cancel row. The dialog opens within the available desktop area and accounts for display scaling. Scrolling over the page zoom control leaves its value unchanged. Use the spin buttons or enter the desired percentage to adjust zoom.

Android remains at 0.7.3. The desktop builds use ../v074. The Windows installer is unsigned. The Linux Qt tests cover the Windows-only controls through a simulated layout at 100%, 125%, 150% and 200% scaling. Native Windows desktop testing is still outstanding.

# Aegis 0.7.3 alpha • Local password manager

Windows and Linux users can open Settings → Passwords or press Ctrl+Shift+L. Android users can select ☰ → Passwords. Choose a unique master passphrase of at least 14 characters. No reset, recovery or password sync is available. The local vault remains after closing even in Strict mode. Clearing cookies does not clear passwords. Uninstalling or erasing app data can lose the vault.

## Import
Export an unencrypted UTF-8 CSV from your browser's password manager. Keep the file on a trusted device. Do not upload it to chat, GitHub, cloud storage or a conversion website. Select Import in the unlocked vault and choose that file. Android requires another unlock after file selection. Review the count and confirm. Search and check your imported logins before removing the plaintext export and any copies from Trash. Keep your original manager as a backup during testing.

Use comma-delimited files up to 8 MB with url, username and password columns, ignoring case. Only HTTPS entries with a username and password are accepted. The combination of origin and username identifies a login. URL paths are discarded, so the first entry wins for duplicates across paths. Extra fields such as notes are ignored. Passkeys, one-time codes and payment details are not imported.

## Use
Open the exact HTTPS site, select the entry and choose Fill. Only a visible, single password field in the top document is supported. No automatic capture or submission. Use New for another login. Generate creates a 24-character password. Save it before using it. The vault locks after two minutes or when the app is backgrounded. Passwords are stored separately from sync using PBKDF2-HMAC-SHA256 with 600000 iterations, a random salt and AES-256-GCM. Platform vault formats differ. This experimental feature has not had an independent security review. Test with dummy credentials before relying on it.

Windows setup is unsigned. Linux and Java tests used synthetic credentials. Android and Windows native testing remains outstanding. Build scripts target ../v073. Use a temporary user profile when running password_test.py. Never put personal exports in this repository.

# Aegis 0.7.2 alpha
Linux and Windows store cookie names, paths and domains in the viewer instead of retaining temporary WebEngine objects. This fixes a crash reproduced on Linux with a populated cookie list. Android now checks stored privacy choices, uses radio buttons and confirms clearing site data before recreating the activity. Opening settings does not require clearing site data.
Linux testing covered repeated refresh, deletion and reopening with synthetic cookies. The Android opening crash was not independently reproduced. Android and Windows require device testing. Windows setup is unsigned. Build output goes in ../v072.

# Aegis 0.7.1 alpha
Linux, Windows and Android now share the YouTube ad fallback. Detected ads are muted and hidden while the player waits for a skip button. Separate short clips may be sped up. A pause is possible. This does not guarantee ad-free playback. Keep both ad filtering settings enabled and reload the page. Cookie settings are unchanged.
The installer for Windows is unsigned. The APK uses the existing signing certificate. Device testing and live YouTube verification remain outstanding.
Build output goes into ../v071. Run node video-test.cjs for metadata tests. mobile_filter_test.py runs a synthetic mobile page in Qt, not on Android hardware.

See [0.7.1 release notes](RELEASE-0.7.1.md) for revised privacy settings and testing limitations.

# Aegis 0.7.1
See LOCAL-SYNC.md for local network pairing without a server account.
 
Created by Randall Coulter  •  © 2026 Randall Coulter

Open Settings → About Aegis or press F1 on desktop. On Android open ☰ → About Aegis. Choose Copyright and licenses to read the notices offline.

Aegis installs separately from Rill. No history or sign-ins are migrated. Keep existing browsers updated. These previews have not been independently audited. Avoid sensitive accounts. No automatic updates.

## Android 9 or later

Uses Android System WebView. Keep it updated. The single tab blocks third-party cookies, in Strict mode disables DOM storage and clears cookies before enabling input on startup. Use Menu → Privacy and site data → Clear site data to end the session. Closing or swiping away the app does not guarantee complete erasure. WebView can retain site data. Screen capture is restricted. Site permissions are denied. Filters are a fixed domain subset of EasyList and EasyPrivacy. Updating them requires a new build.

## Windows x64

Run setup as your ordinary account. Launch Aegis Preview from the desktop. Use Uninstall Aegis Preview from Start to remove it. To refresh filters, close Aegis and run in PowerShell

    cd "$env:LOCALAPPDATA\Programs\AegisPreview"
    .\python.exe update.py

## EndeavourOS

In the desktop folder on an updated system

    sudo pacman -S --needed python-pyqt6-webengine python-adblock curl
    python update.py
    python test.py
    python aegis.py

Desktop uses a shared off-the-record profile until all windows close. Ctrl+L selects the address, Ctrl+T opens a tab, Ctrl+W closes it. It requests Global Privacy Control on intercepted HTTPS requests. Sites can ignore the signal. Blocking canvas reads and cookies may break some sites. Update filters manually each week. Private browsing does not hide IP addresses. Searches go to DuckDuckGo, filter downloads to easylist.to.

## Source notes

Android build requires API 35 build tools under android-15, platform android-35, JDK 21, empty classes and dex folders, and your own preview.jks and PASS environment variable. Run bash make.sh. The signing key is not distributed.
Windows packaging uses NSIS 3, Python 3.12.10 embedded x64, extracted Windows wheels for PyQt6 6.12.1, Qt6 6.12.1, sip 13.13.1, PyQt6-WebEngine 6.140.1, WebEngine-Qt6 6.140.0 and adblock 0.6.0 in win. Populate win/filters.txt with win/update.py. Run python pack.py then makensis setup.nsi with a sibling v071 directory. Third-party binaries and build tools are omitted.

## Linux AppImage x86-64

    chmod +x Aegis-0.7.1-x86_64.AppImage
    ./Aegis-0.7.1-x86_64.AppImage

If FUSE is unavailable use ./Aegis-0.7.1-x86_64.AppImage --appimage-extract-and-run instead. Use --self-test to check the browser and --update-filters to refresh lists. Restart after updating. The image includes a Python 3.12 runtime, PyQt6, adblock and initial filters. Keep your Linux desktop libraries current. The image needs replacement for bundled engine updates.

## Bookmarks and settings

DuckDuckGo opens at startup and in desktop new tabs. To prevent that connection disable the corresponding options in Settings. Home opens the configured HTTPS URL. Changing the homepage leaves address-bar searches on DuckDuckGo.

On desktop use the star or Ctrl+D to bookmark, Ctrl+Shift+O to browse, Ctrl+, for settings, and Alt+Home for home. On Android tap the star to save and use the three-line menu for bookmarks and settings. Select a bookmark to open, rename or delete. Settings include JavaScript, ad and tracker filters, images and zoom (text size on Android). Reload pages to apply content changes.

Bookmarks and preferences persist locally outside the private browsing session and are not encrypted by Aegis. Avoid bookmarking confidential links with tokens or sensitive search terms. Delete them in Bookmarks. Clearing site data leaves bookmarks intact. The bundled test opens the homepage.

## Import bookmarks

On Windows or Linux open Bookmarks → Import bookmarks. Check a profile, optionally enable importing new bookmarks at startup, then click Import selected. The same dialog is in Settings. Stop automatic imports ends future checks and keeps bookmarks. Startup import is one-way and adds previously unseen URLs only. Manual re-import may restore links you deleted. Renames, folders and deletions do not sync. Selected profile paths and hashes of seen URLs stay locally until you stop automatic imports.

Aegis looks in common profile locations for Brave, Chrome, Chromium, Edge, Vivaldi and Firefox. Close the source browser and retry if a profile is locked. For other locations or browsers use HTML file. On Android use Menu → Bookmarks → Import HTML and select an exported bookmarks HTML file under 8 MB. Import from trusted exports only. Imported links are stored locally without additional encryption. HTTP links upgrade to HTTPS. Some HTTP-only sites may not load.

## Set the default browser on Windows

Close Aegis before running the new installer. It registers HTTP and HTTPS for your Windows account. In Aegis open Settings → Make Aegis my default browser. In Windows Default apps select Aegis and assign HTTP and HTTPS. The installer does not override your existing choice. Links open in a fresh window. Local HTML files and PDFs keep their existing associations. The Windows installer is unsigned. Windows registration and Android imports require native device testing.

## Optional server accounts and sync

See server/README.md for hosting and sign-in. For source installations install pycryptodomex and certifi in the Python environment used to launch Aegis. Packaged desktop builds include both. Use matching packages in win and AppDir/usr/app when rebuilding. Compile the Java interop test with a JVM org.json jar and run sync_test.py from the source root with the desktop dependencies installed. The test expects json.jar, compiled Interop and Vault classes under javacheck, and openssl, java and keytool on PATH.

## Desktop 0.7.1

Click Bookmarks to open quick access. Ctrl+Shift+O opens the searchable manager, Ctrl+Shift+B toggles the optional bookmarks bar and Ctrl+Shift+D saves all open web tabs after confirmation. The menu shows up to seven entries and the bar up to twenty, in reverse storage order. Sync may change this order. Letter icons are created locally. Full links can be copied from the manager. Existing bookmark and sync formats are unchanged. The bar preference stays on this device.


## YouTube video ad filter (beta)

Settings → Block YouTube video ads (beta) is on by default. It works alongside Block ads and trackers. Enable JavaScript for player filtering. Reopen the video after changing either switch. The filter preference stays local to the device.

Aegis targets YouTube ad requests and removes recognized ad lists from initial player metadata and supported player JSON responses. It also clicks enabled, visible skip controls during detected ads. The blocked request count excludes automatic skips and JSON changes. Some ads can remain, including ads already loaded before the Android script starts, server-inserted ads, and creator sponsorships. If playback fails turn off the beta switch and reload. YouTube may also require allowing ads. The feature only runs inside Aegis.

Automated checks use synthetic player pages and fixture responses. Run node video-test.cjs and python desktop/video_test.py with the desktop dependencies installed. Live YouTube playback was not verified.

See LOCAL-SYNC.md for local pairing. Use ANDROID.md for Android build setup. Keep youtube.js in the desktop app directory and assets/youtube.js in Android. Source archives omit bundled dependency binaries, SDKs, private keys and the AppImage runtime.

## Video playback
On Windows and Linux paste a full HTTPS YouTube video link into the address bar and press Ctrl+Shift+Y before navigating, or use Video → Aegis Player (beta) on a video page. The player requests one combined audio/video stream without browser cookies. Availability and quality vary. Login-only, live and separate-track streams may fail. Use the regular browser if needed. Ad removal is not guaranteed.
For desktop builds install yt-dlp==2026.12.12 and yt-dlp-ejs==0.9.0 in the packaged Python path alongside the app. Include QtMultimedia and QtMultimediaWidgets. Some videos may require Deno installed on PATH.
External mpv playback needs mpv and yt-dlp installed. On Android install NewPipe separately and select Open in NewPipe from the menu.

