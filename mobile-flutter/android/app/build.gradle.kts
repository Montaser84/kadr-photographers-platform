import java.io.File
import java.util.Base64
import java.util.Properties

plugins {
    id("com.android.application")
    // The Flutter Gradle Plugin must be applied after the Android and Kotlin Gradle plugins.
    id("dev.flutter.flutter-gradle-plugin")
}

// Release (upload) signing for Google Play.
//
// The keystore and its passwords are NEVER committed to the repository.
// They are read, in order of precedence, from:
//   1. Environment variables (used by CI / GitHub Actions secrets):
//        ANDROID_KEYSTORE_PATH      path to the .jks/.keystore file
//        ANDROID_KEYSTORE_PASSWORD  keystore password
//        ANDROID_KEY_ALIAS          key alias inside the keystore
//        ANDROID_KEY_PASSWORD       key password
//   2. android/key.properties (local only, listed in .gitignore):
//        storeFile=...  storePassword=...  keyAlias=...  keyPassword=...
//
// When neither is configured the release build falls back to the debug
// signing keys, so local builds and the existing APK CI keep working.
// A debug-signed build must NOT be uploaded to Google Play.
val keystoreProperties = Properties().apply {
    val propsFile = rootProject.file("key.properties")
    if (propsFile.exists()) {
        propsFile.inputStream().use { load(it) }
    }
}

fun signingValue(envName: String, propertyName: String): String? =
    System.getenv(envName)?.takeIf { it.isNotBlank() }
        ?: keystoreProperties.getProperty(propertyName)?.takeIf { it.isNotBlank() }

val releaseStorePath = signingValue("ANDROID_KEYSTORE_PATH", "storeFile")
val releaseStorePassword = signingValue("ANDROID_KEYSTORE_PASSWORD", "storePassword")
val releaseKeyAlias = signingValue("ANDROID_KEY_ALIAS", "keyAlias")
val releaseKeyPassword = signingValue("ANDROID_KEY_PASSWORD", "keyPassword")

val releaseStoreFile: File? = releaseStorePath?.let { path ->
    val asGiven = File(path)
    when {
        asGiven.isAbsolute -> asGiven
        rootProject.file(path).exists() -> rootProject.file(path)
        else -> file(path)
    }
}

val hasReleaseSigning = releaseStoreFile != null &&
    releaseStoreFile.exists() &&
    releaseStorePassword != null &&
    releaseKeyAlias != null &&
    releaseKeyPassword != null

// Fixed release signing key (base64 PKCS12 in android/kadr-release.p12.b64).
// CI runners used to fall back to a fresh debug key on every build, so each
// APK had a different signature and Android refused to update in place
// ("package conflicts with an existing package"). This fixed key makes every
// build share one signature, so updates install over the old version.
// NOTE: this key lives in the public repo, so it only proves continuity,
// not identity. A real Play upload key must still come from CI secrets
// (ANDROID_KEYSTORE_* above), which take precedence when configured.
val fixedStoreFile = File(rootProject.projectDir, "kadr-release.p12")
if (!hasReleaseSigning && !fixedStoreFile.exists()) {
    val encoded = File(rootProject.projectDir, "kadr-release.p12.b64")
    if (encoded.exists()) {
        fixedStoreFile.writeBytes(
            Base64.getMimeDecoder().decode(encoded.readText())
        )
    }
}
val fixedStorePassword = "tvUpkVveONsy4ILz9gmnPyliOAYG8HeH"
val useFixedSigning = !hasReleaseSigning && fixedStoreFile.exists()

android {
    namespace = "com.kadr.kadr_app"
    compileSdk = flutter.compileSdkVersion
    ndkVersion = flutter.ndkVersion

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    defaultConfig {
        // TODO: Specify your own unique Application ID (https://developer.android.com/studio/build/application-id.html).
        applicationId = "com.kadr.kadr_app"
        // You can update the following values to match your application needs.
        // For more information, see: https://flutter.dev/to/review-gradle-config.
        minSdk = flutter.minSdkVersion
        targetSdk = flutter.targetSdkVersion
        // Uses the version code from pubspec.yaml. When using split APKs, 1000 * ABI_VERSION
        // is added automatically by Flutter. (https://developer.android.com/studio/build/configure-apk-splits#configure-APK-versions)
        // You can force using the value of versionCode by specifying the `-P force-version-code-ignoring-abi=true`
        // flag during build.
        versionCode = flutter.versionCode
        versionName = flutter.versionName
    }

    signingConfigs {
        create("release") {
            // Sign with every scheme Android supports for this minSdk.
            // 1.0.47 shipped v2-only and some installers rejected it as
            // "package appears to be invalid"; v1+v2+v3 is the compatible set.
            enableV1Signing = true
            enableV2Signing = true
            enableV3Signing = true
            if (hasReleaseSigning) {
                storeFile = releaseStoreFile
                storePassword = releaseStorePassword
                keyAlias = releaseKeyAlias
                keyPassword = releaseKeyPassword
            } else {
                storeFile = fixedStoreFile
                storePassword = fixedStorePassword
                keyAlias = "kadr"
                keyPassword = fixedStorePassword
                storeType = "PKCS12"
            }
        }
    }

    buildTypes {
        release {
            // Real upload key when configured (see top of file); debug keys
            // otherwise so `flutter run --release` and APK CI keep working.
            signingConfig = signingConfigs.getByName("release")
        }
    }
}

kotlin {
    compilerOptions {
        jvmTarget = org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17
    }
}

flutter {
    source = "../.."
}

dependencies {
    // LibreCuts video editor library (vendored by tools/vendor-librecuts.py).
    implementation(project(":librecuts-editor"))
}
