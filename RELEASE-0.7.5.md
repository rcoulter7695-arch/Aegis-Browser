# Aegis 0.7.5 alpha • Login prompts
On supported HTTPS pages, Aegis offers login actions in a bar below the page. Disable Show autofill and save prompts in Settings or dismiss the bar on the current page.

For a new login, enter both fields on the website, choose Save login before submitting, unlock or create your local vault and confirm. Aegis reads the entered values for this action only. It cannot verify that the password works. Existing login replacements require confirmation. For a saved login, choose Unlock & autofill (Autofill on Android) and unlock. A single exact-site match fills automatically. If multiple entries match, choose one and use Fill. Submit the form yourself. Sites can read fields once filled. Verify the domain before unlocking.

This release supports one visible password field on the main page. Embedded forms, multi-step flows, passkeys and custom controls may require manual entry. No background password capture, automatic submission or password sync. Vault recovery is unavailable. This experimental feature has not had an independent security review. Use test credentials first.
Linux Qt tests covered local simulated forms and secret storage. Windows installer integrity and Android signing were checked. Native Windows and Android testing remains outstanding. Windows setup is unsigned. Build output goes into ../v075.
