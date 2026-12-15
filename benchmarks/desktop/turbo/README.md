# Turbo exports with one snapshot of input events

[Independent patch](turbo.patch) · [Raw process results](timings.csv) · [Medians and paired wins](summary.csv) · [Whole-file and decoded frame hashes](video.csv)

The [current implementation](https://github.com/CapSoftware/Cap/blob/6dda0f6e37ef664094d0d79c7ed156a3d9dabd85/crates/export/src/mp4/turbo.rs#L832-L846) calls the [segment loader](https://github.com/CapSoftware/Cap/blob/6dda0f6e37ef664094d0d79c7ed156a3d9dabd85/crates/editor/src/editor_instance.rs#L2303-L2448) again for each additional Turbo worker. That includes loading the recording log, cursor and keyboard events and hover cache. The patch reuses the input events already in the base exporter and opens independent screen and camera decoders for each new chunk. Cursor smoothing and rendering are still computed separately, and the change adds no global cache or runtime dependency.

## Evidence

Apple M4 with macOS 27.3, Apple Silicon release binaries, Rust 1.100.0, pinned Cap version 6dda0f6, debug symbols disabled. The baseline hash matches the clean baseline used for the earlier Cap experiment. The candidate is independent of the WAV work. The benchmark binary was built before moving a documentation comment and correcting the test-only fixture include path. No runtime logic changed. Only macOS was tested.

Each row is a complete ten-second 720p30 MP4 export in strict Turbo mode at Maximum quality. One warmup pair per case preceded six measured pairs. We randomized case order with a fixed seed and alternated which build ran first. Wall time includes project preparation and finalization in Cap's benchmark. The raw CSV also includes total process time. Warmups are pair 0. These are medians, with a negative time change denoting less elapsed time.

| Cursor data and edit | Chunks | Before → after | Time change | Peak MiB before → after | Faster pairs |
|---|---:|---|---:|---:|---:|
| 30 min at 60 moves/s | 1 | 528.2 → 525.6 ms | -0.49% | 213.4 → 212.9 | 3/6 |
| 30 min at 60 moves/s | 2 | 593.7 → 527.8 ms | -11.11% | 295.7 → 286.5 | 6/6 |
| 30 min at 60 moves/s | 4 | 724.8 → 557.8 ms | -23.04% | 442.3 → 414.9 | 6/6 |
| Same dense input, hidden cursor | 2 | 590.5 → 543.4 ms | -7.97% | 296.0 → 286.6 | 4/6 |
| 30 min at 15 moves/s | 2 | 463.6 → 464.3 ms | +0.16% | 274.4 → 272.1 | 3/6 |
| Two sources, camera on second | 2 | 446.8 → 457.3 ms | +2.35% | 278.2 → 279.1 | 2/6 |
| 10 s without cursor data | 2 | 416.2 → 426.2 ms | +2.40% | 259.5 → 259.2 | 1/6 |
| 10 s at 60 moves/s | 2 | 425.3 → 426.1 ms | +0.20% | 261.1 → 258.9 | 2/6 |

The dense fixture has 108,000 moves and 1,800 click events. The cursor JSON is 10,227,439 bytes, over Cap's 8 MiB threshold for switching to a streaming parser. The 27,000-move case stays below that threshold. The time saving is specific to dense, long captures with short edits. Four workers were forced to expose the extra work. Two completed sooner than four. Rust Anything and FFmpeg verification ran after the timed exports.

[The generator](fixture/generate.py) repeats ten seconds of synthetic motion 180 times to make a 54,000-frame H.264 input. The output joins source seconds 0–5 and 1795–1800. Short recordings and a two-source edit with a camera on only the second source serve as controls. A continuous stereo 440 Hz tone runs through the cut. Cursor positions, presses and a small keyboard track are synthetic. The visible cursor uses the built-in circle.

[Rust Anything 6.1.0 replay](replay.json) matched all 48 pairs. One [mutated audio sample](negative-control.md) failed the PCM hash. Substituting [the hidden-cursor export](hidden-control.md) failed the compressed video hash. Every before/after pair matched byte for byte. We also hashed all 300 decoded frames for each distinct MP4, reusing results for identical SHA-256 files. [Before](visibility-before.json) and [after](visibility-after.json), hiding the cursor changed 300/300 frame hashes, including frames 149 and 150 either side of the edit. The verification reports have local directory prefixes removed.

The [six Turbo tests](turbo-tests.txt) and the [cap-export library suite](library-tests.txt) passed. I ran the compiled test executable from a local bin directory beside the FFmpeg framework after Cargo's default test path could not resolve its dylibs. Formatting passed with `cargo +stable fmt --all --check`.

## Reproduce

Use a fresh extraction on Apple Silicon with Xcode command line tools, Rust stable, Python 3.11+, FFmpeg with libx264, ffprobe and Rust Anything 6.1.0. The script uses an existing Cap clone with the pinned commit, downloads the pinned native FFmpeg framework after checking the local archive cache, verifies its hash and signs the local libraries. It builds two isolated release snapshots and leaves the clone intact. Run outside your working tree.

```sh
RA_BIN=/path/to/rust-anything bash reproduce.sh /path/to/Cap
```

The script writes fresh measurements under `measured/` and summaries under `evidence/`. The original summaries remain at the root of this package.


Run from a fresh copy of this directory, outside any checkout. The script checks the SHA-256 of every patched Rust file before and after applying the diff. The [candidate commit](https://github.com/erkamyaman/Cap/commit/46907d5443e8dc8ec33199f0abbcc7852a759ae5) is based on [6dda0f6](https://github.com/CapSoftware/Cap/commit/6dda0f6e37ef664094d0d79c7ed156a3d9dabd85).
