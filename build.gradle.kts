import org.jetbrains.intellij.platform.gradle.extensions.intellijPlatform

plugins {
    id("java")
    id("org.jetbrains.intellij.platform")
}

group = "com.github.vvjfan"
// Independent plugin version, maintained here — not synced from upstream Foxberry palette releases.
version = "2.9.0"

repositories {
    mavenCentral()
    intellijPlatform {
        defaultRepositories()
    }
}

dependencies {
    intellijPlatform {
        intellijIdea("2026.3.1")
    }
}

// Marketplace-only version override: pass -PmarketplaceVersion=<version> when publishing
// so GitHub releases and upstream palette version keep using project.version.
val marketplaceVersion = providers.gradleProperty("marketplaceVersion").orNull

intellijPlatform {
    pluginConfiguration {
        id = "com.github.vvjfan.foxberry.jetbrains"
        name = "Foxberry"
        version = marketplaceVersion ?: project.version.toString()
        ideaVersion {
            sinceBuild = "263"
        }
    }

    signing {
        certificateChain = providers.environmentVariable("CERTIFICATE_CHAIN")
        privateKey = providers.environmentVariable("PRIVATE_KEY")
        password = providers.environmentVariable("PRIVATE_KEY_PASSWORD")
    }

    publishing {
        token = providers.environmentVariable("PUBLISH_TOKEN")
    }
}

tasks.matching { it.name == "buildSearchableOptions" }.configureEach {
    enabled = false
}

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(21)
    }
}

tasks.withType<JavaCompile>().configureEach {
    options.encoding = "UTF-8"
}
