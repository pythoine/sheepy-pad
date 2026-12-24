# Sheepy Pad 0.5.4 — Source-only acceptance matrix

- F1 / Help → Documentation opens source-root `README.md` through the host file association; internal technical notes are not opened.
- Keyboard Shortcuts shows current QAction shortcuts from File, Edit, View, Run, Help plus actual window Find actions; no hard-coded shortcut inventory.
- Confirm fuzzy token matching for reordered modifiers, including `ctrl shift 1`, and search by command names.
- Check `All`/menu category filtering, empty-results message, native alternating rows, one-shot dialog, OK close and focus.
- Verify About has `Configuration`, the active repository link, and linked `(brunonlinespace)` after Bruno Machado with no extra profile-link line.
- Verify View → App Drag-and-Drop preserves both operating modes.
- Verify original code-aware editor Dark/Light schemes and host-native Qt application appearance.
- Verify source setup, canonical manifest, release checker, existing Library/persistence/execution regression suite and live GUI smoke where available.
- Verify `suite-pythoine-component.json` declares the historical AppStream ID `io.github.brunonlinespace.sheepy-pad` separately from native `desktop_id: sheepy-pad`; run the external factory AppStream validation.

## 0.3.0-r4 startup / Library / editor-palette checks

| ID | Area | Procedure | Expected result |
|---|---|---|---|
| LIB-01 | Startup | Launch with no file. | Compact Start a Document form is shown with Document type, default checkbox, Create Document and Open Existing File; no template controls are present. |
| LIB-02 | Default | Select a type, tick **Use this type as my default**, create it, then use `Ctrl+N`. | The saved type becomes the default. Use **File → Default New Document... → Always Ask** to restore the chooser. |
| LIB-03 | File | Inspect File. | `New`, `New Type...`, `Default New Document...`, `Open...`, separator, then `Document Type` appear in the established order. |
| LIB-04 | Layout | Cycle all four layouts on Start a Document. | Toolbar/Find vertical ordering matches the saved layout exactly. |
| LIB-05 | Find | Inspect Start a Document, then create/open a file. | Visible Find host is greyed/disabled on Start and enabled with an active document. |
| LIB-06 | Edit | Open Edit on Start, then on an active document and in View Only. | All Edit items disabled on Start; normal actions restore on activation; View Only disables mutating actions while Copy/Select All/Go To Line remain enabled. |
| LIB-07 | Snippets | Inspect Library for each runnable type. | No Templates category or template creation exists; only compatible snippets are shown and Syntax/Lint guidance matches the type. |
| LIB-08 | Favourites | Favourite/unfavourite snippets from floating/sidebar Library and use **Run → Library → My Favourites**. | Favourites tab is first and all Library surfaces/menu stay synchronized across restart. |
| LIB-09 | Custom | Add/remove a custom snippet using `[[selection]]`/`[[cursor]]`. | Custom tab updates and insertion follows the active document type. |
| LIB-10 | Transfer | Export/import `.sheepysnippets`; test Merge, Replace and Cancel. | Only custom snippets/favourites form the user collection; bounded validation and safe replacement behavior apply. |
| LIB-11 | Sidebar | Cycle **Left Sidebar**, **Right Sidebar**, **Floating Only**, resize, restart. | Labels/placement match Timblee; position and useful width persist; Floating Only hides embedded panel but **Run → Library → Library...** still opens. |
| LIB-12 | Sidebar controls | Enable Left/Right Sidebar. | Sidebar uses a compact catalogue dropdown (not tabs) and a small × close button; × hides the sidebar across relaunches without changing the saved Left/Right placement. F9 restores that same sidebar. Floating Library remains tabbed. |
| LIB-13 | No-document sidebar | Save Left or Right Sidebar, close/reopen to Start a Document, then create/open a script. | Embedded Library is hidden on Start a Document without changing the saved placement; once a document is active, the saved visibility is restored. |
| LIB-14 | Split geometry | Test both split layouts with Left Sidebar and Right Sidebar. | Sidebar spans the full workspace height; split Find bar is confined to the editor column at its configured top/bottom edge. |
| LIB-15 | Catalogue depth | Inspect/search every runnable type and compare against r3 favourites/custom data. | All prior snippets still exist; the enriched catalogue exposes high-frequency Python/Python Windowed, sh, Bash, Zsh and Fish patterns with type-appropriate Syntax/Lint guidance. |
| LIB-16 | Favourite stars | Favourite and unfavourite entries in sidebar and floating Library. | Favourite rows gain a leading ★ immediately on both surfaces; removing the favourite removes the marker. |
| LIB-17 | F9 — Floating | Set **Floating Only**, press `F9` twice. | Floating Library opens, then closes. |
| LIB-18 | F9 — Sidebar | Set Left/Right Sidebar with an active document, press `F9` twice. | Configured sidebar hides then returns without changing the checked View → Library placement; both states persist across relaunch. On Start a Document the embedded sidebar remains hidden. |
| LIB-19 | Visibility persistence | For each Left/Right placement, close the sidebar with ×, exit and reopen a script; restore with F9, exit and reopen again. | Sidebar stays hidden after the first relaunch and appears on the same side after the second. Its width and saved placement are retained. |
| LIB-20 | Shift+F9 — Cycle | With an active document, start at Left Sidebar and press Shift+F9 four times, including while the floating Library has focus. | Floating, Right, Floating, Left; each transition shows only the selected presentation and the saved cycle position survives restart. |
| LIB-R5 | Sidebar management controls | Compare embedded Left/Right Library with floating Library. | Sidebar omits Add/Remove Custom and Import/Export buttons; floating Library still shows all four controls. |
| MEN-34 | File shortcuts | Test Properties, External Editor, Rename, Duplicate and Containing Folder; inspect Delete File. | Properties and Delete File have no shortcut; Ctrl+Shift+E, F2, Ctrl+Shift+D and Ctrl+Shift+O work for External Editor, Rename, Duplicate and Containing Folder respectively. |
| MEN-35 | Run shortcuts | Trigger Run actions from keyboard. | Ctrl+1 Launch in Terminal; Ctrl+Shift+1 Launch as Admin; Ctrl+2 Run with Arguments; Ctrl+3 Syntax / Lint Check; Ctrl+4 Select Interpreter; Ctrl+5 Working Directory; Ctrl+6 Environment Profiles. |
| MEN-33 | Run/Library | Inspect toolbar and Run menu. | No permanent document-type toolbar shortcut exists; Run → Library is immediately after Environment Profiles... and before the Stop/Force Stop separator. |
| EDT-31 | Persistence | Untick Dark Editor, restart. | Light editor is restored; fresh config defaults to Dark Editor checked. |
| MEN-30 | View | Inspect drag/drop submenu. | `App Drag-and-Drop → Opens on Active Window / Opens on New Window`. |
| MEN-31 | Run | Inspect Run. | Make/Remove Executable is first, separator follows it, shortcut is Ctrl+Shift+X. |
| MEN-32 | Edit | Inspect Edit and test normal/View Only/no-document states. | Toggle Comment is followed by a separator; Duplicate Line / Selection is Ctrl+D; Delete Line is Ctrl+Shift+K and is treated as mutating. |

Use **P** pass, **F** fail, **B** blocked, **N/R** not run.

| ID | Area | Procedure | Expected result |
|---|---|---|---|
| BLD-01 | Source | Extract archive and list root. | Root contains only `main.py`, `README.md`, `LICENSE`, `suite-pythoine-component.json`, and `sheepy_pad/`. |
| BLD-02 | Source | `python main.py`. | Sheepy Pad opens normally. |
| BLD-04 | Assets | Inspect taskbar, window and About icons. | Approved transparent Sheepy Pad logo is used without surrounding backdrop. |
| FIL-01 | Python | Open/save/rename/duplicate `.py` and `.pyw`. | Both types remain fully supported. |
| FIL-02 | Shell | Open/save/rename/duplicate `.sh`, `.bash`, `.zsh`. | All remain fully supported. |
| FIL-03 | Fish | Open/save/rename/duplicate `.fish`. | Fish remains fully supported. |
| FIL-04 | Scope | Try `.txt`, `.toml`, `.ini`, `.env`. | Visible unsupported-file prompt; active document is not replaced. |
| HIL-01 | Python | Open representative Python. | Python colours are applied. |
| HIL-02 | Shell | Open sh/bash/zsh samples. | Shell colours are applied. |
| HIL-03 | Fish | Open Fish sample with `set`, `function`, variables and comments. | Dedicated Fish colouring is applied. |
| HIL-04 | Shebang | Open `.sh` containing `#!/usr/bin/env fish`. | Fish highlighting is selected. |
| RUN-01 | Python | Launch `.py` and `.pyw`. | Selected/shebang/default Python resolution works. |
| RUN-02 | sh | Launch `.sh`. | Selected interpreter, shebang or bash/sh fallback works. |
| RUN-03 | Bash | Launch `.bash`. | Bash is used unless explicitly overridden/shebang-selected. |
| RUN-04 | Zsh | Launch `.zsh`. | Zsh is used unless explicitly overridden/shebang-selected. |
| RUN-05 | Fish | Launch `.fish`. | Fish is used unless explicitly overridden/shebang-selected. |
| RUN-06 | Shebang | Give `.sh` a valid Fish/Python shebang. | Shebang takes priority over extension default. |
| RUN-07 | Selector | Run → Select Interpreter. | Automatic and explicit interpreter selection work and persist by suffix. |
| RUN-08 | Arguments | Press `Ctrl+2`, use quoted/spaced arguments. | Script receives the intended argument vector; no shell expansion occurs. |
| RUN-09 | Arguments terminal | Choose Run in terminal in Run with Arguments. | Script launches in terminal with the same arguments. |
| RUN-10 | Working dir | Select custom working directory and launch. | Script starts with that working directory. |
| RUN-11 | Working dir | Restore script-folder mode. | Script starts in its containing folder. |
| ENV-01 | Profiles | Create profile with multiple NAME=value entries and set active. | Values persist and are passed to a normal launch. |
| ENV-02 | Profiles | Launch in terminal with active profile. | Values are visible to the child script. |
| ENV-03 | Profiles | Enter invalid variable name. | Save is rejected with clear validation message. |
| CHK-01 | Python | Syntax / Lint Check valid/invalid Python. | Valid source passes; syntax error is reported without importing script. |
| CHK-02 | Shell | Syntax / Lint Check sh/bash/zsh. | Interpreter syntax-only check reports correctly. |
| CHK-03 | Fish | Syntax / Lint Check Fish. | `fish -n`-style validation reports correctly. |
| CHK-04 | Linters | Repeat with Ruff/ShellCheck absent and present. | Optional linter is used when available and safely skipped otherwise. |
| STA-01 | Status | Inspect saved executable/non-executable scripts. | `Exec: Yes`/`Exec: No` appears before Ln/Col/Char. |
| STA-02 | Status | Open untitled or Windows build. | `Exec: N/A` is shown where appropriate. |
| VIE-01 | View Only | Enable and attempt edit. | Edit blocked; first attempt explains View → View Only. |
| VIE-02 | View Only | Disable View Only. | Confirmation offers Keep View Only or Continue. |
| SEC-01 | Launch | Use arguments containing spaces/metacharacters. | Arguments are passed as values, not evaluated by a shell. |
| SEC-02 | Config | Inspect environment profile JSON. | Permissions remain private; UI warns profiles are not a secret store. |

## 0.2.0 Portapad-aligned theme checks

| ID | Area | Action | Expected |
|---|---|---|---|

## 0.2.0-r1 optional Qt payload hotfix

| ID | Area | Action | Expected |
|---|---|---|---|
| PDF-03 | Bundle | Run `validate_bundle`. | No Qt PDF, PrintSupport or WebEngine payload remains; XCB remains present. |

## 0.2.0-r3 run-control / terminal-supervision hotfix

| ID | Area | Action | Expected |
|---|---|---|---|
| RUN-30 | Toolbar idle | Open a saved runnable script without launching it. | Toolbar shows `Launch`, `In Terminal`, `As Admin`; `Stop` and `Force Stop` are hidden. |
| RUN-31 | Toolbar running | Launch a supervised script normally. | Launch controls hide; `Stop` and `Force Stop` appear in their place. |
| RUN-32 | Toolbar finish | Let the supervised script exit normally. | `Stop`/`Force Stop` disappear and the three launch controls return automatically. |
| RUN-33 | Terminal/TUI | Launch a TUI script in terminal, then close the terminal window. | TUI child stops, terminal-session state clears, and the idle launch controls return. |
| RUN-34 | Stop | During a supervised run press `Stop`. | Graceful stop is requested; toolbar remains in running state until the tracked process/session is actually cleared. |
| RUN-35 | Force Stop | During a supervised run press `Force Stop`. | Tracked process/session is force-stopped and idle launch controls return. |
| EDT-31 | EOF scrolling | Open a short document with many empty viewport rows, move to the last line and scroll. | Final lines remain naturally near the bottom; the document cannot be centered high enough to expose the former excessive EOF blank scroll region. |
| EDT-32 | Horizontal scrollbar gutter | Disable wrapping, create a line wider than the editor and show the horizontal scrollbar. | The line-number gutter stops above the native horizontal scrollbar and is not painted behind its strip. |

## 0.4.5 — Data-integrity acceptance gates

- DIR-01: 64 custom snippets may be saved. Attempting to add the 65th must show a limit warning and leave user data intact.
- DIR-02: Importing more than 64 custom snippets, or merging above 64, must be rejected *before* changing the active collection, with an explicit message.
- DIR-03: Environment Profiles must disable/reject New once eight profiles exist, including Default. Saving and reloading an eight-profile JSON object must keep those eight.
- DIR-04: Force preferences `os.replace` to raise `OSError`: the caller must see a visible failure and no success status; original file must remain intact.
- DIR-05: Two windows making changes to distinct preference keys must both persist. A conflicting edit to the same key must warn and must not overwrite the first window's saved value.
- DIR-06: Repeat DIR-01 through DIR-05 using real PyQt6 widgets on Fedora. This cannot be certified by static tests alone.

## 0.5.1 — Unicode and final-closure verification

The automated `test_release049.py` suite tests UTF-16 conversion, combined
regex offsets and source-level Qt boundary contracts. Its two actual Qt test
methods are **skipped** if PyQt6 is missing. Do not count skipped Qt tests as
successful interactive verification.

On a Fedora/PyQt6 host, manually verify the following with real widgets:

1. Find Next/Previous and highlighted search matches with `🐑 print("🐑")`
   before subsequent matches, both case-sensitive and insensitive. Compare the
   exact selected text and its position; use repeated searches and wrapping.
2. Replace and Replace All where emoji precede the match, and where the
   replacement itself contains supplementary characters; verify no neighbouring
   text changes and counts are correct.
3. Insert snippets containing `[[cursor]]` and selected text with emoji before
   the marker. Verify the cursor lands at the intended boundary and multiline
   Python snippet indentation remains valid.
4. Verify Python, shell and Fish syntax tokens immediately after emojis use
   their original Dark and Light palette values. Include triple-quoted strings
   across blocks, combining marks and non-BMP characters.
5. Type Return inside a source line after emoji and verify automatic indentation
   uses the prefix preceding the real Qt cursor position.
6. Duplicate a selected line containing emoji and paste/replace a near-limit
   document. Verify no truncation or unexpected limit bypass.
7. Re-run the 0.4.5–0.4.8 Library, profile, preferences, execution and
   working-directory test matrices below against the real running program.

All checks must be marked **passed**, **failed** or **not run**, with evidence.

## 0.4.8 — Execution-tool interactive verification

The following tests **require a working PyQt6 GUI** on the target system; static tests are not GUI validation:

1. Open a saved Python script and select Run → Syntax / Lint Check. Verify the non-modal check dialog does not block editor typing, menus, or normal Run/Stop.
2. Check valid/invalid Python, `.sh`, `.bash`, `.zsh`, `.fish` scripts against installed host interpreters. Verify syntax failure does not start lint, and success starts optional Ruff or ShellCheck only when supported and installed.
3. Start a deliberately long-running safe syntax/lint checker. Verify Cancel terminates it and the window remains responsive. Repeat with timeout and verify the 15-second syntax and 30-second lint bounds, readable diagnoses and output truncation at 20,000 characters.
4. Close the check dialog during a running check. Close the main window with unsaved changes and select Cancel; verify the checker continues and normal scripts are not terminated. Authorise Close and verify checker and script processes are stopped without orphans.
5. Run with Arguments: empty/whitespace/nonexistent/file/removed custom directory remains inside the dialog, with typed arguments intact and no launch. Valid absolute directory runs with that cwd. Repeat in Run → Working Directory. Script-folder mode stays the default.
6. Environment Profiles: save, reload and execute values with leading/trailing spaces and tabs and embedded `=`; verify exact round-trip. Test empty value, maximum 1,536-character value, invalid names and 16-variable limit.

## 0.4.7 — Library and Environment Profiles interactive verification

The following **require real PyQt6 acceptance** on Fedora/Qt. Automated non-GUI tests cannot establish these outcomes:

1. Embedded and floating Library: search for a nonexistent phrase, verify Insert/Favourite/Remove disabled; change type/category, no hidden item is actionable.
2. For a Python document, insert multiline selected lines into a Flow wrapper and verify syntax, indentation and cursor position. Repeat with nested indentation, blank lines and no trailing newline.
3. Merge an exported collection containing a custom key already present. Both entries must survive under distinct IDs and each imported favourite must refer to its imported entry. Test failed preferences save rollback.
4. In Environment Profiles, edit current text then switch profile. Test Save, Discard and Cancel. Inject failed Save: edits must remain visible and dropdown must return to the original name.
5. Repeat the dirty-editor test for New, Rename, Delete, Set Active, Close button and window-frame X/Escape; cancel must never abandon text.
6. Load older preferences containing nine profiles or 65 snippets. Verify unaffected settings can still save while modifying an affected collection requires a private full-original-settings backup first. Cancel that backup and ensure stored raw entries remain intact.
