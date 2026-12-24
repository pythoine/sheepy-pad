# Sheepy Pad

**Friendly. Fast. Focused.**

Sheepy Pad 0.5.4 is a lightweight standalone PyQt6 editor and launcher for runnable Python and shell scripts.

Repository: https://github.com/pythoine/sheepy-pad

## Supported files

- Python: `.py`, `.pyw`
- Shell: `.sh`, `.bash`, `.zsh`
- Fish: `.fish`

Sheepy Pad intentionally remains runnable-script-only; general `.txt`, `.toml`, `.ini` and `.env` files are out of scope.

## Current interface and editing capabilities (established in the 0.3.0 line)

- Carries the established Timblee/JSTS presentation forward and applies the later Timblee sidebar/split-layout refinements without changing Sheepy Pad's runnable-script scope.
- **Start a Document** is the compact no-document form: **Document type**, **Use this type as my default**, **Create Document**, and **Open Existing File...**. The available types are Python (`.py`), Python Windowed (`.pyw`), Shell (`.sh`), Bash (`.bash`), Zsh (`.zsh`) and Fish (`.fish`).
- **File** now follows the family creation model with **New**, **New Type...**, **Default New Document...**, **Open...**, and **Document Type**. `Ctrl+N` uses the configured default or asks for a type when **Always Ask** is selected.
- Start a Document and the editor share one document stack inside the editor column. In split layouts the Find bar is inside that editor column, so a left/right Library sidebar spans the full workspace height.
- Find remains visible but disabled on Start a Document; `Ctrl+F`, `F3`, `Shift+F3` and `Esc` follow document-active state.
- The Edit menu remains visible but every Edit action is disabled with no document. View Only remains a separate active-document restriction that still permits Copy, Select All and Go To Line.
- The **Library is snippet-only**. The initial 0.3.0 template experiment has been removed completely.
- Library tabs are **Favourites**, **All**, **Flow**, **Arguments**, **Environment**, **Files**, **Processes**, **Custom**. Snippets are automatically filtered to the active document type and include matching Syntax/Lint guidance.
- Favourites are persistent and shared between the **Favourites** catalogue and **Run → Library → My Favourites**.
- User snippets can be added/removed and imported/exported as a bounded `.sheepysnippets` user collection with Merge/Replace handling.
- **View → Library** is above Layout and offers exactly **Left Sidebar**, **Right Sidebar**, **Floating Only**. Floating Only is the default and leaves **Run → Library → Library...** available as the modeless floating Library. Sidebar mode uses a compact catalogue dropdown and small × close button; × hides the sidebar and remembers that visibility across launches without changing the saved Left/Right placement. F9 restores it. Its custom-snippet and import/export management buttons are intentionally omitted. The floating Library remains tabbed and retains those management controls. The embedded sidebar is suppressed on **Start a Document** even when Left/Right is the saved preference, and respects the saved visibility when a document becomes active.
- **View → App Drag-and-Drop → Opens on Active Window / Opens on New Window**.
- **Run → Make/Remove Executable** remains first in Run and uses `Ctrl+Shift+X`; the **Library** submenu now sits directly after **Environment Profiles...** and before the Stop/Force Stop separator.
- The snippet catalogue is substantially enriched while preserving every prior built-in entry: **156 built-in snippets** across Python/Python Windowed, POSIX shell, Bash, Zsh and Fish, all filtered to the active type with Syntax/Lint guidance.
- Favourite snippets display a leading **★** in both embedded and floating Library lists, synchronized with **My Favourites**.
- `Shift+F9` cycles Left Sidebar → Floating → Right Sidebar → Floating → Left Sidebar; the cycle resumes from the saved position.
- `F9` follows the saved Library view: it toggles the floating Library in **Floating Only**, or hides/shows the configured left/right sidebar for an active document, saving visibility without changing placement.
- File shortcuts: **Open in External Editor Ctrl+Shift+E**, **Rename F2**, **Duplicate File Ctrl+Shift+D**, **Open Containing Folder Ctrl+Shift+O**. **Properties** and **Delete File** intentionally have no keyboard shortcut.
- The permanent toolbar Document Type shortcut is removed; document type remains available from **File → Document Type**.
- Edit harmonisation retains **Duplicate Line / Selection** (`Ctrl+D`) and **Delete Line** (`Ctrl+Shift+K`).

## Current reliability protections (0.4.5–0.5.2)

- Custom snippets are capped at 64 and Environment Profiles at eight (including
  Default). Historical over-limit configurations are protected against silent
  reduction. Embedded and floating Library selections must remain visible in
  the active filter to be actionable.
- Snippet collection import validates external data before Merge or Replace;
  colliding imported keys and favourites are remapped. Multiline selections
  retain relative indentation when wrapped by a snippet.
- Saving preferences reports write failures and concurrent conflicting edits.
  Genuine conflicts offer recovery choices; a cancelled close does not stop a
  supervised script.
- Environment Profiles protect unsaved edits when changing profiles and retain
  whitespace in variable values. These values are stored as plain text, **not**
  in a secret manager.
- Run with Arguments and Working Directory reject invalid or missing directories
  rather than falling back to the process directory. Syntax / Lint Check uses
  a separate Qt process with cancellation, a 15-second syntax timeout and a
  30-second optional lint timeout, without blocking ordinary Run/Stop.
- Editor search and snippet insertion now convert Python code-point offsets
  to Qt UTF-16 cursor positions. The original Dark/Light syntax palettes and
  highlighter rules are unchanged.

The code paths above have source/static regression coverage. **Live PyQt6 GUI
0.5.2's source-only validation**; see `docs/QA.md` and `docs/AUDIT_0.5.2.md`.

## Portable source layout

The extracted source root contains exactly:

```text
README.md
LICENSE
main.py
suite-pythoine-component.json
sheepy_pad/
```

The root `README.md` is the locked public-facing document. This separate
`sheepy_pad/docs/README.md` is the application's internal Help document.

Launch from source with:

```bash
python main.py
```

or:

```bash
./sheepy_pad/portable/run-sheepy-pad.sh
```


```bash
```


```text
```

Preferences on Linux:

```text
~/.config/brunonlinespace/sheepy-pad/sheepy-pad.json
```

Environment profiles are stored in that JSON file as plain text. Do not put passwords, tokens or other secrets in them.

Licensed under GPLv3-or-later.

**Documentation routing:** F1 uses the public root `README.md`; this internal file is supplemental.
