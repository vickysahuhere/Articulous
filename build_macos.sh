#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

echo "[1/3] Installing/checking Python dependencies..."
python3 -m pip install --upgrade pip >/dev/null
python3 -m pip install -r requirements.txt >/dev/null

echo "[2/3] Building Articulous.app (v2.0.0)..."
python3 -m PyInstaller --noconfirm --windowed --onedir \
  --name "Articulous" \
  --add-data "blender_bridge_addon.py:." \
  --collect-all webview \
  --collect-data fastmcp \
  --collect-data mcp \
  --copy-metadata fastmcp \
  --copy-metadata mcp \
  --exclude-module mcp.cli \
  --hidden-import articulous_ui \
  --hidden-import mcp_app_look \
  --hidden-import mcp_folders \
  --hidden-import mcp_davinci \
  --hidden-import mcp_obs \
  --hidden-import mcp_adobe \
  --hidden-import mcp_registry \
  --hidden-import diagnostics \
  --hidden-import fastmcp.apps \
  --hidden-import fastmcp.apps.config \
  --hidden-import uvicorn.logging \
  --hidden-import uvicorn.loops.auto \
  --hidden-import uvicorn.protocols.http.auto \
  --hidden-import uvicorn.protocols.websockets.auto \
  --hidden-import uvicorn.lifespan.on \
  --hidden-import PIL.Image \
  --hidden-import PIL.ImageDraw \
  blender_bridge_app.py

echo "[3/3] Packaging Articulous-macOS.dmg..."
if command -v hdiutil >/dev/null 2>&1; then
  rm -f "dist/Articulous-macOS.dmg"
  hdiutil create -volname "Articulous v2.0" \
    -srcfolder "dist/Articulous.app" \
    -ov -format UDZO "dist/Articulous-macOS.dmg"
  echo "Done! Built dist/Articulous.app and dist/Articulous-macOS.dmg"
else
  echo "Done! Built dist/Articulous.app"
fi
