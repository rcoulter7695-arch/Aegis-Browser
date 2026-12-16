# Aegis 0.7.9 alpha • Desktop uninstall
Windows setup registers Aegis Browser under Installed apps for the installing user. Close Aegis before uninstalling. The earlier installer already placed Uninstall.exe under %LOCALAPPDATA%\Programs\AegisPreview. Running it removes the program without needing this update. Windows builds are unsigned and require testing on Windows.

On Linux open Settings → Uninstall Aegis in the running AppImage. Check the list before confirming. Aegis moves its current AppImage and the matching ~/.local/share/applications/aegis.desktop launcher to Trash. Renamed packages other than Aegis*.AppImage and custom launchers may need manual removal.

Both desktop methods retain the local profile including bookmarks, cookies, saved logins, device unlock data and settings. This is not a wipe of personal data. Choose another default browser before removal. Android remains on 0.7.6.
