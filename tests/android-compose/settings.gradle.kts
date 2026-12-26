// Android check app for the Jetpack Compose themes that scripts/export_tokens.py writes.
// Fill it first: python3 scripts/compose_check.py   Build: gradle -p tests/android-compose assembleDebug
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
        google()
        mavenCentral()
    }
}

rootProject.name = "design-craft-compose-check"
include(":app")
