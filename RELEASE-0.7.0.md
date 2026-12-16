# Aegis 0.7.0 alpha
Choose Settings → Privacy & cookies on desktop or Settings → Privacy & cookies on Android. Strict is the default. Standard enables persistent site data including cookies and local storage and blocks third-party cookies by default. Desktop may store history and cache on disk. Close and reopen the app before signing in. Sites control expiry. Use the normal YouTube tab for account features. External players do not receive account cookies.

Desktop users can enable YouTube sign-in compatibility in Settings to allow cookie access between selected YouTube and Google Accounts origins. This exception also works during a temporary session. Block all overrides exceptions. Custom allows exact site exceptions on desktop. The cookie list shows observed cookies and can miss previously saved ones. Delete all cookies acts on the active profile. It does not remove all other site data. Switching to Strict leaves previous saved profile data on disk.

Android uses WebView. Standard allows site storage. Strict disables DOM storage and clears cookies at launch and on normal finish. Custom allows changing the global cookie rule and retention. No per-site exceptions or cookie viewer on Android. Use Privacy and site data to clear data.

The YouTube filter removes recognized ad entries, hides selected promotions and uses available skip buttons. Automatic list updates and guaranteed ad-free playback are not included. Live authenticated playback and account retention are unverified. Windows and Android require device testing. Windows installer is unsigned.

Linux fixtures tested cookie persistence, navigation and policy selection with synthetic data. Run persist070.sh from the staged Linux build directory in an isolated test environment. It requires the staged AppDir runtime. The fixture uses a synthetic HTML page with a test-only origin mapping.
