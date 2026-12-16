# Aegis 0.8.0 desktop alpha

Windows x64 and Linux x86_64. Android source is unchanged from 0.7.10.

Standard Private starts with one shared off-the-record Qt profile. Cookies and site storage work across tabs for that session. The browser uses an in-memory HTTP cache. On first launch of this version the browser switches existing profiles to temporary storage. Previous site data remains on disk. To opt into persistent storage select Settings → Privacy & cookies → Remember logins, save, and restart. Custom cookie rules remain available. Downloaded files, settings, password vault contents, and bookmarks persist. This is not a guarantee against traces in swap, OS logs, temp files or crash dumps.

Use Downloads (Ctrl+J) to open a .torrent or paste a magnet link. The address bar also accepts magnet links. When saving a torrent from a site the metadata file remains where you save it. Confirm before contacting peers and choose a parent directory. Aegis creates a separate Aegis- folder per transfer. Peers can see your network address and receive pieces while downloading. BitTorrent uses its own network connections and does not inherit browser proxy settings. No bundled VPN. Only download files you have permission to share. Aegis removes completed transfers from the torrent session on the next status check. Cancel and quit leave partial torrent data. There is no automatic resume after exit. No OS magnet handler is registered.

## Build and verification notes

Use Python 3.12 x64. Install the matching libtorrent 2.1.3 wheel with pip --target AppDir/usr/app on Linux or --target win on Windows in addition to the previous dependencies. Retain LIBTORRENT-LICENSE.txt. Stage the original runtime dependencies and filter lists before packaging. The source archive excludes binary dependencies. Regenerate files.nsh with python pack.py after staging Windows files. Create ../v080 before running bash image.sh and makensis setup.nsi. The Windows installer is unsigned.

Run torrent_test.py with desktop modules on PYTHONPATH and Qt installed. It transfers synthetic data from a loopback-only seed. For private_test.py use an isolated disposable home and XDG directories. Run once with SET_TEST_COOKIE=1 and again without that variable using the same test directories. Run desktop/test.py with the staged browser environment. Use a regular user with the Chromium sandbox enabled.

## Previous releases
