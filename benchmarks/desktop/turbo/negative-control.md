# App replay

Build: `python3 probe.py negative`

Passed: 0/1

Selected 1 of 48 cases (--case).

Fallback rate: not reported by this build

## Distinct differences

| Cases | Id | Where | Kind |
| ---: | --- | --- | --- |
| 1 | `81cf8c1d` | `stdout $.pcm_sha256` | value |

## Failing cases

### dense-c1-1

Arguments: `dense-c1-1`

at stdout $.pcm_sha256, char 0: expected "⟨9⟩5394927c32cb9e86…", got "⟨c⟩fd216fa2ff53f939…"

stdout:

```diff
  ⋮
      "start_time": "0.000000"
    },
    "pcm_frames": 480000,
-   "pcm_sha256": "95394927c32cb9e86a0f7ac5f5bf15b55743ebcadce8330c7ac38ceedab3acc7",
+   "pcm_sha256": "cfd216fa2ff53f93925aba41c65c8c65318aab46269efb81d9b6a8941096ac68",
    "streams": [
      {
        "avg_frame_rate": "30/1",
  ⋮
```
