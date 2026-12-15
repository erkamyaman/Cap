# Cap Recent Captures icon verification

Measurements against [Cap 6dda0f6](https://github.com/CapSoftware/Cap/tree/6dda0f6e37ef664094d0d79c7ed156a3d9dabd85) on Apple M4, macOS 27.3, rustc stable 1.100.0. [Patch](tray.patch) · [Timings](measured/timings.csv) · [Summary](measured/summary.csv) · [Tests](tests.log)

The tray [refreshes after a screenshot](https://github.com/CapSoftware/Cap/blob/6dda0f6e37ef664094d0d79c7ed156a3d9dabd85/apps/desktop-gpui/src/app_windows.rs#L11502). [Recent Captures](https://github.com/CapSoftware/Cap/blob/6dda0f6e37ef664094d0d79c7ed156a3d9dabd85/apps/desktop-gpui/src/tray/screenshots.rs#L126-L138) loads each icon again, even when a single row changed. [Earlier work](https://github.com/CapSoftware/Cap/pull/2754) sends opaque images through the JPEG cache. [Window screenshots with alpha](https://github.com/CapSoftware/Cap/blob/6dda0f6e37ef664094d0d79c7ed156a3d9dabd85/apps/desktop-gpui/src/tray.rs#L439-L488) still have to be read, decoded and resized.

The previous menu contributes only the four small icons with their source digests. The current history selection controls inclusion, paths, names, order and deletion. SHA-256 covers the same buffer the decoder uses, so same-size edits with restored modification times still invalidate the icon. Empty, corrupt or missing sources cannot fall back to an old row. No new persistent cache or dependency. The first macOS scan now uses the same generation check as subsequent refreshes. Windows and Linux call sites pass the prior list too.

## What changed in the benchmark

I tested an initial SHA-256 implementation without a size limit. Four noisy 23.76 MB PNGs with one new entry regressed from 55.64 ms to 186.76 ms on median. [First run](first-attempt/summary.csv). The final patch skips the hash for sources over 1 MiB. This is a conservative cutoff for a small icon cache, with no claim that 1 MiB is universally optimal.

| Synthetic input | Changes | Before | After |
|---|---|---:|---:|
| RGBA window, 296 KB | One new | 46.28 ms | 13.76 ms |
| RGBA window | Same four | 46.89 ms | 2.21 ms |
| RGBA window | First fill | 46.51 ms | 48.71 ms |
| Noisy RGBA, 23.76 MB | One new | 55.15 ms | 55.02 ms |
| Opaque RGB, warm JPEG hit | One new | 2.16 ms | 2.14 ms |

Four 3024 × 1964 images per scenario. Eight pairs after a warmup with the first build alternating. The table uses the median of each implementation. The second and third rows show both the benefit and the extra hash cost on a cold icon list. The noisy one-new set includes a 38.8 ms slower outlier. The full CSV retains it. The file system is warm throughout.

The release harness extracts the original and candidate functions for alpha detection, resizing, PNG encoding, and icon selection. For the baseline it replaces the already-completed history query with its four input rows. It includes the candidate's clone of the previous rows. The synthetic opaque control uses the real JPEG cache lookup with a preseeded JPEG at the expected path in a temporary cache. A cache miss there aborts. No GPUI window, native menu, file enumeration, or history sorting is timed. The combined build passed the macOS desktop type check and [all 13 screenshot tray tests](desktop-tests.txt). I did not open the system tray or test Windows and Linux. The extracted tests and helper code compiled on macOS with the desktop lockfile's image 0.25.10 and sha2 0.10.9. The benchmark excludes live menu interactions.

Each measured pair compared the complete row and encoded icon bytes directly (72 pairs, 288 icons). Each warmup stored the four PNGs on both sides. Rust Anything 6.1.0 independently replayed the ordered SHA-256 lists for those nine sets, [all matching](measured/replay.md). A separate [negative control](measured/negative.md) flipped the last byte in the second candidate icon for window_one_new. The replay failed on that case. The script checks PNG output only, with no claim of application-wide coverage.

## Reproduce

Unpack the bundle to a fresh directory. Use Python 3, Git, stable Rust with rustfmt and Clippy, and a Cap checkout containing the pinned commit. The script copies just the relevant source, checks the patch, builds the isolated harness, runs the three tests and the benchmark, and optionally replays the results.

```sh
RA_BIN=/absolute/path/to/rust-anything bash reproduce.sh /path/to/Cap
```

The script leaves the checkout untouched. It writes the new results under `rerun/`. For the desktop-level follow-up, run `cargo test --bin cap-gpui tray::` from a configured desktop workspace and exercise startup, quick captures, edits, clear history and deletion in each supported tray.


Run from a fresh copy of this directory, outside any checkout. The script checks the SHA-256 of every patched Rust file before and after applying the diff. The [candidate commit](https://github.com/erkamyaman/Cap/commit/2e3739ab4811e8cca3c55d5ed817c88df4cf034f) is based on [6dda0f6](https://github.com/CapSoftware/Cap/commit/6dda0f6e37ef664094d0d79c7ed156a3d9dabd85).
