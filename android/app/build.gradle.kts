import org.gradle.api.tasks.testing.Test
import org.gradle.testing.jacoco.plugins.JacocoPluginExtension
import org.gradle.testing.jacoco.plugins.JacocoTaskExtension
import org.gradle.testing.jacoco.tasks.JacocoReport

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

// Opt in without changing the normal Android build or unit-test task.
if (collectAndroidCoverage) {
    apply(plugin = "jacoco")
    extensions.configure<JacocoPluginExtension> {
        toolVersion = "0.8.14"
    }
    val executionFile = layout.buildDirectory.file("jacoco/hello-world-debug.exec")
    tasks.withType<Test>().configureEach {
        if (name == "testDebugUnitTest") {
            extensions.configure<JacocoTaskExtension> {
                // Robolectric can load app code without a source location.
                isIncludeNoLocationClasses = true
                includes = listOf("com.intrepion.katahelloworld.MainActivity*")
                setDestinationFile(executionFile.get().asFile)
            }
        }
    }
    tasks.register<JacocoReport>("reportHelloWorldUnitCoverage") {
        // AGP registers variant tasks after project evaluation.
        dependsOn("testDebugUnitTest")
        executionData(executionFile.get().asFile)
        sourceDirectories.from("src/main/java")
        classDirectories.from(providers.provider {
            tasks.named("compileDebugKotlin").get().outputs.files.asFileTree.matching {
                include("**/MainActivity*.class")
            }
        })
        reports {
            xml.required.set(true)
            xml.outputLocation.set(layout.buildDirectory.file("reports/hello-world-coverage/android.xml"))
            html.required.set(false)
            csv.required.set(false)
        }
    }
}

dependencies {
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.robolectric:robolectric:4.18")
}
