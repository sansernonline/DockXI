# DockXI docs

Read the SRS first, then the dev notes before touching auto-hide, overflow scrolling or the tray icon.

| File | What it is |
|---|---|
| `dockxi-srs-v2.0.docx` | Software Requirements Specification (Thai), the approved issue (2026-12-07) · revision history on page 2 · issue 1.0 lives in git history as `DOCKXI-SRS-v1.0-APPROVED.docx` |
| `src/srs.md` | Working source of the SRS. Edit this file, never the .docx. Add `status: รออนุมัติ` to the front matter while a new version waits for approval |
| `src/render-srs.py` | Renders `src/srs.md` into .docx with the cover and theme of `src/srs-template.docx` · usage at the top of the file |
| `src/srs-template.docx` | Cover, styles, header and footer the renderer fills in |
| `dev-notes.md` | Working knowledge from development sessions |
| `srs-cover-direction.md` | Why the SRS cover looks the way it does, and how it changed |
| `figures/srs-cover.png` | The SRS cover, page 1 of the .docx as Word renders it |
| `figures/src/` | Scripts that rebuild the cover background (usage at the top of each file) and the folder artwork taken from the app icon (`folder-icon.svg`, `.png`) |

**Issuing a new SRS version:** once the owner approves the source, run `python docs/src/render-srs.py --out docs/dockxi-srs-v<M>.<m>.docx`, clear `status` in the front matter of `src/srs.md` first, and keep only the newest .docx in this folder (git keeps the older ones).

The developer guide for the code is [`../dockxi/README.md`](../dockxi/README.md).
