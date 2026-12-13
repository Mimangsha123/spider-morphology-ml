# Spider Key — Android app

The identification key as an offline Android app: one Activity, one WebView, and the same
`docs/index.html` that GitHub Pages serves. The key data and the trained models are bundled in
the APK, so the app works with no network and asks for **no permissions at all**.

```
android/
  settings.gradle.kts  build.gradle.kts  gradle.properties
  app/build.gradle.kts
  app/src/main/AndroidManifest.xml
  app/src/main/java/io/github/mimangsha123/spiderkey/MainActivity.java
  app/src/main/res/                       layout, theme, strings, adaptive icon
  app/src/main/assets/                    copied from docs/ (git-ignored)
```

Everything else about the app — the questions, the ranking, the models — lives in `docs/` and is
documented in the main [README](../README.md). This directory is only the shell around it.

## Build

```bash
# from the repository root
export JAVA_HOME=/path/to/jdk17   # a JDK 17+, not a JRE
make apk
```

That syncs `docs/` into the app's assets and assembles
`android/app/build/outputs/apk/debug/app-debug.apk` — **1.8 MB**, debug-signed, installable as is.

| | |
|---|---|
| Android Gradle Plugin | 9.5.3 |
| Gradle | 9.9.3 (wrapper committed, so `./gradlew` works out of the box) |
| JDK | 17 (the system `java` here is a 25 JRE with no compiler, hence `JAVA_HOME`) |
| SDK | `android/local.properties` → `sdk.dir`, uncommitted; built against platform 36, build-tools 36.0.0 |

To avoid exporting `JAVA_HOME` every time, put `org.gradle.java.home=<jdk path>` in
`~/.gradle/gradle.properties` — a per-machine file, not this repository.

Install it with `adb install -r android/app/build/outputs/apk/debug/app-debug.apk`, or copy the
APK to a phone and open it (the phone will ask to allow installing from this source).

### On another machine

Android Studio: open the `android/` directory and accept the SDK download it offers; it writes
`local.properties` itself. Command line, without Android Studio:

```bash
micromamba create -n android-build -c conda-forge openjdk=21     # or openjdk-21-jdk from apt
# commandline-tools from https://developer.android.com/studio#command-line-tools-only
export ANDROID_HOME="$HOME/Android/Sdk"
sdkmanager "platform-tools" "platforms;android-36" "build-tools;36.0.0"
echo "sdk.dir=$ANDROID_HOME" > android/local.properties
```

Budget about 3 GB for the SDK and a gigabyte for Gradle's caches in `~/.gradle`.

### Release build

`./gradlew assembleRelease` shrinks and minifies but produces an **unsigned** APK. To sign it,
create a keystore and point the build at it — keep both out of the repository:

```bash
keytool -genkeypair -v -keystore spider-key.jks -alias spiderkey \
        -keyalg RSA -keysize 2048 -validity 10000
```

Then add a `signingConfigs` block to `app/build.gradle.kts` reading the passwords from
`~/.gradle/gradle.properties` or the environment, never from a committed file. For Google Play,
build `bundleRelease` (an `.aab`) instead; for sideloading or a lab, the APK is right.

## How it loads the page

The page fetches `key-data.json` and `ml-models.json`, and `fetch()` is refused on `file://`
URLs. So the app does not use `file:///android_asset/`. `WebViewAssetLoader` (from
`androidx.webkit`, the one dependency) serves `assets/` over
`https://appassets.androidplatform.net/assets/`, a virtual origin that never touches the
network — the fetches are then same-origin and succeed.

`shouldOverrideUrlLoading` sends every other URL — the repository and licence links in the
footer — to the system browser with an intent. That is why the app needs no INTERNET permission.

## Keeping the app in step with the data

`app/src/main/assets/` is a copy, and git-ignores it, so there is one source of truth:

```bash
make android-assets                          # after rebuilding key-data.json / ml-models.json
python src/sync_android_assets.py --check    # non-zero exit if the copy is stale
```

`make apk` runs the sync first, so a built APK always carries the current data.

## Choices worth knowing

| | |
|---|---|
| Java, not Kotlin | One source file; the Kotlin plugin and stdlib would be the largest thing in the APK |
| No AppCompat | `Activity` plus `Theme.DeviceDefault` is enough and follows the system light/dark setting, which the page also reads via `prefers-color-scheme` |
| `minSdk 26` | Android 8.0, ~97% of devices; lets the launcher icon be a vector adaptive icon with no bitmap variants |
| `noCompress "json"` | `ml-models.json` is already minified; compressing it again only costs startup time |
| `fitsSystemWindows` | Android 15 draws over the status and navigation bars by default |
| Backups excluded | The only stored state is the "expert questions" toggle |
