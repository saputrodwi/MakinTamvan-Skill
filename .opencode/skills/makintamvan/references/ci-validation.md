# CI Validation (mobile-only workflow)

The local environment is **phone-only** (Acode + Alpine + GitHub Actions CI). There is no local Gradle, JDK requirement for scripts, Android SDK, or emulator.

## Hard rules

- **Never run or suggest** `./gradlew`, local builds, local tests, or an emulator.
- GitHub Actions is the primary build and validation environment. **Ask the user to run the workflow** when a build check is needed; do not attempt a local build.
- **Never claim the build succeeded before CI results are available.** Say "statically checked; CI result pending".
- If CI fails, read the job log (user can paste it or provide the run URL), identify the root cause, and fix from the source — never ask the user to build locally.
- Do not assume every project has the same Gradle config, flavor, or workflow. Inspect first.

## What CI validates (check what the project actually has)

| Check | Where to look |
|---|---|
| Kotlin compilation | `build.gradle(.kts)` + CI workflow (`*.yml`) |
| Android resource validation | `res/`, `aapt` step output in CI log |
| Manifest validation | `AndroidManifest.xml`, merge errors in CI log |
| Unit tests | `src/test/`, `test*` task in CI |
| Lint checks | `lint*` task / `lint.xml` |
| Dependency resolution | version catalog (`libs.versions.toml`), repositories, CI log |
| APK generation | `assemble*` task, artifact path in CI |
| Build config compatibility | `compileSdk`, `minSdk`, `targetSdk`, Compose BOM, Kotlin version |

## Reading a CI failure

1. Get the exact failing step and first error line (not the summary).
2. Classify: compile error (symbol/import/API), resource error (missing/duplicate name), manifest merge, dependency resolution, or lint/test failure.
3. Change the fewest lines that fix the root cause; do not refactor unrelated code.
4. Re-check with `audit.py` / `regression-safety.md`, then ask the user to re-run the workflow.
5. Report what is fixed vs what still depends on the next CI run.

## Report language

- `Statically checked: ...` for local source checks.
- `CI pending: ...` until the workflow finishes.
- `CI failed at <step>: <cause> -> fixed <file:line>` when working from a log.
- `CI passed: <run>` only when the user confirmed the result.
