See [0.9.3 release notes](RELEASE-0.9.3.md) for revised privacy settings and testing limitations.

# Aegis 0.9.3 developer files
Created by Randall Coulter

The editable desktop project starts in desktop/aegis.py. Android starts in Main.java. The packaged desktop source copies under win and AppDir/usr/app include platform-specific launchers and filter paths. Changes in desktop do not automatically update those copies.

## Linux development
Use Python 3.12 on x86-64 with system libraries for Qt WebEngine. The requirements file records the versions found in the released Linux package. Availability from your package index can vary.

    python3.12 -m venv .venv
    .venv/bin/python -m pip install -r requirements-linux.txt
    .venv/bin/python desktop/update.py
    .venv/bin/python desktop/aegis.py

Run as a regular user. update.py fetches current filter lists. The packaged lists are also included under AppDir/usr/app and win. For the exact packaged environment, run the 0.7.3 AppImage with --appimage-extract from a separate empty directory. Its squashfs-root contains the bundled interpreter and modules. Merge your Linux app changes there. image.sh expects the staged AppDir including Python under usr/bin and usr/lib, a matching AppImage runtime named runtime, and squashfs-tools under sq as shown in the script. Create ../v073 first.

## Windows
Use win/start.py and the embedded Python 3.12 x64 runtime with matching Windows dependencies in win. The installed 0.7.3 program folder can supply those binaries. Run python pack.py to regenerate files.nsh after staging, create ../v073 and run makensis setup.nsi using NSIS. The installer is unsigned.

## Android
See ANDROID.md for the SDK layout and make.sh for build commands. The 0.6.1 notes cover earlier bookmark changes. The actual manifest is 0.7.3. Use your own keystore and keep it private. A differently signed APK cannot update the original app in place. Test on a separate device or emulator to preserve current data.

## Project scope
SDKs, desktop runtime binaries, private keys and personal profiles are excluded. The optional server is in server. Local pairing is documented in LOCAL-SYNC.md. NewPipe is a separate app. See COPYRIGHT.txt and platform notices for licensing.
