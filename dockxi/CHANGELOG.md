# Changelog

All notable changes to DockXI are documented here.  
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [1.0.0] — 2026-09-16 (planned)

### Added

**Dock core**
- Borderless, always-on-top WinUI 3 window with Mica (Win 11) / Acrylic (Win 10 22H2) backdrop
- Automatic light/dark mode and accent color sync via `UISettings.ColorValuesChanged` + registry watch

**Pinning**
- Pin apps, folders, and URLs via drag-and-drop from Explorer or right-click → Add
- Broken-target badge for missing files/folders (warning overlay)
- Duplicate-pin prevention with inline InfoBar
- First-run onboarding tip (disappears after first pin)
- 50-item limit with user-facing dialog

**Icon extraction**
- Real shell icons via `IShellItemImageFactory` (primary) and `SHGetFileInfo` (fallback)
- `.lnk` shortcut resolution via `IShellLinkW`
- Per-DPI icon buckets (100 % / 200 %) with in-memory LRU cache
- Favicon fetch for URL pins (best-effort, 5 s timeout, generic fallback)

**Reorder**
- Drag-to-reorder with 150 ms hold threshold and smooth implicit `Translation` animation
- Cancel via Escape or cursor > 80 px outside dock
- Drag-off-dock unpin with confirmation dialog
- Order persists across restarts

**Running indicator**
- 1 Hz process snapshot; accent-coloured dot appears within 1 s of launch
- Disappears within 3 s of process exit
- `AutomationProperties.Name = "Running"` for screen readers

**Hover zoom** (US-005)
- `ExpressionAnimation` per-icon scale on the DWM compositor thread (60 fps)
- Low / Medium / High magnification presets (1.4× / 1.8× / 2.2×)
- Blocked during slide transitions; disabled when `UISettings.AnimationsEnabled = false`

**Auto-hide** (US-006)
- 500 ms debounce slide-out; 100 ms cursor-edge poll triggers slide-in
- Working-area reservation (`SPI_SETWORKAREA`) when auto-hide is OFF
- DWM cloaking (`DWMWA_CLOAK`) on fullscreen detection — no taskbar flicker

**Multi-monitor** (US-011)
- `DisplayAreaWatcher` tracks connect/disconnect events
- Automatic migration to primary monitor on disconnect; auto-restore on reconnect
- Per-monitor DPI via `GetDpiForWindow` + `GetDpiForMonitor`
- "Display" submenu in context menu for manual monitor selection

**Dock position** (US-007)
- Top / Bottom / Left / Right via context menu or Settings
- Vertical icon layout for Left/Right edges; working area updated immediately

**Settings dialog** (M6)
- Icon size slider (32 – 96 dp, live apply)
- Position, auto-hide, zoom, auto-start toggles
- Config file path with "Open folder" link

**Auto-start** (US-012 / M6)
- `StartupTask` API (MSIX-native); default OFF

**Persistence** (US-009)
- Debounced (250 ms) atomic JSON write (`config.json.tmp` → `MoveFileEx`)
- Corrupt-config recovery to `config.json.corrupt-<timestamp>` + defaults
- Schema versioning for future migrations

**Keyboard** (NFR-A11Y-02)
- Delete key on focused tile → unpin confirm dialog

**Diagnostics**
- Rolling file log in `LocalState\Logs\DockXI-YYYYMMDD.log`
- "Open log folder" in context menu

### Packaging
- MSIX bundle (x64); `StartupTask` disabled by default
- `runFullTrust` + `internetClient` capabilities

---

## [Unreleased]

### Added
- **Overflow scrolling** — the dock's long axis is clamped to the monitor work
  area (40 px margin); when pinned tiles outgrow it, a hidden-scrollbar
  `ScrollViewer` scrolls them with the mouse wheel (wheel maps to the dock's
  long axis on every edge; touch panning supported)
- **Drag-to-pin onto a hidden dock** — dragging a file over the peek pill or
  the screen-edge reveal strip pops the auto-hidden dock open mid-drag so the
  drop can complete; an abandoned drag re-hides it (previously auto-hide had
  to be turned off before pinning)
- **Tray menu: "Start with Windows"** — checkable item that re-reads the HKCU
  Run key every time the menu opens, so the tick always matches reality
- **Context-aware Add file/folder pickers** — the dialogs open at the folder
  of the tile that was right-clicked (folder pin → itself, file/app pin →
  its containing folder); a right-click on empty plate space anchors to the
  nearest tile instead, skipping separators/URLs/broken paths

### Changed
- **New app icon** — a row of three rounded folders on a dark grey plate, the
  outer two blurred and cut by the edge, with a thin grey bar below; 16, 20 and
  24 px frames are drawn separately so the tray icon stays sharp
- **Tile tooltip** now renders as a dark rounded pill (matching the dock
  plate / context-menu theme) with a soft shadow, instead of bare white text
  that was unreadable over light windows
- **Auto-hide hidden state** is now a small centred pill (120 × 5 px) flush
  with the screen edge instead of a full-length strip
- **Auto-hide animation** split into two sequenced phases so SHOW reads as
  "slide out of the screen edge": pill widens into a full-length strip at the
  edge first, then the strip expands + slides out (hide is the exact mirror);
  interrupted transitions skip already-satisfied phases; duration 480 → 720 ms
  so the slide phase keeps its original pace; toggle cooldown 500 → 750 ms
  (kept ≥ animation length); end-of-transition state is logged to
  `logs/activity.log` as `[autohide]` lines for diagnostics

### Removed
- **50-item pin limit** — `PinnedItemRepository` no longer throws at capacity;
  overflow scrolling replaces the cap

See `docs/09-project-plan.md` for upcoming milestones.
