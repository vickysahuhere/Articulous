<div align="center">

```text
 █████╗ ██████╗ ████████╗██╗ ██████╗██╗   ██╗██╗      ██████╗ ██╗   ██╗███████╗
██╔══██╗██╔══██╗╚══██╔══╝██║██╔════╝██║   ██║██║     ██╔═══██╗██║   ██║██╔════╝
███████║██████╔╝   ██║   ██║██║     ██║   ██║██║     ██║   ██║██║   ██║███████╗
██╔══██║██╔══██╗   ██║   ██║██║     ██║   ██║██║     ██║   ██║██║   ██║╚════██║
██║  ██║██║  ██║   ██║   ██║╚██████╗╚██████╔╝███████╗╚██████╔╝╚██████╔╝███████║
╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝   ╚═╝ ╚═════╝ ╚═════╝ ╚══════╝ ╚═════╝  ╚═════╝ ╚══════╝
```

### Universal Local MCP Hub · 5 Apps · 47 Tools · One Permanent HTTPS Endpoint

[![Release](https://img.shields.io/github/v/release/vickysahuhere/Articulous?color=FF5C00&label=Release)](https://github.com/vickysahuhere/Articulous/releases/latest)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-161412.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11%20%7C%20macOS-0078D4.svg)](https://github.com/vickysahuhere/Articulous/releases/latest)
[![MCP](https://img.shields.io/badge/MCP-Streamable%20HTTP-10B981.svg)](#connect-any-ai-client)

**Expose local Blender 4.x/5.x, Scoped Folders, DaVinci Resolve, OBS Studio, and Adobe After Effects & Photoshop to Claude, ChatGPT, Gemini, Cursor, or any MCP client.**

[⬇ Download Latest `Articulous.exe`](https://github.com/vickysahuhere/Articulous/releases/latest) · [Architecture](#-architecture) · [Setup Flow](#-first-run-flow) · [All 47 Tools](#-modules--tools-47) · [Build from Source](#-run--build-from-source)

</div>

---

## 🏗 Architecture

Everything runs locally on `127.0.0.1` and routes through **one single HTTPS `/mcp` endpoint** with instant live ON/OFF module gating:

```mermaid
flowchart LR
    subgraph AI["AI Clients & Harnesses"]
        C1["Claude"]
        C2["ChatGPT"]
        C3["Gemini / Antigravity"]
        C4["Cursor / VS Code"]
    end

    N["ngrok HTTPS Tunnel<br/>https://&lt;your-domain&gt;/mcp"]
    H["Articulous FastMCP Hub<br/>127.0.0.1:8000/mcp"]
    G{"Live Module Gate<br/>_require_module()"}

    subgraph LOCAL["Local Apps & Files (127.0.0.1 only)"]
        B["Blender 4.x / 5.x<br/>13 tools · TCP :9876"]
        F["Local Folders<br/>11 tools · Allowlist"]
        D["DaVinci Resolve<br/>8 tools · Scripting API"]
        O["OBS Studio<br/>8 tools · WebSocket :4455"]
        A["After Effects & Photoshop<br/>7 tools · ExtendScript"]
    end

    C1 & C2 & C3 & C4 -->|Streamable HTTP| N
    N --> H --> G
    G -->|ON| B
    G -->|ON| F
    G -->|ON| D
    G -->|ON| O
    G -->|ON| A
```

---

## 🚀 First-Run Flow

No Python install. No cloning. No `winget` required.

```mermaid
flowchart TD
    S0["Download & launch Articulous.exe"] --> S1["Step 1 · Blender Add-on<br/>1-click auto-install & enable"]
    S1 --> S2["Step 2 · HTTPS Tunnel Agent<br/>Direct in-memory ngrok download<br/>with live MB & % progress bar"]
    S2 --> S3["Step 3 · ngrok Credentials<br/>Get Static Domain ↗ + Get Authtoken ↗"]
    S3 --> S4["Step 4 · Ready<br/>Permanent https://&lt;your-domain&gt;/mcp"]
    S4 --> S5["Click Connect on Deck"]
    S5 --> S6["Paste URL into Claude / ChatGPT / Gemini / Cursor"]
```

> **Tip:** Open **Hub → Connected Folders** and assign a project folder so your AI can read briefs, save scripts, and keep renders organized in one place.

---

## 🛡 Local Folders Security Flow

Every filesystem call passes **4 strict gates** before touching disk:

```mermaid
flowchart LR
    R["MCP fs_* request"] --> G1{"Folders module<br/>toggled ON?"}
    G1 -- No --> X1["Reject: disabled"]
    G1 -- Yes --> G2{"Target folder<br/>Active?"}
    G2 -- No --> X2["Reject: folder OFF"]
    G2 -- Yes --> G3{"Inside root &<br/>not .env / key?"}
    G3 -- No --> X3["Reject: blocked"]
    G3 -- Yes --> G4{"Permission gate<br/>Read / Write / Delete"}
    G4 -- Allowed --> OK["Execute safely"]
    G4 -- Denied --> X4["Reject: toggle OFF"]
```

- Newly connected folders default to **Read-only** (`Write OFF`, `Delete OFF`).
- Blocks `../` traversal, absolute paths, symlink escapes, `.env`, `.env.*` (except `.env.example`), `*.pem`, `*.key`, and SSH keys.
- Directories can never be deleted via `fs_delete` (single files only).

---

## 🧩 Modules & Tools (47)

| Module | Tools | Default | Transport | Highlights |
| --- | :---: | :---: | --- | --- |
| **Blender 4.x / 5.x** | 13 | **ON** | Local TCP `:9876` | Bundled add-on, `bpy` execution, Poly Haven CC0 assets, interactive `look` MCP App (SEP-1865) |
| **Local Folders** | 11 | **ON** | Allowlist | `fs_list_roots`, `fs_list_dir`, `fs_read_file`, `fs_search_files`, `fs_grep_text`, `fs_write_file`, `fs_edit_file`, `fs_create_dir`, `fs_move`, `fs_delete` |
| **DaVinci Resolve** | 8 | **OFF** | Scripting API | `resolve_look`, timelines, media pool, render queue, `resolve_execute_python` |
| **OBS Studio** | 8 | **OFF** | WebSocket `:4455` | Pure-stdlib WS v5 (SHA-256 auth), `obs_look`, scenes, source visibility, record & stream control |
| **After Effects & Photoshop** | 7 | **OFF** | ExtendScript / COM | `photoshop_look`, `aftereffects_look`, layers, comps, `.jsx` execution |

---

## 🔌 Connect Any AI Client

Copy your permanent endpoint from the **Deck** (`Copy Endpoint` or **Quick Connect**):

- **Claude (Web / Desktop):** **Settings → Connectors → Add custom connector** → paste `https://<your-domain>/mcp`.
- **ChatGPT (Connectors / Developer Mode):** Add a custom MCP connector → paste `https://<your-domain>/mcp`.
- **Gemini / Antigravity / Any Streamable HTTP client:** Point remote MCP URL to `https://<your-domain>/mcp`.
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

## 🩺 Built-in Diagnostics & Utilities

- **Smart Doctor:** Hop-by-hop checks for Blender, sockets, ports, ngrok sessions (`ERR_NGROK_108`), credentials, and live public MCP handshakes — with 1-click fixes.
- **PowerShell Checks:** Copy-ready diagnostic commands dynamically tailored to **each user's PC paths** (always includes `cd`).
- **Native Clipboard Copy:** Uses Win32 `CF_UNICODETEXT` / `pbcopy` / `wl-copy` so WebView copy buttons always succeed.
- **Report Issue Button:** Header message icon accepts **text + up to 3 images** with strict **no-links** validation.
- **Developer Mode:** Toggle in Settings for dark live-log console, port overrides (`Blender`, `Bridge`, `OBS WS`), and tool schemas.

---

## 💻 Run & Build from Source

```bash
git clone https://github.com/vickysahuhere/Articulous.git
cd Articulous
python -m pip install -r requirements.txt
python blender_bridge_app.py
```

| Target | Command |
| --- | --- |
| Windows `.exe` | `.\build.bat` |
| macOS `.app` / `.dmg` | `bash build_macos.sh` |

---

## 🔒 Privacy & Local Storage

- Credentials and settings stay **strictly on your device** in `%APPDATA%\Articulous\config.json` (macOS: `~/Library/Application Support/Articulous/config.json`).
- No telemetry, no cloud database, no hardcoded keys or domains.

---

<div align="center">

[Apache License 2.0](LICENSE) + [NOTICE](NOTICE) (attribution required) · Built by **Maithil Studios** · [maithil.studio](https://maithil.studio) · [@vickysahuhere](https://github.com/vickysahuhere)

</div>
