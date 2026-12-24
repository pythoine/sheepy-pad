# Sheepy Pad 0.5.4 — Library Shortcuts

- Adopt the supplied root README and its updated screenshot URLs, with the release number and Library shortcut/visibility details brought up to date.
- Replace Ctrl+L with F9 for Library visibility. Add Shift+F9 to cycle Left Sidebar → Floating → Right Sidebar → Floating → Left Sidebar, including from the focused floating dialog. Remember the next sidebar across relaunches.
- Preserve the 0.5.3 sidebar visibility corrective and existing native appearance.

# Sheepy Pad 0.5.3 — Sidebar Visibility Corrective

- Save the embedded Library sidebar's hidden/shown preference independently of Left/Right placement. Both × and Ctrl+L persist visibility using the existing atomic settings store.
- Keep Start a Document sidebar-free, restore the saved visibility on document activation, and preserve explicit placement selection and Floating Only behaviour. Older configurations without the new boolean retain the existing default.
- No editor, appearance, packaging, resource or identity changes.

# Sheepy Pad 0.5.2 — AppStream Identity Corrective

- Restore the explicit `appstream_id` from the last pre-refactoring source (`io.github.brunonlinespace.sheepy-pad`) in the root Suite component manifest. The 0.5.1 refactoring removed it incorrectly, allowing the factory to produce an invalid bare `sheepy-pad` AppStream component ID.
- Keep native `desktop_id` as `sheepy-pad` and retain the new `https://github.com/pythoine/sheepy-pad` repository location. The existing AppStream identity is preserved for update continuity; no product rename or installed-data migration is introduced.
- Correct source QA/tests that incorrectly required the absence of `appstream_id`, and add a focused regression preventing that omission. No packaging scripts, Breeze styles or embedded AppStream generation are reintroduced.
- Factory 10, live AppStream validation, Linux GUI and cross-platform packaging must be verified by the target build environment; passing source tests does not establish AppImage acceptance.

# Sheepy Pad 0.5.1 — Repository, Help and Source-Only Corrective

- Moved the canonical repository and issue tracker to `github.com/pythoine/sheepy-pad`; updated Suite metadata and links.
- Routed F1 Documentation to the locked public source-root README and explicitly updated that README with user-authorised screenshots and links.
- Ported Nuxpad 2.4.0's live, two-column, category-filtered Keyboard Shortcuts inventory and modifier-token matching using native Qt widgets.
- Corrected About configuration label and publisher link placement, and renamed View → App Drag-and-Drop.
- Removed bundled distribution builders, old chrome styles and obsolete source tests; retained the original Dark/Light code-aware editor and host desktop appearance.
- Source-validation and metadata checks now match the source-only contract. Live Qt acceptance remains separate.

# Sheepy Pad 0.5.0 — Universal Technical Standards Corrective

- Normalised all issued source manifest path keys and hardened source integrity validation.
- Retained all previous correctness, editor, Library and persistence behaviour; generic Factory/GUI acceptance remains outstanding.

Direct source: exact issued 0.4.8. Rejected theme branches 0.4.3/0.4.4
were not used. Original source-editor colour palettes and syntax rules are
preserved.

- Correct Python/Qt Unicode indexing boundaries in search highlights, Find,
  snippet cursor insertion, highlighter formatting, indentation prefix
  slicing, and relevant length guards.
- Correct current internal Help and Building documentation, preserving the
  locked public root README except for release-version substitutions.
- Add focused source-only tests, optional real-Qt tests and the evidence-based
  `docs/AUDIT_0.4.9.md` closure register.

**Validation scope:** Automated non-Qt tests, source/file preservation and
archive integrity can be verified here. Actual PyQt6 editor interaction,
unless separately run on a suitable host. This release is not proof of complete
interactive audit closure.

---

# Sheepy Pad 0.4.8 — Execution-Tool Reliability Corrective

Source baseline: exact issued 0.4.7; accepted reference source: original 0.4.2. Rejected 0.4.3/0.4.4 themes were not used.

- Syntax / Lint Check now launches its existing syntax command and optional Ruff/ShellCheck stage in a separate, non-modal QProcess with 15/30-second timers, cancellation, process cleanup and 20,000-character display bound. Normal script execution remains a separate process.
- Run with Arguments and Working Directory now reject blank, missing or non-directory selections before accepting their dialogs. Invalid values leave the entered arguments and directory available for correction; script-folder remains the default.
- Environment Profile parsing preserves value whitespace after the first `=` while maintaining validation and storage limits.


---

# Sheepy Pad 0.4.7 — Script Library and Environment Profiles Corrective

Source baseline: issued 0.4.6; accepted reference: 0.4.2. No rejected theme branch was reused.

- Library filters and searches cannot leave a hidden item actionable.
- Multiline selection insertion preserves relative indentation and does not alter built-in snippet definitions.
- Imported custom-key collisions are remapped, with favourites mapped to the correct entries; existing keys remain unchanged.
- Unsupported suffixes in old preferences are not silently converted to Python.
- Environment Profile switching, creation, renaming, deletion, activation and closing protect unsaved edits through Save/Discard/Cancel.
- Previously over-limit saved custom snippets/profiles are detected and cannot be silently reduced. An explicit backup of the original on-disk preferences (which can include secrets) is required before editing affected collections.


---

# Sheepy Pad 0.4.6 — Persistence and Safe Import Corrective

Source baseline: issued 0.4.5; accepted reference: original 0.4.2. No rejected theme branch reused.

- Recover from same-setting multi-window conflicts with an explicit safe close choice.
- Prevent false preference conflicts involving missing/defaulted/normalised stored values.
- Validate a no-change preferences save without rewriting an intact file; report corruption or deletion.
- Never terminate a running process or terminal session when window closure is rejected.
- Strict all-or-nothing snippet-import validation and safe rollback when persistence fails.
- Existing empty imports require explicit replacement confirmation.
- Do not run with arguments if saving its chosen profile/arguments fails.


---

# Sheepy Pad 0.4.5 — Data Integrity and Preferences Corrective

This release is based strictly on the accepted 0.4.2 source, bypassing the rejected 0.4.3/0.4.4 experiments.

- H1: Reject Add and Import when the 64-entry custom-snippet limit would be exceeded, before changing the stored collection. Failed writes are shown as failures, not successes.
- H2: Enforce eight environment profiles including Default at creation and in stored-profile normalisation.
- H3: Report preferences write failures (including conflicts); no longer silently swallow them. A failed write leaves changes in the current window but does **not** claim they were persisted.
- M6: Serialize commits and merge independently modified preference keys across Sheepy Pad windows, refusing same-key conflicts to prevent silent overwrites.



---

# Sheepy Pad 0.4.1 — Editor Scrolling / Gutter Corrective

Sheepy Pad 0.4.1 is a narrowly scoped editor-behaviour corrective based on 0.4.0.

## Changes

- Disables QPlainTextEdit's global `centerOnScroll` policy so the document no longer scrolls the final lines unusually high above the bottom edge, reducing the large scrollable blank area after end-of-file.
- Preserves deliberate centring for **Go To Line**, which still calls `centerCursor()` explicitly after moving the cursor.
- Ports Maqarony Pad's horizontal-scrollbar gutter geometry fix: when the native horizontal scrollbar is visible, the line-number gutter stops above the scrollbar instead of painting behind the scrollbar strip.
- The gutter fix is limited to geometry; line-number visibility, width calculation, colours, fonts, scrolling and editor themes are unchanged.
