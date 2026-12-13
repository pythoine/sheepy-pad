# Sheepy Pad — Source Setup and Validation

Sheepy Pad 0.5.2 is distributed as a source application. It does not include platform-specific distribution or installer scripts.

## Source layout

The source root contains `README.md`, `LICENSE`, `main.py`, `suite-pythoine-component.json` and `sheepy_pad/`. The application icons, editor, Library, launch tools and internal technical documentation live under `sheepy_pad/`.

## Run locally

```bash
python3 -m venv sheepy_pad/.venv
source sheepy_pad/.venv/bin/activate
python -m pip install -r sheepy_pad/requirements.txt
python main.py
```

The lightweight `python -S main.py --version` interface works without GUI imports.

The optional source launcher `sheepy_pad/portable/run-sheepy-pad.sh` can be used on Linux. It does not install the application.

## Validate source

```bash
bash sheepy_pad/qa/static-qa.sh
```

The check runs the source integrity, release and regression tests. It does not replace actual GUI validation on a machine with PyQt6. The source checksum manifest is maintained with `python sheepy_pad/tools/source_manifest.py --write` and checked with `python sheepy_pad/tools/source_manifest.py`.

## F1 documentation

**Help → Documentation** (`F1`) opens the official `README.md` at the source root using the system default application for Markdown files. The internal `sheepy_pad/docs/README.md` remains a separate technical reference rather than the F1 target.
