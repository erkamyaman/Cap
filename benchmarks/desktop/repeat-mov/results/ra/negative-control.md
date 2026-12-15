# App replay

Build: `python3 probe.py negative`

Passed: 0/1

Selected 1 of 12 cases (--case).

Fallback rate: not reported by this build

## Distinct differences

| Cases | Id | Where | Kind |
| ---: | --- | --- | --- |
| 1 | `9d1684cf` | `stdout $.alpha_sha256` | value |

## Failing cases

### idle-1

Arguments: `idle-1`

at stdout $.alpha_sha256, char 0: expected "⟨4⟩6c64bd849fa61683…", got "⟨8⟩5281c1a80dafbdef…"

stdout:

```diff
- {"alpha_sha256": "46c64bd849fa61683f1c6fec10f95519803da44391d24e0024e4e4019871d81f", "file_sha256": "5c8354fc9077bedfc0ec85860a9f3d14a7ea4e611cb85aa13d9afdc99e5651d6", "stream": {"codec_name": "prores", "disposition": {"attached_pic": 0, "captions": 0, "clean_effects": 0, "comment": 0, "default": 1, "dependent": 0, "descriptions": 0, "dub": 0, "forced": 0, "hearing_impaired": 0, "karaoke": 0, "lyrics": 0, "metadata": 0, "multilayer": 0, "non_diegetic": 0, "original": 0, "still_image": 0, "timed_thumbnails": 0, "visual_impaired": 0}, "duration": "4.000000", "height": 1080, "nb_frames": "120", "pix_fmt": "yuva444p12le", "tags": {"handler_name": "VideoHandler", "vendor_id": "FFMP"}, "time_base": "1/1000000", "width": 1920}, "timing_sha256": "ca0c3df9563fc97c7f76b8c131dbb1335c71ce31a6e957628c0bd2c400557303"}
+ {"alpha_sha256": "85281c1a80dafbdeff2ffe9a500cb9bc45296270dd5164c3946229f95feab4a5", "file_sha256": "5c8354fc9077bedfc0ec85860a9f3d14a7ea4e611cb85aa13d9afdc99e5651d6", "stream": {"codec_name": "prores", "disposition": {"attached_pic": 0, "captions": 0, "clean_effects": 0, "comment": 0, "default": 1, "dependent": 0, "descriptions": 0, "dub": 0, "forced": 0, "hearing_impaired": 0, "karaoke": 0, "lyrics": 0, "metadata": 0, "multilayer": 0, "non_diegetic": 0, "original": 0, "still_image": 0, "timed_thumbnails": 0, "visual_impaired": 0}, "duration": "4.000000", "height": 1080, "nb_frames": "120", "pix_fmt": "yuva444p12le", "tags": {"handler_name": "VideoHandler", "vendor_id": "FFMP"}, "time_base": "1/1000000", "width": 1920}, "timing_sha256": "ca0c3df9563fc97c7f76b8c131dbb1335c71ce31a6e957628c0bd2c400557303"}
```
