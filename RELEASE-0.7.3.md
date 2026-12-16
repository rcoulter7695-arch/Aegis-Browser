# Aegis 0.7.3 alpha • Local password manager

Windows and Linux users can open Settings → Passwords or press Ctrl+Shift+L. Android users can select ☰ → Passwords. Choose a unique master passphrase of at least 14 characters. No reset, recovery or password sync is available. The local vault remains after closing even in Strict mode. Clearing cookies does not clear passwords. Uninstalling or erasing app data can lose the vault.

## Import
Export an unencrypted UTF-8 CSV from your browser's password manager. Keep the file on a trusted device. Do not upload it to chat, GitHub, cloud storage or a conversion website. Select Import in the unlocked vault and choose that file. Android requires another unlock after file selection. Review the count and confirm. Search and check your imported logins before removing the plaintext export and any copies from Trash. Keep your original manager as a backup during testing.

Use comma-delimited files up to 8 MB with url, username and password columns, ignoring case. Only HTTPS entries with a username and password are accepted. The combination of origin and username identifies a login. URL paths are discarded, so the first entry wins for duplicates across paths. Extra fields such as notes are ignored. Passkeys, one-time codes and payment details are not imported.

## Use
Open the exact HTTPS site, select the entry and choose Fill. Only a visible, single password field in the top document is supported. No automatic capture or submission. Use New for another login. Generate creates a 24-character password. Save it before using it. The vault locks after two minutes or when the app is backgrounded. Passwords are stored separately from sync using PBKDF2-HMAC-SHA256 with 600000 iterations, a random salt and AES-256-GCM. Platform vault formats differ. This experimental feature has not had an independent security review. Test with dummy credentials before relying on it.

Windows setup is unsigned. Linux and Java tests used synthetic credentials. Android and Windows native testing remains outstanding. Build scripts target ../v073. Use a temporary user profile when running password_test.py. Never put personal exports in this repository.
