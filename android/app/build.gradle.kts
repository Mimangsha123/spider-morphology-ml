plugins {
    id("com.android.application")
}

android {
    namespace = "io.github.mimangsha123.spiderkey"
    compileSdk = 36

    defaultConfig {
        applicationId = "io.github.mimangsha123.spiderkey"
        minSdk = 26          // Android 8.0: adaptive launcher icons, no bitmap icons needed
        targetSdk = 36
        versionCode = 1
        versionName = "1.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro",
            )
            // Unsigned by default; see android/README.md for signing a release APK.
        }
        debug {
            applicationIdSuffix = ".debug"
        }
    }

    // The key's data files are already minified JSON; compressing them again in the APK only
    // costs decompression time at startup.
    androidResources {
        noCompress += listOf("json")
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

dependencies {
    // WebViewAssetLoader: serves app/src/main/assets over https://appassets.androidplatform.net/,
    // so the page's fetch() of key-data.json works. It does not under file:// URLs.
    implementation("androidx.webkit:webkit:1.12.1")
}
