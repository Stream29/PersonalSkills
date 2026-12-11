---
name: gradle
description: "Use when working with Gradle projects."
---

# Gradle

```kotlin
fun RunGradle(vararg args: String): BuildResult {
    // Never disable configuration cache or incremental compilation by default;
    // habitual bypasses degrade normal builds and tests severalfold.
    require(args.none { it == "--no-configuration-cache" || it == "-Pkotlin.incremental=false" }) {
        "Cache-disabling flags are forbidden in normal Gradle commands"
    }

    // Concurrent heavy Gradle runs can exhaust host memory and trigger daemon eviction.
    `Serialize heavy Gradle verification or consolidate it in the warm primary workspace`()

    // Pass the same explicit JDK path in both JAVA_HOME and -Dorg.gradle.java.home;
    // unset or drifting JDK paths (e.g. mixing dynamic probes and absolute paths) spawn cold daemons and break reuse.
    val daemonJvm = `Detect running Gradle Daemon explicit JDK path`()
        ?: throw BuildFailed("No running Gradle Daemon JVM detected")

    // Treat Gradle commands as long-running processes and wait patiently.
    val result = try {
        `Execute long-running command patiently`(
            env = mapOf("JAVA_HOME" to daemonJvm),
            "./gradlew",
            "-Dorg.gradle.java.home=$daemonJvm",
            *args,
        )
    } catch (e: ReproducibleConfigurationCacheError) {
        // Temporary single-task workaround only; never propagate `--no-configuration-cache` to other commands.
        `Diagnose and report configuration cache root cause`(e)
        `Retry only the affected task with --no-configuration-cache`(daemonJvm, e.task)
    }
    if (!result.reusedDaemon) {
        throw BuildFailed("Inability to reuse available Gradle Daemon")
    }
    return result
}
```

