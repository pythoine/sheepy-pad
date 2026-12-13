# Sheepy Pad 0.4.9 — Corrective audit closure register

**Audit date:** 2026-12-05  
**Comparison basis:** exact issued 0.4.8 source archive (SHA-256 `4c9ac2ebb8c52787c6bc35561512bf734a30b452ca93c328eb8a91ed994642d9`), the original 0.4.2 audit, the 0.4.5 comprehensive audit, and the approved 0.4.6–0.4.9 scopes. Rejected theme candidates 0.4.3/0.4.4 are not predecessors.


| Finding | Correction version and source area | Source/automated evidence | Interactive status |
|---|---|---|---|
| H1 — Custom snippet limit / legacy over-limit collections | 0.4.5 and 0.4.7, `app.py`, `script_library.py` | Regression test modules for 0.4.5/0.4.7 plus static release checks; limit and legacy backup logic retained | **Outstanding** GUI Add/Import and legacy recovery |
| H2 — Environment Profile count / legacy excess | 0.4.5 and 0.4.7, `app.py`, `script_runtime.py` | Eight-profile limit and historical-data protections covered by regression tests | **Outstanding** GUI navigation and backup |
| H3 — Preferences write failures | 0.4.5 and 0.4.6, `preferences_store.py`, `app.py` | Failure-injection/transaction regression tests carried forward | **Outstanding** live dialog and filesystem failure workflows |
| M6 — Multi-window conflicts | 0.4.5 and 0.4.6, `preferences_store.py`, `app.py` | Concurrent changed-key merge and conflict tests retained | **Outstanding** real two-window recovery |
| N1 — Conflict close dead-end | 0.4.6, `app.py` | Conflict recovery control paths and source/static tests retained | **Outstanding** live window conflict actions |
| N2 — False normalisation conflicts | 0.4.6, `preferences_store.py` | Normalised-versus-raw snapshot regression tests retained | **Outstanding** older-profile GUI migration |
| N3 — No-change save validation | 0.4.6, `preferences_store.py` | Invalid/missing storage tests retained | **Outstanding** GUI close and recovery |
| N4 — Early process termination on rejected close | 0.4.6, `app.py` | Close sequence contract checks retained | **Outstanding** running-process close/cancel |
| A1 — Malformed Replace import erasing user data | 0.4.6, `script_library.py`, `app.py` | Strict import validation/rollback tests retained | **Outstanding** full GUI import transaction |
| H4 — Stale/hidden Library selection | 0.4.7, `app.py` | Visible filtered-entry source tests retained | **Outstanding** floating and embedded GUI |
| H5 — Multiline Python insertion indentation | 0.4.7, `script_library.py` | Pure rendering tests retained | **Outstanding** Qt cursor/selection workflow |
| M1 — Bad imported suffix converted to Python | 0.4.6–0.4.7, `script_library.py` | Strict suffix and legacy-source tests retained | **Outstanding** GUI import/legacy prefs |
| M2 — Imported favourites/key collision | 0.4.7, `script_library.py`, `app.py` | Remapping/merging tests retained | **Outstanding** GUI merge/Replace |
| A2 — Unsaved Environment Profile edits discarded | 0.4.7, `app.py` | Save/Discard/Cancel source state tests retained | **Outstanding** live modal transition tests |
| M3 — Blocking Syntax/Lint Check | 0.4.8, `app.py` | Separate QProcess/timer source assertions and existing tests retained | **Outstanding** actual responsiveness, cancellation and process cleanup |
| M4 — Invalid working-directory fallback | 0.4.8, `app.py`, `script_runtime.py` | Valid/invalid directory tests retained | **Outstanding** Run/Arguments interactive checks |
| L1 — Environment value whitespace lost | 0.4.8, `script_runtime.py` | Whitespace and round-trip tests retained | **Outstanding** Profile Save/Reload/Run GUI |
| M5 — Python/Qt Unicode indexing | 0.4.9, `app.py`, `code_editor.py`, `utf16_positions.py` | Conversion, match-span and boundary tests pass; optional PyQt6 integration tests are included but skipped when unavailable | **Outstanding** real Qt search, replacement, highlighting and insertion |
| L2 — Outdated internal Help / BUILDING | 0.4.9, `docs/README.md`, `docs/BUILDING.md` | Current four-entry root and current build commands corrected against exact source tree; historical build notes identified | **Source-verified;** in-app F1 Help presentation not run |

## Truthfulness and completeness boundaries

This is the **historical 0.4.9 finding register**. Public README changes explicitly authorised for 0.5.1 supersede the older README lock assertion for that later release.

- Six supported script suffixes (`.py`, `.pyw`, `.sh`, `.bash`, `.zsh`, `.fish`), the established 156 built-in snippet catalogue, original code-aware Dark/Light palettes, protected file operations and application menus remain in the source. This register does not assert that every host-dependent workflow was executed.
- The locked public root `README.md` retains its exact original wording and formatting apart from `0.4.8` → `0.4.9` version substitutions. The separate internal Help/build documents are the authorised corrections.
- The original 0.4.2 editor and runtime implementation was the preservation authority. No Beespector Mono, Character Classes, Detected Strings, F8 carousel, or theme-port functionality is added.
