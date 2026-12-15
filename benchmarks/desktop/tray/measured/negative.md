# App replay

Build: `python3 verify.py negative`

Passed: 0/1

Selected 1 of 9 cases (--case).

Fallback rate: not reported by this build

## Distinct differences

| Cases | Id | Where | Kind |
| ---: | --- | --- | --- |
| 1 | `259678ef` | `stdout $[]` | value |

## Failing cases

### window-one-new

Arguments: `window_one_new`

at stdout $[1], char 0: expected "⟨e⟩ce9130962e8cec39…", got "⟨d⟩f11289c4cbe55b41…"

stdout:

```diff
- ["8b0502b33e84529444c8da2888bc23bacf9fb6ec0a74533de21079b9dcfa2682", "ece9130962e8cec3961bf202612d547bea9aced92e241f571b16592134cc2088", "72256dede89327ea1755222e59743a9c4fd975ef35f7fca81ea179682509b5f7", "be0fca21e4dc68823e1061ba43a949d296c2be9d5cdb4dbef9cd0553bda9b43d"]
+ ["8b0502b33e84529444c8da2888bc23bacf9fb6ec0a74533de21079b9dcfa2682", "df11289c4cbe55b4197860c60b3e66ddab939616258d025fcdb66894b9d2c3bd", "72256dede89327ea1755222e59743a9c4fd975ef35f7fca81ea179682509b5f7", "be0fca21e4dc68823e1061ba43a949d296c2be9d5cdb4dbef9cd0553bda9b43d"]
```
