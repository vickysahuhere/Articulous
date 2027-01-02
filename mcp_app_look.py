"""SEP-1865 MCP App interactive viewport viewer for Blender Bridge v2.0 `look` tool.

Self-contained HTML/CSS/JS resource served with MIME type `text/html;profile=mcp-app`
at `ui://blender-bridge/look.html`. Supports:
- Live render display with .blend filename, timestamp, mode, shading, and resolution pills
- Live Refresh + quick Mode / Shading switcher (`tools/call` -> `look`)
- Click-an-object-to-mention raycast picking (`tools/call` -> `pick_object_at` + `ui/message`)
"""

LOOK_MCP_APP_URI = "ui://articulous/look.html"

LOOK_MCP_APP_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Articulous · Live Look</title>
<style>
  :root {
    --bg: #0b0f17;
    --panel: rgba(20, 25, 36, 0.86);
    --glass: rgba(255, 255, 255, 0.08);
    --glass-hi: rgba(255, 255, 255, 0.14);
    --rim: rgba(255, 255, 255, 0.18);
    --text: #f8fafc;
    --muted: rgba(226, 232, 240, 0.68);
    --accent: #e85d2a;
    --accent-hi: #ff7b42;
    --ok: #34d399;
    --warn: #fbbf24;
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    background: radial-gradient(circle at 85% 10%, rgba(232, 93, 42, 0.18), transparent 45%), var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", system-ui, sans-serif;
    overflow-x: hidden;
  }
  .app {
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding: 12px;
    max-width: 100%;
  }
  .topbar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 9px 12px;
    border-radius: 14px;
    background: var(--panel);
    border: 1px solid var(--rim);
    backdrop-filter: blur(18px);
  }
  .meta-left {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
  }
  .dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: var(--ok);
    box-shadow: 0 0 10px rgba(52, 211, 153, 0.7);
    flex-shrink: 0;
  }
  .dot.busy {
    background: var(--warn);
    box-shadow: 0 0 10px rgba(251, 191, 36, 0.75);
    animation: pulse 0.9s infinite alternate;
  }
  @keyframes pulse { from { opacity: 0.45; } to { opacity: 1; } }
  .blend-name {
    font-size: 13px;
    font-weight: 700;
    letter-spacing: -0.01em;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 240px;
  }
  .pill {
    font-family: "SF Mono", Consolas, monospace;
    font-size: 10.5px;
    font-weight: 600;
    padding: 2.5px 8px;
    border-radius: 999px;
    background: var(--glass);
    border: 1px solid var(--rim);
    color: var(--muted);
    white-space: nowrap;
  }
  .pill.accent {
    color: #fff;
    background: linear-gradient(180deg, rgba(255, 130, 68, 0.72), rgba(232, 93, 42, 0.58));
    border-color: rgba(255, 200, 170, 0.45);
  }
  .controls {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
  }
  select, button {
    font-family: inherit;
    font-size: 11.5px;
    font-weight: 600;
    color: var(--text);
    background: var(--glass);
    border: 1px solid var(--rim);
    border-radius: 9px;
    padding: 5px 9px;
    cursor: pointer;
    outline: none;
    transition: background 0.15s, transform 0.1s;
  }
  select option { background: #141924; color: #f8fafc; }
  button:hover, select:hover { background: var(--glass-hi); }
  button:active { transform: scale(0.97); }
  button.primary {
    background: linear-gradient(180deg, #ff7b42, #e85d2a);
    border-color: rgba(255, 215, 190, 0.55);
    color: #fff;
  }
  button.primary:disabled { opacity: 0.55; cursor: wait; }

  .stage-wrap {
    position: relative;
    width: 100%;
    border-radius: 14px;
    overflow: hidden;
    background: #0d111a;
    border: 1px solid var(--rim);
    min-height: 240px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .stage-wrap.pickable { cursor: crosshair; }
  .stage-img {
    display: block;
    width: 100%;
    height: auto;
    max-height: 540px;
    object-fit: contain;
    user-select: none;
    -webkit-user-drag: none;
  }
  .placeholder {
    padding: 48px 20px;
    text-align: center;
    color: var(--muted);
    font-size: 13px;
  }
  .reticle {
    position: absolute;
    width: 22px;
    height: 22px;
    margin-left: -11px;
    margin-top: -11px;
    border-radius: 50%;
    border: 2px solid var(--accent-hi);
    box-shadow: 0 0 0 2px rgba(0,0,0,0.55), 0 0 14px rgba(255, 123, 66, 0.85);
    pointer-events: none;
    display: none;
  }
  .reticle::after {
    content: "";
    position: absolute;
    left: 50%;
    top: 50%;
    width: 4px;
    height: 4px;
    margin: -2px 0 0 -2px;
    border-radius: 50%;
    background: #fff;
  }

  .pick-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 8px 12px;
    border-radius: 12px;
    background: var(--panel);
    border: 1px solid var(--rim);
    font-size: 12px;
  }
  .pick-info {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    color: var(--muted);
  }
  .pick-info b { color: var(--text); }
  .toggle-lbl {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 11px;
    color: var(--muted);
    cursor: pointer;
    user-select: none;
  }
  .toggle-lbl input { accent-color: var(--accent); cursor: pointer; }
</style>
</head>
<body>
<div class="app">
  <div class="topbar">
    <div class="meta-left">
      <span id="statusDot" class="dot"></span>
      <span id="blendName" class="blend-name">Blender Viewport</span>
      <span id="tsPill" class="pill">--:--:--</span>
      <span id="modePill" class="pill accent">QUAD</span>
    </div>
    <div class="controls">
      <select id="modeSel" title="View mode">
        <option value="quad">Quad</option>
        <option value="orbit">Orbit</option>
        <option value="camera">Camera</option>
        <option value="frames">Frames</option>
      </select>
      <select id="shadingSel" title="Shading">
        <option value="rendered">Rendered</option>
        <option value="solid">Solid</option>
        <option value="wireframe">Wireframe</option>
      </select>
      <button id="refreshBtn" class="primary" onclick="refreshLook()">↻ Refresh</button>
    </div>
  </div>

  <div id="stageWrap" class="stage-wrap pickable">
    <div id="placeholder" class="placeholder">Waiting for Blender render...</div>
    <img id="stageImg" class="stage-img" style="display:none;" alt="Blender viewport render" />
    <div id="reticle" class="reticle"></div>
  </div>

  <div class="pick-bar">
    <div id="pickInfo" class="pick-info">
      <span>Click anywhere on the viewport to pick &amp; mention a Blender object in chat.</span>
    </div>
    <div class="controls">
      <label class="toggle-lbl">
        <input type="checkbox" id="autoMention" checked />
        Auto-mention
      </label>
      <button id="mentionBtn" style="display:none;" onclick="sendMention()">Mention in Chat</button>
    </div>
  </div>
</div>

<script>
(function () {
  let reqId = 1;
  const pending = new Map();
  let lastMeta = { mode: "quad", shading: "rendered", target: "", resolution: 512 };
  let lastPick = null;

  function postRpc(msg) {
    window.parent.postMessage(msg, "*");
  }

  function callHost(method, params) {
    return new Promise((resolve, reject) => {
      const id = reqId++;
      pending.set(id, { resolve, reject });
      postRpc({ jsonrpc: "2.0", id, method, params: params || {} });
      setTimeout(() => {
        if (pending.has(id)) {
          pending.delete(id);
          reject(new Error("Host request timed out: " + method));
        }
      }, 60000);
    });
  }

  function notifyHost(method, params) {
    postRpc({ jsonrpc: "2.0", method, params: params || {} });
  }

  function setBusy(busy, label) {
    const dot = document.getElementById("statusDot");
    const btn = document.getElementById("refreshBtn");
    dot.classList.toggle("busy", busy);
    btn.disabled = busy;
    btn.textContent = busy ? (label || "Rendering...") : "↻ Refresh";
  }

  function applyToolResult(result) {
    if (!result) return;
    const content = result.content || [];
    let imgData = null;
    let imgMime = "image/jpeg";
    let meta = null;

    for (const item of content) {
      if (item && item.type === "image" && item.data) {
        imgData = item.data;
        imgMime = item.mimeType || "image/jpeg";
      } else if (item && item.type === "text" && item.text) {
        try {
          const parsed = JSON.parse(item.text);
          if (parsed && typeof parsed === "object") meta = parsed;
        } catch (_) {}
      }
    }

    if (!imgData && meta && meta.image_b64) {
      imgData = meta.image_b64;
    }

    if (meta) {
      lastMeta = Object.assign({}, lastMeta, meta);
      if (meta.blend_file) {
        document.getElementById("blendName").textContent = meta.blend_file;
      }
      if (meta.timestamp) {
        document.getElementById("tsPill").textContent = meta.timestamp;
      }
      const modeVal = (meta.mode || "quad").toLowerCase();
      const shadeVal = (meta.shading || "rendered").toLowerCase();
      document.getElementById("modePill").textContent = (modeVal + " · " + shadeVal).toUpperCase();
      const modeSel = document.getElementById("modeSel");
      const shadingSel = document.getElementById("shadingSel");
      if (modeSel) modeSel.value = modeVal;
      if (shadingSel) shadingSel.value = shadeVal;
    }

    if (imgData) {
      const img = document.getElementById("stageImg");
      const ph = document.getElementById("placeholder");
      img.src = "data:" + imgMime + ";base64," + imgData;
      img.style.display = "block";
      ph.style.display = "none";
      document.getElementById("reticle").style.display = "none";
      reportSize();
    }
  }

  function reportSize() {
    requestAnimationFrame(() => {
      const h = Math.max(320, document.body.scrollHeight + 4);
      notifyHost("ui/notifications/size-changed", { height: h });
    });
  }

  window.refreshLook = async function () {
    const mode = document.getElementById("modeSel").value;
    const shading = document.getElementById("shadingSel").value;
    setBusy(true, "Rendering...");
    try {
      const res = await callHost("tools/call", {
        name: "look",
        arguments: {
          mode,
          shading,
          target: lastMeta.target === "all" ? "" : (lastMeta.target || ""),
          resolution: lastMeta.resolution || 512
        }
      });
      applyToolResult(res);
    } catch (err) {
      document.getElementById("pickInfo").innerHTML = "<span>Refresh failed: " + String(err.message || err) + "</span>";
    } finally {
      setBusy(false);
    }
  };

  window.sendMention = async function () {
    if (!lastPick || !lastPick.object) return;
    const mats = (lastPick.materials && lastPick.materials.length) ? (" (material: " + lastPick.materials[0] + ")") : "";
    const loc = lastPick.hit_location ? (" at [" + lastPick.hit_location.join(", ") + "]") : "";
    const text = "Focusing on Blender object `" + lastPick.object + "`" + mats + loc + " (clicked in " + (lastPick.panel || "viewport") + ").";
    try {
      await callHost("ui/message", {
        role: "user",
        content: [{ type: "text", text }]
      });
      document.getElementById("pickInfo").innerHTML = "<b>" + lastPick.object + "</b> <span>sent to chat ✓</span>";
    } catch (err) {
      document.getElementById("pickInfo").innerHTML = "<b>" + lastPick.object + "</b> <span>(host did not accept ui/message)</span>";
    }
  };

  const stageImg = document.getElementById("stageImg");
  stageImg.addEventListener("click", async (ev) => {
    const rect = stageImg.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    const nx = Math.max(0, Math.min(1, (ev.clientX - rect.left) / rect.width));
    const ny = Math.max(0, Math.min(1, (ev.clientY - rect.top) / rect.height));

    const wrapRect = document.getElementById("stageWrap").getBoundingClientRect();
    const reticle = document.getElementById("reticle");
    reticle.style.left = (ev.clientX - wrapRect.left) + "px";
    reticle.style.top = (ev.clientY - wrapRect.top) + "px";
    reticle.style.display = "block";

    const info = document.getElementById("pickInfo");
    info.innerHTML = "<span>Raycasting into Blender...</span>";
    document.getElementById("mentionBtn").style.display = "none";

    try {
      const res = await callHost("tools/call", {
        name: "pick_object_at",
        arguments: { x: Number(nx.toFixed(4)), y: Number(ny.toFixed(4)) }
      });
      let data = null;
      for (const item of (res && res.content) || []) {
        if (item.type === "text" && item.text) {
          try { data = JSON.parse(item.text); } catch (_) {}
        }
      }
      if (data && data.hit && data.object) {
        lastPick = data;
        const matTxt = (data.materials && data.materials.length) ? (" · " + data.materials[0]) : "";
        info.innerHTML = "<b>" + data.object + "</b><span>" + (data.type || "MESH") + matTxt + "</span>";
        document.getElementById("mentionBtn").style.display = "inline-block";
        if (document.getElementById("autoMention").checked) {
          await window.sendMention();
        }
      } else {
        lastPick = null;
        info.innerHTML = "<span>" + ((data && data.message) || "No object hit at that pixel (background).") + "</span>";
      }
    } catch (err) {
      info.innerHTML = "<span>Pick error: " + String(err.message || err) + "</span>";
    }
  });

  stageImg.addEventListener("load", reportSize);

  window.addEventListener("message", (event) => {
    const msg = event.data;
    if (!msg || typeof msg !== "object") return;

    if (msg.id !== undefined && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id);
      pending.delete(msg.id);
      if (msg.error) reject(new Error(msg.error.message || "RPC error"));
      else resolve(msg.result);
      return;
    }

    if (msg.method === "ui/notifications/tool-result") {
      applyToolResult(msg.params);
    } else if (msg.method === "ui/notifications/tool-input" && msg.params && msg.params.arguments) {
      const a = msg.params.arguments;
      if (a.mode) document.getElementById("modeSel").value = a.mode;
      if (a.shading) document.getElementById("shadingSel").value = a.shading;
    }
  });

  // Perform SEP-1865 MCP Apps handshake
  callHost("ui/initialize", {
    protocolVersion: "2026-01-26",
    appInfo: { name: "Blender Bridge Look", version: "2.0.0" },
    appCapabilities: {}
  }).then(() => {
    notifyHost("ui/notifications/initialized", {});
    reportSize();
  }).catch(() => {
    reportSize();
  });
})();
</script>
</body>
</html>
"""
