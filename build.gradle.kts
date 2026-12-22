import org.jetbrains.intellij.platform.gradle.extensions.intellijPlatform

plugins {
    id("java")
    id("org.jetbrains.intellij.platform")
}

group = "com.github.vvjfan"
version = "2.10.0"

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

intellijPlatform {
    pluginConfiguration {
        id = "com.github.vvjfan.foxberry.jetbrains"
        name = "Foxberry"
        version = project.version.toString()
        ideaVersion {
            sinceBuild = "263"
        }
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
