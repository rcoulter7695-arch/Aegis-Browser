# Aegis 0.7.1 alpha
Linux, Windows and Android now share the YouTube ad fallback. Detected ads are muted and hidden while the player waits for a skip button. Separate short clips may be sped up. A pause is possible. This does not guarantee ad-free playback. Keep both ad filtering settings enabled and reload the page. Cookie settings are unchanged.
The installer for Windows is unsigned. The APK uses the existing signing certificate. Device testing and live YouTube verification remain outstanding.
Build output goes into ../v071. Run node video-test.cjs for metadata tests. mobile_filter_test.py runs a synthetic mobile page in Qt, not on Android hardware.
