# Candle Premium Gating Analysis and Patch

Reverse-engineering analysis and a corrected client-side patch for Candle Android (`com.encore.candleapp`, v2.0.4).

## Contents

- [`premium-gating-analysis.md`](premium-gating-analysis.md) — feature-by-feature analysis of which premium limits are server-authoritative, mixed, or client/UI-only, plus the corrected patch implementation notes.
- [`patched/README.md`](patched/README.md) — patch contents, hashes, and installation instructions.
- [`patched/SHA256SUMS.txt`](patched/SHA256SUMS.txt) — hashes of the patched APK set and embedded binaries.
- [`patched/candle-patched.keystore`](patched/candle-patched.keystore) — test signing key (alias `candle`, password `android`) used for the patched APKs.
- `work/` — patching/repacking/inspection scripts and derived analysis tables.

## Release artifacts

The patched split APK set is attached to the GitHub Release rather than committed to git. Install all four files with the same signature:

```sh
adb uninstall com.encore.candleapp   # required: signing certificate differs from Play
adb install-multiple base.apk split_config.arm64_v8a.apk split_config.xxhdpi.apk split_config.nl.apk
```

The patches force the client-side premium license state (`useUser` → `userProfile.licenseInfo.isActive`), force distance entitlement true, set the daily question limit to the premium value of 3, and neutralize the PairIP startup check in `classes2.dex`.

Server-authoritative Convex mutations remain unchanged, so Spark balances, daily/refresh caps, deck unlocks, and game-session payments can still be enforced by the backend. See the analysis report for details.
