# Aegis 0.7.6 alpha • Remember this device

Select Autofill on a supported HTTPS login page or open Passwords. Check Remember this device for Autofill before entering the master passphrase. On future visits select Autofill. Choose an account if several match. No automatic submission. The full manager and saving or editing logins still require a passphrase. Choose Forget this device from the Passwords unlock screen to disable this shortcut.

Enable only on a personal device. Anyone with access to the unlocked OS account may fill credentials, and local programs with access to your account's key storage could access your vault. Keep the master passphrase. Device unlock cannot recover a lost vault. The feature is local to each device and not included in sync.

Windows uses current-user DPAPI. Android wraps the vault key with a dedicated Android Keystore key. Linux uses /usr/bin/secret-tool with the desktop Secret Service and a separate random share. The keyring may prompt separately. If system storage fails, desktop Aegis reports session-only access. The next launch after a session-only unlock requires your passphrase. Android falls back to manual unlock. Closing the password dialog doesn't turn off a remembered device.

The Linux flow was tested with simulated keyring storage, synthetic credentials and forms. Windows and Android require native testing. The Windows installer is unsigned. Independent security review is outstanding. Use test accounts first. Package scripts target ../v076.
