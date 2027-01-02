# Articulous

**Open-source Universal Local MCP Hub** by **Maithil Studios** — expose local **Blender 4.x/5.x**, **Scoped Local Folders**, **DaVinci Resolve**, **OBS Studio**, and **Adobe After Effects & Photoshop** to **Claude, ChatGPT, Gemini, Cursor**, or any MCP-compatible AI client over one permanent **HTTPS Streamable HTTP** endpoint (`https://<your-domain>/mcp`).

Download one portable Windows `.exe`, or run/build directly from source under the **MIT License**.

---

## Download

Grab the latest **`Articulous.exe`** from **[Releases](https://github.com/vickysahuhere/Articulous/releases/latest)**.

---

## Features

- **5 Live Toggleable MCP Modules (47 Tools Total)**
  - **Blender 4.x / 5.x** (`13 tools`, default **ON**) — Bundled add-on (`blender_bridge_addon.py`) with 1-click auto-install & auto-enable, scene/object/node inspection, Poly Haven assets, `bpy` execution, and the interactive **`look` MCP App (SEP-1865)** viewport widget with click-to-mention raycast picking.
  - **Local Folders** (`11 tools`, default **ON**) — Scoped filesystem access with per-folder **Active** (ON), **Write** (OFF), and **Delete** (OFF) toggles, path-traversal/symlink blocking, and `.env`/secret-file blocking.
  - **DaVinci Resolve** (`8 tools`, default **OFF**) — Official `DaVinciResolveScript` local API with `resolve_look`, timelines, media pool, render queue, and Python scripting.
  - **OBS Studio** (`8 tools`, default **OFF**) — Pure-stdlib **OBS WebSocket v5** client (zero extra pip deps, SHA-256 auth) with `obs_look`, scene switching, source visibility, recording, and streaming control.
  - **After Effects & Photoshop** (`7 tools`, default **OFF**) — ExtendScript / COM automation with `photoshop_look`, `aftereffects_look`, layers, comps, and script execution.
- **Direct ngrok Installer with Live Progress** — Streams and extracts the official ngrok binary in memory into `%APPDATA%\Articulous\bin\` with live `%` and `MB / MB` progress (no `winget` or admin rights required), plus package-manager fallbacks and WinGet path scanning.
- **Smart Doctor & PowerShell Checks** — Automated hop-by-hop diagnostics with 1-click fixes and copyable PowerShell check commands (dynamically tailored to each PC with proper `cd` paths).
- **Native OS Clipboard Copy** — Reliable Win32 `CF_UNICODETEXT` (Windows) / `pbcopy` (macOS) / `wl-copy`/`xclip` (Linux) copy for all buttons.
- **Developer Mode & Issue Reporter** — Optional dark terminal console, port overrides, tool schemas, and a built-in **Report Issue** button (text + max 3 images, no links allowed).

---

## Quick Start

1. **Launch `Articulous.exe`** (or run `python blender_bridge_app.py`).
2. **Complete the 4-step Setup Wizard**:
   - **Add-on:** 1-click install & enable the bundled Blender add-on.
   - **Tunnel:** Automatic direct `ngrok` download with live progress bar.
   - **Keys:** Grab your free **ngrok Static Domain** (`Get static domain ↗`) and **Authtoken** (`Get authtoken ↗`).
   - **Ready:** Copy your permanent endpoint URL (`https://<your-domain>/mcp`).
3. **Click `Connect`** on the **Deck** and optionally open **Hub** to toggle modules or connect a project folder *(recommended to keep work organized!)*.

---

## Connect Any AI Agent / MCP Client

- **Claude (Web / Desktop):** **Settings → Connectors → Add custom connector** → paste `https://<your-domain>/mcp`.
- **ChatGPT (Connectors / Developer Mode):** Add a new MCP connector → paste `https://<your-domain>/mcp`.
- **Gemini / Antigravity / Any Streamable HTTP MCP client:** Point the remote MCP server URL to `https://<your-domain>/mcp`.
- **Cursor** (`~/.cursor/mcp.json`):
  ```json
  {
    "mcpServers": {
      "articulous": {
        "url": "https://<your-domain>/mcp"
      }
    }
  }
  ```
- **VS Code (Copilot MCP)** (`.vscode/mcp.json`):
  ```json
  {
    "servers": {
      "articulous": {
        "type": "http",
        "url": "https://<your-domain>/mcp"
      }
    }
  }
  ```

---

## Project Structure

```text
blender_bridge_app.py   # Main desktop app, FastMCP hub, ngrok manager, pywebview API
articulous_ui.py        # Warm-studio desktop UI (Deck, Doctor, Hub, Settings, Wizard)
diagnostics.py          # Smart Doctor, direct ngrok downloader, PowerShell checks
blender_bridge_addon.py # Bundled Blender 4.x/5.x TCP MCP add-on
mcp_app_look.py         # SEP-1865 interactive `look` MCP App HTML/JS viewer
mcp_registry.py         # Extensible module catalog & tool counter
mcp_folders.py          # Security-hardened Scoped Local Folders MCP (11 tools)
mcp_davinci.py          # DaVinci Resolve MCP (8 tools + resolve_look)
mcp_obs.py              # Pure-stdlib OBS WebSocket v5 MCP (8 tools + obs_look)
mcp_adobe.py            # After Effects & Photoshop ExtendScript MCP (7 tools + look)
make_icon.py            # 4x supersampled bunny mascot .ico generator
build.bat               # Windows PyInstaller build script
build_macos.sh          # macOS PyInstaller + DMG build script
.github/workflows/      # Automated Windows & macOS CI builds
```

---

## Run or Build from Source

### Run locally
```bash
git clone https://github.com/vickysahuhere/Articulous.git
cd Articulous
python -m pip install -r requirements.txt
python blender_bridge_app.py
```

### Build Windows `.exe`
```powershell
.\build.bat
```

### Build macOS `.app` / `.dmg`
```bash
bash build_macos.sh
```

---

## Security & Privacy

- All local app bridges stay strictly on `127.0.0.1` — only the single ngrok HTTPS `/mcp` endpoint is exposed.
- Credentials and settings stay locally in `%APPDATA%\Articulous\config.json` (macOS: `~/Library/Application Support/Articulous/config.json`).
- **Local Folders** default to **Read-only** (`Write OFF`, `Delete OFF`), block `..` traversal/symlinks outside each allowed root, and block `.env`, `.env.*` (except `.env.example`), `*.pem`, `*.key`, and SSH private keys.

---

## License

Released under the **[MIT License](LICENSE)** by **Maithil Studios** — [maithil.studio](https://maithil.studio) · GitHub [@vickysahuhere](https://github.com/vickysahuhere)
