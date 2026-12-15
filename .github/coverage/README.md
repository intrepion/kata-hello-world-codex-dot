# Hello World verification

The existing HTTP smoke test checks the generated static Astro page and the
terminal smoke test exercises the built CLI over a pseudo-terminal. The
terminal test includes resize redraw, unrelated input and q release/repeat,
both quit keys, and terminal restoration.

For an opt-in CLI source report, build with a Rust nightly and its matching
LLVM tools. Use a separate output directory for the instrumented binary:

```sh
RUSTFLAGS='-C instrument-coverage -Z coverage-options=branch' \
  CARGO_TARGET_DIR=/path/to/isolated-target \
  cargo +nightly build --locked --manifest-path cli/Cargo.toml
python3 .github/coverage/cli_source_coverage.py \
  /path/to/isolated-target/debug/kata-hello-world-cli \
  /path/to/matching/llvm/bin
```

This report measures only authored CLI runtime source, not dependencies, test
code, or the desktop, iOS, Android, and web targets. Static web verification
does not imply a runtime branch percentage. No coverage threshold is enforced.

The report-only pull request workflows run the HTTP smoke and CLI terminal
smoke. The CLI workflow also reports authored-source coverage without changing
the regular checks.

## Desktop GPUI view test

Run `cargo test --locked --manifest-path desktop/Cargo.toml`. The test uses
GPUI's test window to exercise rendering, resizing, and closing the real view
without opening a native window. It does not verify OS window creation, GPU
presentation, or visible text pixels. The test dependency is enabled only for
testing. The macOS PR build also runs this test as a report-only step.

## Opt-in Android unit coverage

From the repository root using a compatible installed Android SDK:

```sh
(cd android && ./gradlew -PkataAndroidCoverage=true :app:reportHelloWorldUnitCoverage --no-daemon)
```

Pass the resulting `android/app/build/reports/hello-world-coverage/android.xml` file to
`python3 .github/coverage/summarize-android-jacoco.py PATH_TO_XML`.
Check the task succeeded and used the intended commit before relying on the
summary. The launcher test is Robolectric, not an emulator or device test.
A zero branch denominator is reported as unavailable. No gate is changed.
