# BevanTunes Android branding

The Android workflow applies this overlay before building and does not commit its edits to Meld's source files.
Both release and debug builds use `com.bevan.tunes`; the debug fallback keeps the BevanTunes label.

To replace the launcher icon, copy the IconKitchen `mipmap-*` folders into `my-brand/res/`, keeping the Android resource folder names and the `ic_launcher` resource names. The workflow copies those files over `androidApp/src/main/res/` for the build.

Add these four repository Actions secrets to sign release APKs with your permanent keystore:

- `KEYSTORE_BASE64`: base64-encoded `.jks` file
- `KEYSTORE_PASSWORD`: keystore password
- `KEY_ALIAS`: key alias
- `KEY_PASSWORD`: key password

If the secrets are not all configured, the workflow builds and publishes a debug APK instead.
