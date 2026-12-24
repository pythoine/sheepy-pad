# Sheepy Pad 0.5.4 — Library Shortcuts

- Adopt the supplied root README and its updated screenshot URLs, with the release number and Library shortcut/visibility details brought up to date.
- Replace Ctrl+L with F9 for Library visibility. Add Shift+F9 to cycle Left Sidebar → Floating → Right Sidebar → Floating → Left Sidebar, including from the focused floating dialog. Remember the next sidebar across relaunches.
- Preserve the 0.5.3 sidebar visibility corrective and existing native appearance.

# Sheepy Pad 0.5.3 — Sidebar Visibility Corrective

- Save the embedded Library sidebar's hidden/shown preference independently of Left/Right placement. Both × and Ctrl+L persist visibility using the existing atomic settings store.
- Keep Start a Document sidebar-free, restore the saved visibility on document activation, and preserve explicit placement selection and Floating Only behaviour. Older configurations without the new boolean retain the existing default.
- No editor, appearance, packaging, resource or identity changes.

# Sheepy Pad 0.5.2 — AppStream Identity Corrective

- Restore the historical explicit reverse-DNS AppStream ID in the source-root component manifest, separate from the native desktop ID.
- Fix 0.5.1 source tests and release checks that incorrectly enforced its absence; add a focused identity regression.
- Preserve source-only distribution, approved README contents, existing artwork, editor and runtime behaviour.

## 0.5.1 — Repository, Help and Source-Only Corrective

- Moved the canonical repository and issue tracker to `github.com/pythoine/sheepy-pad`; updated Suite metadata and links.
- Routed F1 Documentation to the locked public source-root README and explicitly updated that README with user-authorised screenshots and links.
- Ported Nuxpad 2.4.0's live, two-column, category-filtered Keyboard Shortcuts inventory and modifier-token matching using native Qt widgets.
- Corrected About configuration label and publisher link placement, and renamed View → App Drag-and-Drop.
- Removed bundled distribution builders, old chrome styles and obsolete source tests; retained the original Dark/Light code-aware editor and host desktop appearance.
- Source-validation and metadata checks now match the source-only contract. Live Qt acceptance remains separate.

## 0.5.0 — 2026-12-11

- Normalised all issued source manifest path keys and hardened source integrity validation.
- Retained all previous correctness, editor, Library and persistence behaviour; generic Factory/GUI acceptance remains outstanding.

## 0.4.9 — 2026-12-05

- Convert Python regex and snippet cursor offsets to Qt UTF-16 positions where
  needed for supplementary Unicode characters; adjust code-aware syntax-format
  ranges and relevant editor cursor/length calculations, without changing any
  token rules or the original Dark/Light palette values.
- Correct current internal Help and Building descriptions of the four-entry
  source root, and distinguish historical build notes from current instructions.
- Add Unicode conversion regression tests, optional real-Qt integration tests
  and optional host interpreter workflows remain unverified if not run.
- Retain all 156 original built-in snippets, themes, artwork, runtime and
  persistence protections, and the locked root README except version numbers.

## 0.4.8 — 2026-12-05

- Run Syntax / Lint Check using a separate, non-modal Qt QProcess workflow; keep the editor responsive, honour existing 15-second syntax and 30-second optional lint timeouts, provide Cancel and display bounded diagnostics.
- Preserve the original Python, sh, Bash, Zsh and Fish checks, Ruff/ShellCheck detection, host-safe subprocess environment, and independence of the ordinary Run/Stop process.
- Validate working directories before accepting Run with Arguments and Working Directory dialogs; reject blank, ambiguous, missing and non-directory paths without silently using the application's process directory.
- Preserve leading/trailing whitespace in Environment Profile values after `=` without changing the existing names, limits or formatting rules.

## 0.4.7 — 2026-12-05

- Only visible, current-filter Script Library selections can be inserted, favourited or removed; stale no-results selections are disabled.
- Render multiline selected code with indentation preserved at the template marker, without changing the 156 built-in snippets.
- Remap colliding imported custom-snippet identifiers and their favourites atomically; preserve pre-existing identifiers and favourites.
- Reject unsupported persisted custom suffixes instead of silently relabelling them as Python, and protect original preference data before reduction.
- Protect unsaved Environment Profile edits during switching, creation, renaming, deletion, activation and dialog close using Save/Discard/Cancel; rollback failed saves.
- Detect legacy collections exceeding 64 custom snippets or eight profiles and require a full, private original-settings export before destructive edits to affected data.

## 0.4.6 — 2026-12-05

- Resolve preference conflicts without trapping windows; support reload/keep editing/explicit discard on close.
- Compare edited settings against their original raw disk values to prevent false concurrent-edit conflicts on older settings.
- Validate preferences on no-change saves and reject overwriting damaged or unexpectedly removed settings.
- Move process/terminal termination until after document and preferences closure is approved.
- Reject malformed snippet imports before Merge or Replace; validate identifiers, suffixes, favourites and limits strictly.
- Guard empty collection replacement with separate confirmation, and restore visible user layers when imports cannot be persisted.
- Reject Run with Arguments execution when its preferences cannot be committed.

## 0.4.5 — 2026-12-02

- Enforce the existing 64 custom-snippet maximum on Add and Import before modifying the user layer; oversized incoming collections or merged results are rejected without partial imports.
- Enforce the eight-profile limit including Default in the Environment Profiles dialog and profile normalisation, regardless of JSON entry order.
- Replace swallowed preference-write errors with visible warnings and truthful success messages for snippet Add/Import and environment-profile saving and activation.
- Serialize preference commits across Sheepy Pad windows/processes, save only locally changed preference keys, preserve concurrent independent updates, and explicitly reject conflicting edits to the same key.

## 0.4.2 — 2026-11-03

- Publish the approved, locked GitHub `README.md` at source root; subsequent editions may change only its version number unless explicitly instructed.
- Extend source manifest/QA and advance release identities. No editor, Library, run, UI or preferences changes.

## 0.4.1 — 2026-10-18

- Disabled global center-on-scroll so end-of-file no longer leaves an excessive scrollable blank region below short documents.
- Ported Maqarony Pad's gutter geometry fix so the line-number gutter stops above the native horizontal scrollbar rather than showing behind it.

## 0.4.0 — 2026-09-23

- Pad-family slogan corrected to “Friendly. Fast. Focused.”
- Application behavior otherwise unchanged from 0.3.0-r8.

## 0.3.0-r8
- Library defaults to Favourites only when the current document type has visible favourites; otherwise it defaults to All.
- Removing the final visible favourite while Favourites is selected immediately falls back to All.

## 0.3.0-r7
- Changed the embedded Library × to transiently hide the current Left/Right sidebar while preserving the saved View → Library placement; Ctrl+L restores it.
- Added Ctrl+4 for Select Interpreter, Ctrl+5 for Working Directory, and Ctrl+6 for Environment Profiles.

## 0.3.0-r6
- Remapped Open in External Editor to Ctrl+Shift+E.
- Remapped Launch in Terminal to Ctrl+1, Launch as Admin in Terminal to Ctrl+Shift+1, Run with Arguments to Ctrl+2, and Syntax / Lint Check to Ctrl+3.

# Sheepy Pad 0.3.0-r5 — 2026-08-23

- Removed Add/Remove Custom and Import/Export controls from the embedded Left/Right Library sidebar only; floating Library remains unchanged.
- Removed the non-working Alt+Enter keybinding from File → Properties; Properties now has no shortcut.

# Sheepy Pad 0.3.0-r4 — 2026-08-23

- Preserved all 37 previous built-in snippets and expanded the catalogue to 156 practical, type-aware snippets spanning Python/Python Windowed, sh, Bash, Zsh and Fish.
- Added Timblee/JSTS-style leading ★ favourite markers to Library rows.
- Added placement-aware `Ctrl+L`: floating-dialog toggle for Floating Only, transient sidebar hide/show for Left/Right with an active document.
- Remapped file actions: Properties Alt+Enter; External Editor Ctrl+Alt+O; Rename F2; Duplicate File Ctrl+Shift+D; Open Containing Folder Ctrl+Shift+O; removed Delete File shortcut.

# Sheepy Pad 0.3.0

- r3: hide the embedded Left/Right Library sidebar on Start a Document while preserving/restoring the saved placement when a document becomes active.

## 0.3.0-r2 — 2026-08-23

- Moved the Library command surface into **Run → Library**, directly after **Environment Profiles...** and before the Stop/Force Stop separator; removed the top-level Library menu/button.
- Removed the permanent toolbar Document Type shortcut; File → Document Type remains the canonical type control.
- Sidebar Library now uses a compact catalogue dropdown plus small × close button; floating Library remains tabbed.
- Updated split layouts so the split Find bar lives inside the editor column while left/right Library sidebars span the full workspace height.

## 0.3.0-r1 — 2026-08-22

- Corrected Start a Document to the established Timblee/JSTS compact type/default creation form.
- Added the matching File → New Type..., Default New Document..., and Document Type model.
- Purged all templates; Library is now snippet-only and follows the active document type.
- Restored Favourites-first Library behavior and Library → My Favourites synchronization.
- Added custom snippet add/remove plus versioned import/export user collections.
- Corrected View → Library to Left Sidebar / Right Sidebar / Floating Only, with Floating Only as the default.

## 0.3.0 — 2026-08-22

- Initial 0.3.0 Library/startup experiment; its template layer and non-standard presentation are superseded by 0.3.0-r1.
- Added Start a Document no-document workspace; Find stays visible/disabled and Edit stays visible/disabled until a document is active.
- Added independent persistent Dark Editor, default on.
- Harmonised App Drag-and-Drop wording.
- Moved Make/Remove Executable to top of Run and changed shortcut to Ctrl+Shift+X.
- Harmonised Edit with Timblee: Duplicate Line / Selection and Delete Line (Ctrl+Shift+K).

## 0.2.0-r4

- Toolbar-only hotfix: move the dynamic `Make Exec` / `Remove Exec` control before the launch/stop control bank.
- Idle order: `Make/Remove Exec | Launch | In Terminal | As Admin`; running order: `Make/Remove Exec | Stop | Force Stop`.

## Sheepy Pad 0.1.0

- Adopted the approved transparent-background Sheepy Pad master logo.
- Expanded runnable file support to `.py`, `.pyw`, `.sh`, `.bash`, `.zsh` and `.fish`.
- Added a dedicated Fish syntax highlighter.
- Added shebang-aware interpreter detection.
- Added persistent interpreter selection by script type.
- Added Run with Arguments (`Ctrl+Shift+R`) with direct argument-vector parsing.
- Added environment-variable profiles.
- Added syntax/lint checking (`Ctrl+Shift+L`) with optional host Ruff/ShellCheck integration.
- Added persistent working-directory selection.
- Added executable-permission status to the status bar.
