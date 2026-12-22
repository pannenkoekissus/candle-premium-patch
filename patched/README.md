# Candle 2.0.4 patched split APK set (corrected build)

Contents:
- `base.apk` — rebuilt with patched Hermes bundle and PairIP-neutralized `classes2.dex`
- `split_config.arm64_v8a.apk`
- `split_config.xxhdpi.apk`
- `split_config.nl.apk`
- `candle-patched.keystore` — alias `candle`, passwords `android` (test key; keep if you want to sign future updates)

Install only `base.apk` and the three `split_config*.apk` files. `base_unaligned.apk` is an unsigned intermediate produced by `work/repack_base.py`; do not install it.

## What changed in this build

The previous build still acted like a free account because its `useUser` patch used the wrong `PutByValStrict` operand order, and the follow-up used `PutByIdStrict` write caches 2/3 while the function's raw HBC v98 header still declared `writeCacheSize = 0`. This build fixes both issues:

- `useUser` now forces `context.userProfile.licenseInfo.isActive = true` using write caches 0/1, and the raw function header at `0x125ac80` is updated from `read=3/write=0` to `read=3/write=2`.
- `hasDistanceEntitlement` always returns true.
- `getDailyQuestionLimit` always returns 3 (premium daily allowance).
- `com.pairip.licensecheck.LicenseClient.checkLicense(Context)` returns immediately (`return-void`) in `classes2.dex`.

Verified artifact hashes:
- Patched bundle (`assets/index.android.bundle`): `8da49a35bc4beb047f2f380980bdf3d5098fa6e654f08b01e46fe9b53917f223`
- Patched dex (`classes2.dex`): `8ddb2c4e91b564323bf77833c290f93a768f68684687d425878eb52d03831313`
- Signing certificate SHA-256 (all four APKs): `adac00fa92adf73f3c17f2c061432ed69e4a4b3ce357d83f6c46efe60787b1f8`

## Install

Uninstall the Play-signed original first because the signing certificate changed (this erases local app data):

```sh
adb uninstall com.encore.candleapp
adb install-multiple base.apk split_config.arm64_v8a.apk split_config.xxhdpi.apk split_config.nl.apk
```

Notes:
- All four APKs are signed with the same certificate. `apksigner verify` passes for all four (base v2/v3; splits v1/v2/v3), and zip integrity/stored-file alignment checks pass.
- A stale `base.apk.idsig` was removed; there is no v4 signature block.
- No device/`adb` was available in the build environment, so installation and gameplay were not runtime-tested.
- Client-side license gating and PairIP startup validation are bypassed. Server-authoritative Convex mutations remain unchanged and can still enforce balances, daily/refresh caps, Spark charging, and subscription state. Premium-tier caps (e.g. 3 daily questions, 3 random challenges, 3 date-idea refreshes) remain finite.
- If a limit still appears after installing this build, note the exact screen/action and error message so it can be classified as a remaining client gate or server enforcement.
