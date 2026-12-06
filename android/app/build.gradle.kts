import org.gradle.api.tasks.testing.Test
import org.gradle.testing.jacoco.plugins.JacocoTaskExtension

plugins { id("com.android.application") }

val collectAndroidCoverage = providers.gradleProperty("kataAndroidCoverage").orNull == "true"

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
        enableUnitTestCoverage = collectAndroidCoverage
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

if (collectAndroidCoverage) {
    tasks.withType<Test>().matching { it.name == "testDebugUnitTest" }.configureEach {
        val reportAgent = extensions.getByType<JacocoTaskExtension>()
        // Robolectric may load app code without a source location.
        reportAgent.isIncludeNoLocationClasses = true
        reportAgent.includes = listOf("com.intrepion.katahelloworld.MainActivity*")
    }
}

dependencies {
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.robolectric:robolectric:4.18")
}
