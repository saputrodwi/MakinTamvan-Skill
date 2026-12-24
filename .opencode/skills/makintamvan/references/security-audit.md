# Security Audit (Android / Compose)

Static review only. Never claim an app is "fully secure" because static analysis found nothing. Run `scripts/security_audit.py` for the greppable checks, then read the code around every hit.

## Reporting categories

Use these four labels in the report, never mix them:

| Category | Meaning |
|---|---|
| **Confirmed vulnerability** | Code unambiguously exposes data or grants unintended access (e.g. `usesCleartextTraffic="true"`, hardcoded private key, `addJavascriptInterface` on untrusted content) |
| **Potential vulnerability** | Pattern that could be dangerous depending on data flow (e.g. `!!` on parsed intent extra, dynamic `loadUrl`) |
| **Security misconfiguration** | Manifest / network / backup settings that weaken defenses (e.g. `exported="true"` without permission, `allowBackup="true"` on sensitive app) |
| **Best-practice recommendation** | Hardening that is not a defect by itself |

Severity: CRITICAL / HIGH / MEDIUM / LOW / INFO (see `SKILL.md`). Every finding: check name, severity, file:line, description, impact, concrete fix, verification status (`confirmed` or `requires verification`).

## Android component security

- **Exported components**: every `exported="true"` activity/service/receiver/provider needs a reason. Prefer `exported="false"`, or protect with a `permission` (`android:permission` / `android:exported` rules differ by `targetSdk`). Note: explicit intents to own components do not need `exported` on Android 12+.
- **Intent validation**: treat `intent.extras`, `intent.data`, and `intent.action` as untrusted. Check null/type before casting; validate values against an allowlist. Never feed raw extras into file paths, SQL, or `Uri.parse` → file operations.
- **Deep links**: validate host, path, and parameters explicitly; reject unexpected schemes; never trust a deep-link extra as an authenticated identity.
- **PendingIntent**: set `FLAG_IMMUTABLE` (or `FLAG_MUTABLE` only when required, with an explicit `ComponentName`). Avoid implicit base intents.
- **Component permissions**: custom permissions should use `signature` protection level, not `normal`, for internal IPC.

## Data and storage security

- **SharedPreferences / files**: `MODE_PRIVATE` only; never store tokens/passwords/PII in plaintext. Use Android Keystore + EncryptedSharedPreferences (if already a dependency) for secrets, or avoid persisting them.
- **Logs**: no `Log.d/i/w/e` with tokens, passwords, emails, personal content, or full request bodies. Check `Log.*`, `println`, `System.out`.
- **File URI handling**: no `file://` URIs passed across apps; use `FileProvider` with grant flags scoped to the target. Validate paths against traversal (`..`, symlinks, absolute paths from user input).
- **Clipboard**: no automatic copy of user data to clipboard; if copy is user-initiated, avoid exposing sensitive values in notifications/previews.
- **Backup**: `android:allowBackup="true"` and `fullBackupContent` — confirm whether sensitive local data is included; exclude secrets or set `allowBackup="false"` when appropriate.
- **Screenshots**: `FLAG_SECURE` on screens with sensitive data; do not remove it.

## Network and WebView security

- **Network Security Config**: check `res/xml/network_security_config.xml` (if present); cleartext should be per-domain dev-only, never global. `usesCleartextTraffic="true"` in manifest = CRITICAL.
- **Certificate validation**: no custom `TrustManager`/`HostnameVerifier` that accepts all certificates; no `SSLSocketFactory` overrides that disable verification.
- **WebView**: `javaScriptEnabled = true` only when needed; never `addJavascriptInterface` for UI work (and never on untrusted URLs); check `allowFileAccess`, `allowContentAccess`, `allowUniversalAccessFromFileURLs`, `mixedContentMode`, `safeBrowsingEnabled`, `domStorageEnabled`. Restrict navigation with `shouldOverrideUrlLoading` allowlist.
- **Unsafe URL handling**: validate externally supplied URLs before loading (`http/https` only, host allowlist where possible); no `file://` or `javascript:` from user input.

## Application implementation security

- **Deserialization**: avoid `ObjectInputStream` / unsafe JSON → object mapping of untrusted input.
- **Auth boundaries**: UI gating is not enforcement; check that auth/authorization happens in the data layer, not only by hiding a composable.
- **Permissions**: flag sensitive permissions (`CAMERA`, `RECORD_AUDIO`, `ACCESS_FINE_LOCATION`, `READ/WRITE_EXTERNAL_STORAGE`, `POST_NOTIFICATIONS`, `QUERY_ALL_PACKAGES`) for runtime-request verification; no new permission added for a UI change.
- **Dependencies**: no new dependency for a UI fix; check for `debugImplementation` leaking into release, or unknown/unsigned repos.

## Run

```
python3 scripts/security_audit.py          # changed files, or --all
python3 scripts/security_audit.py --json
```

Remember: regex checks are a first pass. A clean output means "no greppable pattern found", NOT "secure".
