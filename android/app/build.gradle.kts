plugins { id("com.android.application") }

android {
    namespace = "com.intrepion.katahelloworld"
    compileSdk = 37
    defaultConfig {
        applicationId = "com.intrepion.katahelloworld"
        minSdk = 24
        targetSdk = 37
        versionCode = 1
        versionName = "1.0"
    }
    // Opt in only for a local report; ordinary builds and CI retain existing settings.
    buildTypes.named("debug") {
        enableUnitTestCoverage = providers.gradleProperty("kataAndroidCoverage").orNull == "true"
    }

    testOptions.unitTests {
        isIncludeAndroidResources = true
        all {
            it.jvmArgs(
                "--add-opens=java.base/java.lang=ALL-UNNAMED",
                "--add-opens=java.base/java.io=ALL-UNNAMED",
                "--add-opens=java.base/java.util=ALL-UNNAMED",
                "--add-opens=java.base/jdk.internal.access=ALL-UNNAMED",
            )
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

dependencies {
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.robolectric:robolectric:4.18")
}
