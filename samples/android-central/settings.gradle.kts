pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        // Local snapshot artifact: dev.emuble:emuble-runtime:0.1.0-SNAPSHOT
        mavenLocal()
        google()
        mavenCentral()
    }
}

rootProject.name = "EmuBLEAndroidCentralSample"
include(":app")

// Substitute the mavenLocal snapshot with the in-repo library source so the
// sample builds out of the box. Comment out this line to consume mavenLocal AAR.
includeBuild("../../sdk/android/emuble-runtime")
