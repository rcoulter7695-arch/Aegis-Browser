# Building Aevora

Use a clean checkout. The source archive omits interpreters, Qt binaries, platform SDKs, signing credentials and generated release packages. Use separate build directories. Never commit a populated runtime. Check SHA256SUMS from the extracted source root with sha256sum -c SHA256SUMS before edits.

## Desktop development

Use CPython 3.12 x64. On Linux run

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-linux.txt
cd desktop
python aegis.py
~~~

Use a regular user with sandboxing enabled. Keep the packaged filters.txt file. If missing, run python update.py with curl installed. Check availability of the pinned platform wheels. System Qt dependencies and graphics drivers must be supplied by the OS.

## Package staging

Desktop copies are staged separately. Port common edits to desktop, win and AppDir/usr/app. Keep platform-specific launch files. Configure the release channel before packaging if applicable. Create ../v110 for desktop RC11 and ../v110 for Android RC11.

* Linux requires AppDir/usr/bin/python3.12 and its standard library, dependencies installed into AppDir/usr/app, executable AppDir/AppRun, x86-64 AppImage type 2 runtime named runtime and squashfs-tools with zstd. Set image.sh to use your mksquashfs path in place of the local sq staging path. Run bash image.sh. It runs the packaged self-test with a temporary HOME. Test again with a real display.
* Windows requires the embeddable x64 Python 3.12 distribution unpacked in win, keeping python312._pth and start.py. Install matching Windows wheels into win with Python 3.12 pip --target win using the requirements versions. Preserve the bundled Qt DLL layout. Run python pack.py to generate files.nsh from this clean staging tree, then makensis setup.nsi with NSIS 3. Inspect the file list before distribution. Use a fresh VM to test upgrades and removal.
* Android uses a JDK with javac, Android API 35 android.jar under android-35, build tools under android-15 (local folder name), and zxing.jar in the project root. Run bash make.sh from a clean staging directory on Linux with the existing preview.jks and PASS injected privately. The script targets API 35 and minimum 28. Delete stale classes110 and dex110 staging between builds. Check the package certificate against the previous version with apksigner verify --print-certs. Release-feed signing does not replace Android package signing.

These are staging recipes. Reproducing byte-identical binaries from a fresh checkout has not been demonstrated. Before a stable tag, pin runtime downloads by digest and verify builds on clean systems.
