@echo off
setlocal
cd /d "%~dp0"

echo [1/3] Updating Articulous app icon...
python make_icon.py || exit /b 1

echo [2/3] Building Articulous.exe (v2.0.0)...
python -m PyInstaller --noconfirm --onefile --windowed ^
  --name Articulous ^
  --icon articulous.ico ^
  --add-data "blender_bridge_addon.py;." ^
  --collect-all webview ^
  --collect-data fastmcp ^
  --collect-data mcp ^
  --copy-metadata fastmcp ^
  --copy-metadata mcp ^
  --exclude-module mcp.cli ^
  --hidden-import articulous_ui ^
  --hidden-import mcp_app_look ^
  --hidden-import mcp_folders ^
  --hidden-import mcp_davinci ^
  --hidden-import mcp_obs ^
  --hidden-import mcp_adobe ^
  --hidden-import mcp_registry ^
  --hidden-import diagnostics ^
  --hidden-import fastmcp.apps ^
  --hidden-import fastmcp.apps.config ^
  --hidden-import uvicorn.logging ^
  --hidden-import uvicorn.loops.auto ^
  --hidden-import uvicorn.protocols.http.auto ^
  --hidden-import uvicorn.protocols.websockets.auto ^
  --hidden-import uvicorn.lifespan.on ^
  --hidden-import PIL.Image ^
  --hidden-import PIL.ImageDraw ^
  blender_bridge_app.py || exit /b 1

echo [3/3] Updating root Articulous.exe...
copy /Y "dist\Articulous.exe" "Articulous.exe" >nul
echo Done! Updated Articulous.exe (v2.0.0) is ready. Your saved settings in %%APPDATA%%\Articulous\config.json are untouched.
pause
