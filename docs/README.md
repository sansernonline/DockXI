# DockXI docs

Read the SRS first, then the dev notes before touching auto-hide, overflow scrolling or the tray icon.

| File | What it is |
|---|---|
| `dockxi-srs-v1.0.docx` | Software Requirements Specification (Thai), the approved issue · revision history on page 2 · named `DOCKXI-SRS-v1.0-APPROVED.docx` before 2026-12-07 |
| `src/srs.md` | Working source of the SRS. Edit this file, never the .docx. Version 2.0 (9-chapter ISO/IEC/IEEE 29148 layout) is waiting for approval here |
| `src/render-srs.py` | Renders `src/srs.md` into .docx with the cover and theme of `src/srs-template.docx` · usage at the top of the file |
| `src/srs-template.docx` | Cover, styles, header and footer the renderer fills in |
| `dev-notes.md` | Working knowledge from development sessions |
| `srs-cover-direction.md` | Why the SRS cover looks the way it does, and how it changed |
| `figures/srs-cover.png` | Preview of the SRS cover |
| `figures/src/` | Scripts that rebuild the cover background (usage at the top of each file) |

**Issuing a new SRS version:** once the owner approves the source, run `python docs/src/render-srs.py --out docs/dockxi-srs-v<M>.<m>.docx`, clear `status` in the front matter of `src/srs.md` first, and keep only the newest .docx in this folder (git keeps the older ones).

The developer guide for the code is [`../dockxi/README.md`](../dockxi/README.md).
