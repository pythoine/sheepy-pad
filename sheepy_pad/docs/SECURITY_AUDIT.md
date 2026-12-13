# Sheepy Pad 0.4.2 — Security Notes


- Only regular `.py`, `.pyw`, `.sh`, `.bash`, `.zsh` and `.fish` files are accepted.
- Reads are bounded at 25 MiB and reject FIFOs/devices/special files.
- Save, rename, delete and executable-permission operations use file-state/identity checks to reduce path-replacement races.
- Preferences are size-bounded, written atomically and kept in a private configuration directory.
- Run with Arguments uses `shlex` only to split the user's text into an argument vector; the resulting launch uses QProcess/subprocess argument arrays and never evaluates the arguments through a shell.
- Environment profiles validate variable names and are bounded, but values are stored as plain text in `sheepy-pad.json`. They must not be treated as a credential vault.
- Custom Library snippets/favourites are a bounded user layer. Imports are limited to 1 MiB and validated; export uses a temporary file, fsync and destination-state recheck before replacement. Snippet insertion edits text only and does not execute the snippet.
- Syntax checking never imports the target Python script. Optional Ruff/ShellCheck integration runs host tools as the current user.
- Administrator launch remains explicit, warns before elevation and delegates authentication to `sudo` in a terminal. Sheepy Pad does not read or store credentials and does not claim to supervise the elevated descendant.
- Sheepy Pad is an editor/launcher, not a sandbox. Running a script executes that script with the user's permissions (or root permissions after an explicit administrator launch).
