"""Adobe After Effects & Photoshop ExtendScript MCP connector module."""

from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from fastmcp.utilities.types import Image as MCPImage
from mcp.types import TextContent

CREATE_NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0


def _detect_adobe_exes() -> dict:
    """Locate installed Photoshop and After Effects executables without modifying anything."""
    ps_exe = ""
    ae_exe = ""
    if sys.platform == "win32":
        adobe_root = Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Adobe"
        if adobe_root.is_dir():
            for d in sorted(adobe_root.iterdir(), reverse=True):
                if not d.is_dir():
                    continue
                low = d.name.lower()
                if not ps_exe and "photoshop" in low:
                    cand = d / "Photoshop.exe"
                    if cand.is_file():
                        ps_exe = str(cand)
                if not ae_exe and "after effects" in low:
                    cand = d / "Support Files" / "AfterFX.exe"
                    if cand.is_file():
                        ae_exe = str(cand)
    elif sys.platform == "darwin":
        apps_root = Path("/Applications")
        if apps_root.is_dir():
            for d in sorted(apps_root.iterdir(), reverse=True):
                low = d.name.lower()
                if not ps_exe and "adobe photoshop" in low:
                    ps_exe = str(d)
                if not ae_exe and "adobe after effects" in low:
                    ae_exe = str(d)
    return {"photoshop_path": ps_exe, "aftereffects_path": ae_exe}


def _run_photoshop_jsx(script: str) -> dict:
    if sys.platform == "win32":
        try:
            import win32com.client  # type: ignore
        except Exception:
            return {
                "status": "error",
                "message": "pywin32 is required for Photoshop COM automation on Windows.",
            }
        try:
            ps = win32com.client.Dispatch("Photoshop.Application")
            result = ps.DoJavaScript(script)
            return {"status": "ok", "result": "" if result is None else str(result)}
        except Exception as exc:
            return {
                "status": "error",
                "message": f"Photoshop ExtendScript failed (is Photoshop running?): {exc}",
            }
    elif sys.platform == "darwin":
        detected = _detect_adobe_exes()
        if not detected["photoshop_path"]:
            return {"status": "error", "message": "Adobe Photoshop not found in /Applications."}
        app_name = Path(detected["photoshop_path"]).name
        with tempfile.NamedTemporaryFile("w", suffix=".jsx", delete=False, encoding="utf-8") as tf:
            tf.write(script)
            jsx_path = tf.name
        try:
            osa = f'tell application "{app_name}" to do javascript file "{jsx_path}"'
            proc = subprocess.run(["osascript", "-e", osa], capture_output=True, text=True, timeout=30)
            if proc.returncode != 0:
                return {"status": "error", "message": proc.stderr.strip() or "osascript failed."}
            return {"status": "ok", "result": proc.stdout.strip()}
        finally:
            try:
                os.unlink(jsx_path)
            except OSError:
                pass
    return {"status": "error", "message": "Photoshop automation is supported on Windows and macOS only."}


def _run_aftereffects_jsx(script: str, timeout: float = 20.0) -> dict:
    detected = _detect_adobe_exes()
    ae_path = detected["aftereffects_path"]
    if not ae_path:
        return {
            "status": "error",
            "message": "Adobe After Effects executable not found on this machine.",
        }

    out_fd, out_path = tempfile.mkstemp(prefix="articulous_ae_", suffix=".json")
    os.close(out_fd)
    # Remove placeholder so we can detect when AE writes real output
    Path(out_path).unlink(missing_ok=True)

    escaped_out = out_path.replace("\\", "/")
    wrapped = (
        "(function() {\n"
        f"  var __outPath = {json.dumps(escaped_out)};\n"
        "  var __write = function(obj) {\n"
        "    var f = new File(__outPath); f.encoding = 'UTF-8'; f.open('w');\n"
        "    f.write(typeof obj === 'string' ? obj : obj.toSource()); f.close();\n"
        "  };\n"
        "  try {\n"
        f"    var __res = (function() {{\n{script}\n    }})();\n"
        "    __write(String(__res === undefined ? 'ok' : __res));\n"
        "  } catch (e) {\n"
        "    __write('ERROR: ' + e.toString());\n"
        "  }\n"
        "})();\n"
    )
    jsx_fd, jsx_path = tempfile.mkstemp(prefix="articulous_ae_", suffix=".jsx")
    os.close(jsx_fd)
    Path(jsx_path).write_text(wrapped, encoding="utf-8")

    try:
        if sys.platform == "win32":
            subprocess.Popen([ae_path, "-r", jsx_path], creationflags=CREATE_NO_WINDOW)
        elif sys.platform == "darwin":
            app_name = Path(ae_path).name
            osa = f'tell application "{app_name}" to DoScriptFile "{jsx_path}"'
            subprocess.run(["osascript", "-e", osa], capture_output=True, text=True, timeout=timeout)
        else:
            return {"status": "error", "message": "After Effects automation is supported on Windows and macOS only."}

        deadline = time.time() + timeout
        out_file = Path(out_path)
        while time.time() < deadline:
            if out_file.is_file() and out_file.stat().st_size > 0:
                text = out_file.read_text(encoding="utf-8", errors="replace").strip()
                if text.startswith("ERROR:"):
                    return {"status": "error", "message": text}
                return {"status": "ok", "result": text}
            time.sleep(0.25)
        return {
            "status": "error",
            "message": "After Effects script timed out waiting for output. Ensure After Effects is open and 'Allow Scripts to Write Files and Access Network' is enabled.",
        }
    finally:
        for p in (jsx_path, out_path):
            try:
                Path(p).unlink(missing_ok=True)
            except OSError:
                pass


def register_adobe_tools(mcp: Any, controller: Any) -> None:
    """Register all 5 Adobe After Effects & Photoshop MCP tools."""

    @mcp.tool()
    def adobe_status() -> dict:
        """Detect installed Adobe Photoshop and After Effects executables on this machine."""
        if (gate := controller._require_module("adobe_ae")):
            return gate
        controller._record_call("adobe_status()")
        det = _detect_adobe_exes()
        return {
            "status": "ok",
            "photoshop_installed": bool(det["photoshop_path"]),
            "photoshop_path": det["photoshop_path"],
            "aftereffects_installed": bool(det["aftereffects_path"]),
            "aftereffects_path": det["aftereffects_path"],
        }

    @mcp.tool()
    def photoshop_run_jsx(script: str) -> dict:
        """Run an ExtendScript (.jsx) snippet inside Adobe Photoshop and return its result."""
        if (gate := controller._require_module("adobe_ae")):
            return gate
        controller._record_call("photoshop_run_jsx(...)")
        return _run_photoshop_jsx(script)

    @mcp.tool()
    def photoshop_list_layers() -> dict:
        """Inspect the active Adobe Photoshop document dimensions and top-level layers."""
        if (gate := controller._require_module("adobe_ae")):
            return gate
        controller._record_call("photoshop_list_layers()")
        jsx = r"""
if (!app.documents.length) { return '{"error":"No active Photoshop document."}'; }
var doc = app.activeDocument;
var out = [];
for (var i = 0; i < doc.layers.length; i++) {
  var l = doc.layers[i];
  out.push('{"name":"' + l.name.replace(/"/g, '\\"') + '","visible":' + (l.visible ? 'true' : 'false') + '}');
}
return '{"name":"' + doc.name.replace(/"/g, '\\"') + '","width":"' + doc.width + '","height":"' + doc.height + '","layers":[' + out.join(',') + ']}';
"""
        res = _run_photoshop_jsx(jsx)
        if res["status"] != "ok":
            return res
        try:
            parsed = json.loads(res["result"])
            if "error" in parsed:
                return {"status": "error", "message": parsed["error"]}
            return {"status": "ok", "document": parsed}
        except Exception:
            return res

    @mcp.tool()
    def aftereffects_run_jsx(script: str) -> dict:
        """Run an ExtendScript (.jsx) snippet inside Adobe After Effects (return a value to capture output)."""
        if (gate := controller._require_module("adobe_ae")):
            return gate
        controller._record_call("aftereffects_run_jsx(...)")
        return _run_aftereffects_jsx(script)

    @mcp.tool()
    def aftereffects_list_comps() -> dict:
        """List compositions in the active Adobe After Effects project."""
        if (gate := controller._require_module("adobe_ae")):
            return gate
        controller._record_call("aftereffects_list_comps()")
        jsx = r"""
var proj = app.project;
if (!proj) { return '{"error":"No active After Effects project."}'; }
var comps = [];
for (var i = 1; i <= proj.numItems; i++) {
  var it = proj.item(i);
  if (it instanceof CompItem) {
    comps.push('{"name":"' + it.name.replace(/"/g, '\\"') + '","width":' + it.width + ',"height":' + it.height + ',"fps":' + it.frameRate + ',"duration":' + it.duration + ',"layers":' + it.numLayers + '}');
  }
}
return '[' + comps.join(',') + ']';
"""
        res = _run_aftereffects_jsx(jsx)
        if res["status"] != "ok":
            return res
        try:
            parsed = json.loads(res["result"])
            if isinstance(parsed, dict) and "error" in parsed:
                return {"status": "error", "message": parsed["error"]}
            return {"status": "ok", "count": len(parsed), "comps": parsed}
        except Exception:
            return res

    @mcp.tool()
    def photoshop_look(max_dim: int = 1024, quality: int = 82, return_base64: bool = False) -> list:
        """Capture the active Adobe Photoshop document as an image (Save for Web JPEG to temp file; leaves document unmodified).
        Tip: Assigning a project folder in Articulous Hub is recommended to keep assets, PSDs, and exports organized."""
        if (gate := controller._require_module("adobe_ae")):
            return [TextContent(type="text", text=json.dumps(gate))]
        controller._record_call("photoshop_look()")
        fd, tmp_path = tempfile.mkstemp(prefix="articulous_ps_", suffix=".jpg")
        os.close(fd)
        Path(tmp_path).unlink(missing_ok=True)
        escaped = tmp_path.replace("\\", "/")
        jsx = (
            "if (!app.documents.length) { 'ERROR: No active Photoshop document.'; } else {\n"
            f"  var f = new File({json.dumps(escaped)});\n"
            "  var opt = new ExportOptionsSaveForWeb();\n"
            "  opt.format = SaveDocumentType.JPEG; opt.quality = 82;\n"
            "  app.activeDocument.exportDocument(f, ExportType.SAVEFORWEB, opt);\n"
            "  app.activeDocument.name;\n"
            "}"
        )
        try:
            res = _run_photoshop_jsx(jsx)
            if res["status"] != "ok":
                return [TextContent(type="text", text=json.dumps(res))]
            if str(res.get("result", "")).startswith("ERROR:"):
                return [TextContent(type="text", text=json.dumps({"status": "error", "message": res["result"]}))]
            out_file = Path(tmp_path)
            if not out_file.is_file() or out_file.stat().st_size == 0:
                return [TextContent(type="text", text=json.dumps({"status": "error", "message": "Photoshop did not write preview image."}))]
            b64, cw, ch = controller._encode_compact_jpeg_b64(out_file.read_bytes(), max_dim=max_dim, quality=quality)
            jpeg_bytes = base64.b64decode(b64)
            meta: dict[str, Any] = {
                "status": "ok",
                "app": "photoshop",
                "document": res.get("result", ""),
                "size": [cw, ch],
                "note": "Tip: Assigning a project folder in Articulous Hub is recommended to keep work organized.",
            }
            if return_base64:
                meta["mime_type"] = "image/jpeg"
                meta["base64_jpeg"] = b64
            return [
                MCPImage(data=jpeg_bytes, format="jpeg"),
                TextContent(type="text", text=json.dumps(meta)),
            ]
        finally:
            try:
                Path(tmp_path).unlink(missing_ok=True)
            except OSError:
                pass

    @mcp.tool()
    def aftereffects_look(time_sec: float | None = None, max_dim: int = 1024, quality: int = 82, return_base64: bool = False) -> list:
        """Capture a frame from the active Adobe After Effects composition as an image via saveFrameToPng().
        Tip: Assigning a project folder in Articulous Hub is recommended to keep AEPs, renders, and briefs organized."""
        if (gate := controller._require_module("adobe_ae")):
            return [TextContent(type="text", text=json.dumps(gate))]
        controller._record_call(f"aftereffects_look(t={time_sec if time_sec is not None else 'current'})")
        fd, tmp_path = tempfile.mkstemp(prefix="articulous_ae_frame_", suffix=".png")
        os.close(fd)
        Path(tmp_path).unlink(missing_ok=True)
        escaped = tmp_path.replace("\\", "/")
        t_expr = "comp.time" if time_sec is None else str(float(time_sec))
        jsx = (
            "var comp = app.project.activeItem;\n"
            "if (!(comp instanceof CompItem)) { throw new Error('Select/open a composition in After Effects first.'); }\n"
            f"comp.saveFrameToPng({t_expr}, new File({json.dumps(escaped)}));\n"
            "return comp.name;"
        )
        try:
            res = _run_aftereffects_jsx(jsx)
            if res["status"] != "ok":
                return [TextContent(type="text", text=json.dumps(res))]
            out_file = Path(tmp_path)
            if not out_file.is_file() or out_file.stat().st_size == 0:
                return [TextContent(type="text", text=json.dumps({"status": "error", "message": "After Effects did not write frame PNG."}))]
            b64, cw, ch = controller._encode_compact_jpeg_b64(out_file.read_bytes(), max_dim=max_dim, quality=quality)
            jpeg_bytes = base64.b64decode(b64)
            meta: dict[str, Any] = {
                "status": "ok",
                "app": "after_effects",
                "comp": res.get("result", ""),
                "time_sec": time_sec,
                "size": [cw, ch],
                "note": "Tip: Assigning a project folder in Articulous Hub is recommended to keep work organized.",
            }
            if return_base64:
                meta["mime_type"] = "image/jpeg"
                meta["base64_jpeg"] = b64
            return [
                MCPImage(data=jpeg_bytes, format="jpeg"),
                TextContent(type="text", text=json.dumps(meta)),
            ]
        finally:
            try:
                Path(tmp_path).unlink(missing_ok=True)
            except OSError:
                pass
