# App replay

Build: `python3 probe.py overlay`

Passed: 0/1

Selected 1 of 48 cases (--case).

Fallback rate: not reported by this build

## Distinct differences

| Cases | Id | Where | Kind |
| ---: | --- | --- | --- |
| 1 | `6f195489` | `stdout $.video_payload_sha256` | value |

## Failing cases

### dense-c2-1

Arguments: `dense-c2-1`

at stdout $.video_payload_sha256, char 0: expected "⟨0⟩b9b902a2ddf9e488…", got "⟨1⟩257ab01486a1f02d…"

stdout:

```diff
  ⋮
        "time_base": "1/48000"
      }
    ],
-   "video_payload_sha256": "0b9b902a2ddf9e4889515eb26017a85acc9be69a28ca5dc0074372c37710e994"
+   "video_payload_sha256": "1257ab01486a1f02d45e9ec6197e73a8e345970dd9fe18adadaac2f6c7610b1c"
  }
```
