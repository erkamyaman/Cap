# Selected audio tracks

Measurements on Cap [6dda0f6](https://github.com/CapSoftware/Cap/tree/6dda0f6e37ef664094d0d79c7ed156a3d9dabd85). [Patch](selection.patch) · [Results](summary.csv) · [Raw runs](raw.csv) · [Rust Anything replay](replay.json) · [Controls](controls.json).

In the Tracks export panel, selecting one audio output launched both progressive decoders. The patch passes each selection to the loader before it spawns a decoder. It leaves recording metadata, timeline alignment, and the behavior of other callers intact. The file metadata probe still runs. The optimization targets decoding and retention of unused samples.

The five-minute fixture is a synthetic screen recording with 48 kHz mono and stereo AAC. A second edit keeps 15 seconds across two cuts. A 12-second fixture exercises 44.1 kHz on both tracks. Each project exports mic, system and both. The two binaries run separately in alternating order for each case. Each of the nine combinations has one warmup and six measured pairs. Wall time includes preparation through publication by the Cap API. Peak RSS covers the process. CPU excludes runtime initialization. Timings exclude generating and hashing test files. Results cover Apple M4, macOS 27.3, warm filesystem, release profile with debug information disabled.

The 54 measured pairs produced 72 WAV comparisons. Every complete file matched byte for byte. Rust Anything 6.1.0 independently replayed 72 PCM and format checks with zero skips and detected one changed PCM sample. The probe reads 24-bit stereo output at 48 kHz. Four more pairs include the screen, with matching decoded video frames and any selected WAVs. All eight cancellation cases kept prior outputs and left no staged files. The editor and export library suites passed 436 tests, with 10 ignored. Screens and cancellations are correctness checks only.

To repeat on Apple Silicon with stable Rust, Python 3.11+, FFmpeg, Rust Anything 6.1.0 and Cap's native dependencies, run the enclosed script in a fresh copy of this folder and pass a Cap checkout. Set RA_BIN to the executable if needed. Allow about 10 GB for build and test data. No GPUI window or personal media is involved.


## Which jobs actually started?

For a separate diagnostic I logged the label at the start of each blocking job, immediately before the call to ProgressiveAudio::decode. With both tracks enabled, each build reported both jobs. With only one output enabled the original reported both jobs and the patch reported exactly one, in both directions. The 12-second 44.1 kHz fixture produced identical WAVs throughout. The timed builds contained no logging. [Observed job starts](observed.json) · [Instrumentation](trace-instrument.py).

Run `bash observe-loaders.sh` after completing the reproduction script. The diagnostic copies the patched source into a fresh directory and builds both instrumented variants there. The in-tree regression test gives the segment two missing audio files, exercises all four selections and verifies that the later start still sets clip timing. Every selected file fails to open, while a skipped one returns no audio.


Run from a fresh copy of this directory, outside any checkout. The script checks the SHA-256 of every patched Rust file before and after applying the diff. The [candidate commit](https://github.com/erkamyaman/Cap/commit/2d5d61106b84a8835ec4f586fd78620ae9c37326) is based on [6dda0f6](https://github.com/CapSoftware/Cap/commit/6dda0f6e37ef664094d0d79c7ed156a3d9dabd85).

~~~sh
RA_BIN=/absolute/path/to/rust-anything bash reproduce.sh /absolute/path/to/Cap
~~~
