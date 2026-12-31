# Articulous

**Universal Blender MCP Bridge** — a standalone Windows desktop app by **Maithil Studios** that exposes local **Blender 4.x / 5.x** over a permanent **HTTPS Streamable HTTP** MCP endpoint (`https://<your-domain>/mcp`).

Download one `.exe`. No Python install, no repo clone, no manual add-on hunting.

> This repository hosts **official releases and documentation only**. Source code is not distributed here.

---

## Download

Grab the latest **`Articulous.exe`** from **[Releases](https://github.com/vickysahuhere/Articulous/releases/latest)**.

---

## What's Inside the `.exe`

- **Bundled Blender 4.x / 5.x Add-on** — 1-click auto-install & auto-enable across detected Blender versions, with optional auto-start on Blender launch (`127.0.0.1:9876`).
- **Built-in FastMCP v2.0 Server** — Exposes **13 Blender tools** over Streamable HTTP (`/mcp`) with zero external setup.
- **Interactive `look` MCP App (SEP-1865)** — Renders a live viewport widget (`ui://articulous/look.html`) with `.blend` metadata, quick **Refresh**, Mode/Shading switching, and **click-an-object-to-mention** raycast picking (`pick_object_at`).
- **Universal Vision Delivery** — Native MCP `ImageContent` + interactive widget for Claude/ChatGPT/VS Code, local path output when supported, and compact JPEG base64 fallback (`get_render_base64` / `look(..., return_base64=True)`) for cloud-only clients.
- **Smart Doctor Diagnostics** — Hop-by-hop health checks covering Blender installs, live socket ping, port conflicts, ngrok binary/session limits (`ERR_NGROK_108`), credentials, and public MCP handshake testing with 1-click fixes.

---

## Quick Start (First Run)

1. **Download & launch `Articulous.exe`** from **[Releases](https://github.com/vickysahuhere/Articulous/releases/latest)**.
2. **Follow the 4-step Setup Wizard** (launches automatically on first run):
   - **Step 1 · Add-on:** Detects Blender 4.x / 5.x and installs the bundled Articulous add-on in 1 click.
   - **Step 2 · Tunnel:** Verifies or installs `ngrok`.
   - **Step 3 · Keys:** Enter your free **ngrok Static Domain** and **Authtoken** (direct dashboard link included).
   - **Step 4 · Ready:** Copies your permanent endpoint URL: `https://<your-domain>/mcp`.
3. **Open Blender** (the Articulous add-on auto-starts, or click **Start Bridge Server** in Blender).
4. **Click `Connect`** on the Articulous **Deck**.
   - All 3 pipeline nodes (`Blender` → `MCP Core` → `HTTPS`) turn green.
   - Click **Test** to verify your live endpoint.

> Your credentials and preferences are saved locally in `%APPDATA%\Articulous\config.json` and persist across updates.

---

## Connect Any AI Agent / MCP Harness

Copy your endpoint URL from the **Deck** (`Copy Endpoint` or the **Quick Connect** buttons) and paste it into any client that supports **MCP Connectors** or **Streamable HTTP**:

### Claude (Web / Desktop)
1. Open **Settings → Connectors → Add custom connector**.
2. Name it `Articulous`.
3. Paste your `https://<your-domain>/mcp` URL and save.

### ChatGPT (Connectors / Developer Mode)
1. Open **Settings → Connectors** (enable Developer Mode if prompted).
2. Add a new MCP connector using your `https://<your-domain>/mcp` URL.

### Gemini / Antigravity / Google AI Harnesses
1. Add a remote **MCP (Streamable HTTP)** server in your connector or MCP config.
2. Point it to `https://<your-domain>/mcp`.

### Cursor
Click the **Cursor** tile in **Quick Connect** to copy the ready-to-paste config, or add this to `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "articulous": {
      "url": "https://<your-domain>/mcp"
    }
  }
}
```

### VS Code (GitHub Copilot MCP)
Add this to `.vscode/mcp.json` (or your user MCP settings):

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

### Claude Code / Windsurf / Cline / Any Streamable HTTP MCP Client
Any agent harness supporting remote **Streamable HTTP MCP** works directly with:

```text
https://<your-domain>/mcp
```

> **Note for CLI / JSON-based clients:** If your client expects a `mcpServers` block, use the **Cursor** JSON snippet above (substituting your own static domain).

---

## Available MCP Tools (13)

| Tool | Category | Description |
| --- | --- | --- |
| `look` | MCP App | Interactive viewport capture with Refresh, mode/shading switcher, and raycast picking. |
| `pick_object_at` | App Only | Raycast click-to-mention object picker used inside the `look` widget (`visibility=["app"]`). |
| `get_render_base64` | Vision | Compact JPEG base64 fallback for cloud-only MCP clients. |
| `get_scene_info` | Inspect | Scene hierarchy, render settings, bounds, and mesh/rig health. |
| `get_object_info` | Inspect | Detailed object transforms, modifiers, materials, and bones. |
| `get_node_tree` | Shaders | Read material, world, or geometry node graphs and links. |
| `list_datablocks` | Data | Browse meshes, materials, actions, armatures, and collections. |
| `inspect_blender_api` | API | Query live Blender 4.x / 5.x Python / RNA documentation. |
| `list_skills` | Skills | List local 3D and pipeline skills in the skills hub. |
| `read_skill` | Skills | Read full instructions for a local Blender skill. |
| `search_polyhaven_assets` | Assets | Search free CC0 Poly Haven HDRIs, textures, and models. |
| `import_polyhaven_asset` | Assets | Download and import a Poly Haven asset directly into Blender. |
| `execute_code` | Python | Run Python (`bpy`) scripts directly inside Blender. |

---

## Troubleshooting

Open the **Doctor** tab inside Articulous for automated diagnostics and 1-click fixes:

- **Blender Live Socket offline** — Open Blender and make sure the **Articulous MCP Server** add-on is enabled and started (or run **Install Add-on** from the Doctor/Settings tab).
- **`ERR_NGROK_108` (1-session limit)** — Another ngrok session is active on your account. Stop the other tunnel or click **Fix Tunnel** in Doctor.
- **Public MCP handshake fails** — Confirm your ngrok **Static Domain** matches the domain in your ngrok dashboard and click **Test** on the Deck.

---

## Credits

Built by **Maithil Studios** — [maithil.studio](https://maithil.studio) · GitHub [@vickysahuhere](https://github.com/vickysahuhere)
