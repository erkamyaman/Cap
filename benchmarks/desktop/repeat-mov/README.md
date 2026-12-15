# Cap cursor-only MOV export check

Run `RA_BIN=/absolute/path/to/rust-anything bash reproduce.sh /absolute/path/to/Cap` from a freshly unpacked directory on Apple Silicon. Use a checkout with commit `6dda0f6e37ef664094d0d79c7ed156a3d9dabd85`, Xcode command line tools, Rust stable via rustup, Python 3.11+, ffmpeg with libx264, ffprobe and Rust Anything 6.1.0. The script extracts a separate copy of Cap, fetches and verifies Spacedrive v0.25 native libraries, ad hoc signs those local libraries, builds two release binaries and generates synthetic recordings. It leaves the checkout unchanged. Allow several GB for Cargo.

The harness runs Cap's render, ProRes 4444 encode, mux, flush and final output handling using MovExportSettings.export. It bypasses the desktop UI. The export timer starts after building ExporterBase. CPU time includes setup and teardown. Wall time also includes process launch. No timing includes the later ffmpeg checks.

Each generated project is 4 s, 1920 x 1080 at 30 fps, with a synthetic cursor sampled at 60 Hz. The cursor is fixed, moving continuously, or moving with pauses and a hidden interval. Raw positions are enabled and motion blur and rotation are off. Each run starts a new process. Pair zero is a warm-up for each project. Four pairs per project follow, alternating before/after order and rotating the project order. Reductions are one minus the ratio of medians. See results/timings.csv for individual runs, including warm-ups.

compare.py checks progress callbacks and SHA-256 of both MOV files. Rust Anything records and replays a Python media probe for each measured pair. It checks the whole-file hash, stream metadata, packet timing hash and the hash of every decoded 8-bit alpha sample. The probe independently requires 120 packets with each presentation timestamp within 10 microseconds of its expected 30 fps position. A negative control flips the first decoded alpha byte before hashing, without editing the file. Cancellation tests use the same mixed project at 720p and request cancellation at frames 0, 42 and 119 in both builds.

The included results are from an Apple M4, macOS 27.3, Rust 1.100.0. These fixtures measure cursor-only MOV exports. They do not measure MP4, general screen recordings, Windows exports or app startup.

Median export seconds on that machine

| Cursor path | Before | After | Time change |
|---|---:|---:|---:|
| Moving with pauses | 1.91045 | 1.66179 | -13.02% |
| Stationary | 1.87619 | 1.52318 | -18.82% |
| Constant movement | 1.92115 | 1.95518 | +1.77% |

The continuous movement control regressed on each pair. Per-process CPU time for it also rose by 2.70%. Both builds emit the same existing FFmpeg MOV timebase warning. Testing covered four-second clips. Paths in Rust Anything report metadata were made relative before bundling.


## Moving cursor at 4K

One additional moving-cursor export at 3840 × 2160, 30 fps produced byte-identical ProRes files with 120 frames and a decoded pixel format of `yuva444p12le` on both builds. The source is the same synthetic cursor project as above. This is a correctness check. Other builds were running on the same machine, so the run is excluded from timings. Run `bash check-4k.sh` after the main script. [Video layout and hashes](stress-check.log).


Run from a fresh copy of this directory, outside any checkout. The script checks the SHA-256 of every patched Rust file before and after applying the diff. The [candidate commit](https://github.com/erkamyaman/Cap/commit/3833a7229e5aacce1bda2a26a53def13bd0013b9) is based on [6dda0f6](https://github.com/CapSoftware/Cap/commit/6dda0f6e37ef664094d0d79c7ed156a3d9dabd85).
