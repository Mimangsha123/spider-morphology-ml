import java.util.Properties

plugins {
    id("com.android.application")
}

// Release signing reads android/keystore.properties (never committed):
// storeFile, storePassword, keyAlias, keyPassword. Without it the release build is unsigned.
val signing = Properties().apply {
    val f = rootProject.file("keystore.properties")
    if (f.exists()) f.inputStream().use { load(it) }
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

    signingConfigs {
        if (signing.isNotEmpty()) create("release") {
            storeFile = rootProject.file(signing.getProperty("storeFile"))
            storePassword = signing.getProperty("storePassword")
            keyAlias = signing.getProperty("keyAlias")
            keyPassword = signing.getProperty("keyPassword")
        }
    }

    buildTypes {
        release {
            if (signing.isNotEmpty()) signingConfig = signingConfigs.getByName("release")
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro",
            )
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
