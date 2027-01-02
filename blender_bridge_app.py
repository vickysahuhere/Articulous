import base64
import http.client
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import webbrowser
from datetime import datetime
from pathlib import Path

import uvicorn
import webview
from fastmcp import FastMCP
from fastmcp.apps import AppConfig, UI_MIME_TYPE
from fastmcp.utilities.types import Image as MCPImage
from mcp.types import TextContent
from PIL import Image as PILImage, ImageDraw as PILImageDraw

from diagnostics import (
    ADDON_TARGET_VERSION,
    apply_doctor_fix,
    detect_blender_installations,
    find_ngrok_cross_platform,
    get_app_data_dir,
    get_powershell_checks,
    install_blender_addon,
    install_ngrok_zero_cli,
    run_smart_doctor,
)
from mcp_adobe import register_adobe_tools
from mcp_app_look import LOOK_MCP_APP_HTML, LOOK_MCP_APP_URI
from mcp_davinci import register_davinci_tools
from mcp_folders import normalize_folder_entry, register_folder_tools, slugify_alias
from mcp_obs import register_obs_tools
from mcp_registry import (
    MODULE_REGISTRY,
    count_enabled_tools,
    default_modules_config,
    get_module_meta,
)

APP_NAME = "Articulous"
LEGACY_APP_NAMES = ("BlenderBridge", "BlenderGeminiBridge")
APP_TITLE = "Articulous"
APP_VERSION = "v2.0.0"
CREATE_NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0


def get_config_path() -> Path:
    cfg_dir = get_app_data_dir(APP_NAME)
    cfg_file = cfg_dir / "config.json"
    # Seamless migration from legacy BlenderBridge / BlenderGeminiBridge configs
    if not cfg_file.exists():
        for legacy_name in LEGACY_APP_NAMES:
            legacy = cfg_dir.parent / legacy_name / "config.json"
            if legacy.exists():
                try:
                    cfg_file.write_text(legacy.read_text(encoding="utf-8"), encoding="utf-8")
                    break
                except Exception:
                    pass
    return cfg_file


DEFAULT_CONFIG = {
    "authtoken": "",
    "domain": "",
    "blender_host": "127.0.0.1",
    "blender_port": 9876,
    "bridge_port": 8000,
    "ngrok_path": "",
    "blender_exe": "",
    "skills_dir": "",
    "setup_complete": False,
    "dev_mode": False,
    "theme": "frost",
    "modules": default_modules_config(),
    "folders": [],
    "obs_host": "127.0.0.1",
    "obs_port": 4455,
    "obs_password": "",
}


def load_config() -> dict:
    path = get_config_path()
    cfg = dict(DEFAULT_CONFIG)
    cfg["modules"] = default_modules_config()
    cfg["folders"] = []
    if path.exists():
        try:
            saved = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                cfg.update(saved)
        except Exception:
            pass
    # Normalize modules map and folder list additively
    merged_mods = default_modules_config()
    saved_mods = cfg.get("modules")
    if isinstance(saved_mods, dict):
        for mid, val in saved_mods.items():
            if mid in merged_mods and isinstance(val, dict):
                merged_mods[mid] = {"enabled": bool(val.get("enabled", True))}
    cfg["modules"] = merged_mods
    saved_folders = cfg.get("folders")
    if isinstance(saved_folders, list):
        cfg["folders"] = [normalize_folder_entry(f) for f in saved_folders if isinstance(f, dict) and f.get("path")]
    else:
        cfg["folders"] = []
    cfg["theme"] = "frost"
    cfg["dev_mode"] = bool(cfg.get("dev_mode", False))
    return cfg


def save_config(cfg: dict) -> None:
    cfg["theme"] = "frost"
    path = get_config_path()
    path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def sanitize_domain(raw: str) -> str:
    d = (raw or "").strip()
    d = re.sub(r"^https?://", "", d, flags=re.IGNORECASE)
    d = d.split("/")[0].strip()
    return d


def check_tcp(host: str, port: int, timeout: float = 0.4) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False


def check_ngrok_online() -> tuple[bool, str]:
    conn = None
    try:
        conn = http.client.HTTPConnection("127.0.0.1", 4040, timeout=0.6)
        conn.request("GET", "/api/tunnels")
        resp = conn.getresponse()
        if resp.status == 200:
            data = json.loads(resp.read().decode("utf-8"))
            tunnels = data.get("tunnels", [])
            if tunnels:
                return True, tunnels[0].get("public_url", "")
    except Exception:
        pass
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
    return False, ""


class BridgeController:
    def __init__(self):
        self.config = load_config()
        self.logs: list[str] = []
        self._lock = threading.Lock()
        self._uvicorn_server: uvicorn.Server | None = None
        self._bridge_thread: threading.Thread | None = None
        self._ngrok_proc: subprocess.Popen | None = None
        self._running = False
        self._last_look_info: dict = {}
        self._call_count: int = 0
        self._blender_meta: dict = {"filename": "", "scene": "", "ts": 0.0}
        self._log(f"Articulous {APP_VERSION} ready. Local configuration loaded.")

    def _record_call(self, msg: str) -> None:
        with self._lock:
            self._call_count += 1
        self._log(msg)

    def _log(self, msg: str) -> None:
        ts = datetime.now().strftime("%H:%M:%S")
        with self._lock:
            self.logs.append(f"[{ts}] {msg}")
            if len(self.logs) > 150:
                self.logs = self.logs[-150:]

    def _send_to_blender(self, command_type: str, params: dict | None = None, timeout: float = 30.0) -> dict:
        host = self.config.get("blender_host", "127.0.0.1")
        port = int(self.config.get("blender_port", 9876))
        payload = {"type": command_type, "params": params or {}}
        try:
            with socket.create_connection((host, port), timeout=timeout) as sock:
                sock.sendall(json.dumps(payload).encode("utf-8"))
                chunks = []
                while True:
                    data = sock.recv(65536)
                    if not data:
                        break
                    chunks.append(data)
                    try:
                        return json.loads(b"".join(chunks).decode("utf-8"))
                    except json.JSONDecodeError:
                        continue
            return {"status": "error", "message": "Empty response from Blender"}
        except Exception as exc:
            return {"status": "error", "message": f"Cannot reach Blender on {host}:{port}: {exc}"}

    def _capture_look_image(
        self,
        mode: str = "quad",
        shading: str = "rendered",
        target: str = "",
        resolution: int = 512,
        frame: int | None = None,
        frames: list[int] | None = None,
        frame_count: int = 4,
        view: str = "camera",
    ) -> tuple[bytes, dict]:
        res = max(256, min(1024, int(resolution or 512)))
        mode_clean = (mode or "quad").strip().lower()
        if mode_clean not in ("quad", "camera", "orbit", "frames"):
            mode_clean = "quad"
        shading_clean = (shading or "rendered").strip().lower()
        if shading_clean not in ("rendered", "solid", "wireframe"):
            shading_clean = "rendered"
        view_clean = (view or "camera").strip().lower()
        fcount = max(2, min(12, int(frame_count or 4)))
        explicit_frames = [int(f) for f in (frames or [])[:12]]

        tmp_dir = Path(tempfile.mkdtemp(prefix="blender_bridge_look_"))
        try:
            out_dir_repr = repr(str(tmp_dir))
            target_repr = repr((target or "").strip().lower())
            mode_repr = repr(mode_clean)
            shading_repr = repr(shading_clean)
            view_repr = repr(view_clean)
            frame_repr = repr(int(frame)) if frame is not None else "None"
            frames_repr = repr(explicit_frames)

            bpy_code = f"""
import bpy, os, json, math
from mathutils import Vector

out_dir = {out_dir_repr}
target_q = {target_repr}
mode = {mode_repr}
shading_mode = {shading_repr}
view_name = {view_repr}
res = {res}
req_frame = {frame_repr}
explicit_frames = {frames_repr}
frame_count = {fcount}

scene = bpy.context.scene
orig_cam = scene.camera
orig_engine = scene.render.engine
orig_res_x = scene.render.resolution_x
orig_res_y = scene.render.resolution_y
orig_pct = scene.render.resolution_percentage
orig_fmt = scene.render.image_settings.file_format
orig_qual = getattr(scene.render.image_settings, "quality", 90)
orig_frame = scene.frame_current

wb = scene.display.shading
orig_wb_light = wb.light
orig_wb_color = wb.color_type
orig_wb_cavity = wb.show_cavity
orig_wb_xray = wb.show_xray
orig_wb_xray_a = wb.xray_alpha

temp_cam = None
temp_cam_data = None
labels = []
panel_cameras = []

def record_panel_cam(lbl):
    cam = scene.camera
    if not cam or not cam.data:
        panel_cameras.append({{"label": lbl}})
        return
    bpy.context.view_layer.update()
    mw = cam.matrix_world
    panel_cameras.append({{
        "label": lbl,
        "cam_matrix": [[float(mw[r][c]) for c in range(4)] for r in range(4)],
        "lens": float(cam.data.lens),
        "sensor_width": float(cam.data.sensor_width),
        "sensor_height": float(cam.data.sensor_height),
        "sensor_fit": str(cam.data.sensor_fit),
        "cam_type": str(cam.data.type),
        "ortho_scale": float(getattr(cam.data, "ortho_scale", 6.0)),
        "res_x": int(scene.render.resolution_x),
        "res_y": int(scene.render.resolution_y),
        "frame": int(scene.frame_current),
    }})

def find_view3d_override():
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == 'VIEW_3D':
                for region in area.regions:
                    if region.type == 'WINDOW':
                        return {{"window": win, "screen": win.screen, "area": area, "region": region}}, area.spaces.active
    return None, None

def render_panel(filepath):
    scene.render.filepath = filepath
    if shading_mode == "wireframe":
        ovr, space = find_view3d_override()
        if ovr and space:
            o_type = space.shading.type
            o_persp = space.region_3d.view_perspective
            o_ov = space.overlay.show_overlays
            o_wf = space.overlay.show_wireframes
            try:
                space.region_3d.view_perspective = 'CAMERA'
                space.shading.type = 'WIREFRAME'
                space.overlay.show_overlays = False
                with bpy.context.temp_override(**ovr):
                    bpy.ops.render.opengl(write_still=True)
                return
            except Exception:
                pass
            finally:
                space.shading.type = o_type
                space.region_3d.view_perspective = o_persp
                space.overlay.show_overlays = o_ov
                space.overlay.show_wireframes = o_wf
    bpy.ops.render.render(write_still=True)

def compute_bounds():
    meshes = [
        o for o in scene.objects
        if o.type == 'MESH' and not o.hide_render and not o.hide_viewport
    ]
    if target_q:
        matched = [o for o in meshes if target_q in o.name.lower()]
        if matched:
            meshes = matched
    if meshes:
        pts = []
        for o in meshes:
            mw = o.matrix_world
            for corner in o.bound_box:
                pts.append(mw @ Vector(corner))
        xs = [p.x for p in pts]
        ys = [p.y for p in pts]
        zs = [p.z for p in pts]
        mn = Vector((min(xs), min(ys), min(zs)))
        mx = Vector((max(xs), max(ys), max(zs)))
        center = (mn + mx) * 0.5
        size = mx - mn
        diag = max(0.3, size.length)
    else:
        mn = Vector((-1.0, -1.0, 0.0))
        mx = Vector((1.0, 1.0, 2.0))
        center = Vector((0.0, 0.0, 1.0))
        size = Vector((2.0, 2.0, 2.0))
        diag = 3.0
    return mn, mx, center, size, diag

try:
    if shading_mode == "solid":
        scene.render.engine = 'BLENDER_WORKBENCH'
        wb.light = 'STUDIO'
        wb.color_type = 'MATERIAL'
        wb.show_cavity = True
        wb.show_xray = False
    elif shading_mode == "wireframe":
        scene.render.engine = 'BLENDER_WORKBENCH'
        wb.light = 'FLAT'
        wb.color_type = 'SINGLE'
        wb.show_cavity = True
        wb.show_xray = True
        wb.xray_alpha = 0.35

    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 88
    scene.render.resolution_percentage = 100

    if mode == "frames":
        if explicit_frames:
            sample_frames = explicit_frames
        else:
            fs = int(scene.frame_start)
            fe = int(scene.frame_end)
            if fe <= fs:
                sample_frames = [fs]
            else:
                sample_frames = [int(round(fs + (fe - fs) * i / (frame_count - 1))) for i in range(frame_count)]

        use_scene_cam = (view_name == "camera" and orig_cam is not None)
        if use_scene_cam:
            aspect = orig_res_x / max(1, orig_res_y)
            if aspect >= 1.0:
                scene.render.resolution_x = res
                scene.render.resolution_y = max(128, int(round(res / aspect)))
            else:
                scene.render.resolution_y = res
                scene.render.resolution_x = max(128, int(round(res * aspect)))
        else:
            mn, mx, center, size, diag = compute_bounds()
            dist = diag * 1.45
            temp_cam_data = bpy.data.cameras.new("_BridgeLookCam")
            temp_cam_data.lens = 55.0
            temp_cam = bpy.data.objects.new("_BridgeLookCam", temp_cam_data)
            scene.collection.objects.link(temp_cam)
            scene.camera = temp_cam
            scene.render.resolution_x = res
            scene.render.resolution_y = res
            vmap = {{
                "front": center + Vector((0.0, -dist, size.z * 0.06)),
                "back": center + Vector((0.0, dist, size.z * 0.06)),
                "right": center + Vector((dist, 0.0, size.z * 0.06)),
                "left": center + Vector((-dist, 0.0, size.z * 0.06)),
                "top": center + Vector((0.0, -dist * 0.25, dist * 1.1)),
                "three_quarter": center + Vector((-dist * 0.58, -dist * 0.82, size.z * 0.12)),
            }}
            loc = vmap.get(view_name, vmap["three_quarter"])
            temp_cam.location = loc
            temp_cam.rotation_euler = (center - loc).to_track_quat('-Z', 'Y').to_euler()

        for idx, fnum in enumerate(sample_frames):
            scene.frame_set(fnum)
            lbl = f"F{{fnum}}"
            record_panel_cam(lbl)
            render_panel(os.path.join(out_dir, f"panel_{{idx:02d}}.jpg"))
            labels.append(lbl)
    elif mode == "camera" and orig_cam is not None:
        if req_frame is not None:
            scene.frame_set(req_frame)
        aspect = orig_res_x / max(1, orig_res_y)
        if aspect >= 1.0:
            scene.render.resolution_x = res
            scene.render.resolution_y = max(128, int(round(res / aspect)))
        else:
            scene.render.resolution_y = res
            scene.render.resolution_x = max(128, int(round(res * aspect)))
        lbl = f"CAM F{{scene.frame_current}}"
        record_panel_cam(lbl)
        render_panel(os.path.join(out_dir, "panel_00.jpg"))
        labels.append(lbl)
    else:
        if req_frame is not None:
            scene.frame_set(req_frame)
        mn, mx, center, size, diag = compute_bounds()
        dist = diag * 1.45
        temp_cam_data = bpy.data.cameras.new("_BridgeLookCam")
        temp_cam_data.lens = 55.0
        temp_cam = bpy.data.objects.new("_BridgeLookCam", temp_cam_data)
        scene.collection.objects.link(temp_cam)
        scene.camera = temp_cam
        scene.render.resolution_x = res
        scene.render.resolution_y = res

        def aim(loc, tgt, lens=55.0):
            temp_cam_data.lens = lens
            temp_cam.location = Vector(loc)
            direction = Vector(tgt) - Vector(loc)
            temp_cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

        if mode == "orbit":
            views = [
                (center + Vector((0.0, -dist, size.z * 0.12)), center, 50.0, "FRONT"),
                (center + Vector((dist, 0.0, size.z * 0.12)), center, 50.0, "RIGHT"),
                (center + Vector((0.0, dist, size.z * 0.12)), center, 50.0, "BACK"),
                (center + Vector((-dist * 0.72, -dist * 0.72, dist * 0.78)), center, 45.0, "TOP 3/4"),
            ]
        else:
            if size.z > max(size.x, size.y) * 0.85:
                head_tgt = Vector((center.x, center.y, mn.z + size.z * 0.84))
                close_dist = max(0.55, size.z * 0.56)
                panel4 = (head_tgt + Vector((-close_dist * 0.28, -close_dist * 0.96, close_dist * 0.06)), head_tgt, 75.0, "CLOSE-UP")
            else:
                panel4 = (center + Vector((-dist * 0.65, -dist * 0.65, dist * 0.82)), center, 48.0, "TOP 3/4")
            views = [
                (center + Vector((0.0, -dist, size.z * 0.05)), center, 58.0, "FRONT"),
                (center + Vector((-dist * 0.58, -dist * 0.82, size.z * 0.08)), center, 58.0, "3/4"),
                (center + Vector((0.0, dist, size.z * 0.05)), center, 58.0, "BACK"),
                panel4,
            ]

        for idx, (loc, tgt, lens, lbl) in enumerate(views):
            aim(loc, tgt, lens)
            record_panel_cam(lbl)
            render_panel(os.path.join(out_dir, f"panel_{{idx:02d}}.jpg"))
            labels.append(lbl)

    blend_file = bpy.path.basename(bpy.data.filepath) if bpy.data.filepath else "Untitled.blend"
    with open(os.path.join(out_dir, "meta.json"), "w", encoding="utf-8") as mf:
        json.dump({{"labels": labels, "panels": panel_cameras, "blend_file": blend_file}}, mf)
finally:
    scene.camera = orig_cam
    scene.render.engine = orig_engine
    scene.render.resolution_x = orig_res_x
    scene.render.resolution_y = orig_res_y
    scene.render.resolution_percentage = orig_pct
    scene.render.image_settings.file_format = orig_fmt
    try:
        scene.render.image_settings.quality = orig_qual
    except Exception:
        pass
    wb.light = orig_wb_light
    wb.color_type = orig_wb_color
    wb.show_cavity = orig_wb_cavity
    wb.show_xray = orig_wb_xray
    wb.xray_alpha = orig_wb_xray_a
    scene.frame_set(orig_frame)
    if temp_cam is not None:
        bpy.data.objects.remove(temp_cam, do_unlink=True)
    if temp_cam_data is not None:
        bpy.data.cameras.remove(temp_cam_data, do_unlink=True)
print("LOOK_OK")
"""
            resp = self._send_to_blender("execute_code", {"code": bpy_code}, timeout=150.0)
            if resp.get("status") != "success":
                raise RuntimeError(resp.get("message") or f"Blender look failed: {resp}")

            panels = sorted(tmp_dir.glob("panel_*.jpg"))
            if not panels:
                raise RuntimeError("Blender did not produce any look image panels.")

            labels: list[str] = []
            panel_cameras: list[dict] = []
            blend_file = "Untitled.blend"
            meta_path = tmp_dir / "meta.json"
            if meta_path.exists():
                try:
                    raw_meta = json.loads(meta_path.read_text(encoding="utf-8"))
                    labels = raw_meta.get("labels", [])
                    panel_cameras = raw_meta.get("panels", [])
                    blend_file = raw_meta.get("blend_file") or "Untitled.blend"
                except Exception:
                    pass

            imgs = [PILImage.open(p).convert("RGB") for p in panels[:12]]
            n = len(imgs)
            pw, ph = imgs[0].size
            gap = 4
            if n == 1:
                cols, rows = 1, 1
                grid = imgs[0]
                draw = PILImageDraw.Draw(grid)
                if labels:
                    lbl = labels[0]
                    draw.rectangle([8, 8, 8 + len(lbl) * 7 + 12, 28], fill=(16, 18, 24))
                    draw.text((14, 13), lbl, fill=(238, 242, 250))
            else:
                if n == 2:
                    cols, rows = 2, 1
                elif n <= 4:
                    cols, rows = 2, 2
                elif n <= 6:
                    cols, rows = 3, 2
                elif n <= 9:
                    cols, rows = 3, 3
                else:
                    cols, rows = 4, 3
                grid = PILImage.new("RGB", (pw * cols + gap * (cols - 1), ph * rows + gap * (rows - 1)), (18, 20, 26))
                draw = PILImageDraw.Draw(grid)
                for i, im in enumerate(imgs):
                    r, c = divmod(i, cols)
                    x = c * (pw + gap)
                    y = r * (ph + gap)
                    if im.size != (pw, ph):
                        im = im.resize((pw, ph), PILImage.LANCZOS)
                    grid.paste(im, (x, y))
                    if i < len(labels) and labels[i]:
                        lbl = labels[i]
                        draw.rectangle([x + 8, y + 8, x + 8 + len(lbl) * 7 + 12, y + 28], fill=(16, 18, 24))
                        draw.text((x + 14, y + 13), lbl, fill=(238, 242, 250))

            buf = io.BytesIO()
            grid.save(buf, format="JPEG", quality=88, optimize=True)
            img_bytes = buf.getvalue()
            look_info = {
                "blend_file": blend_file,
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "mode": mode_clean,
                "shading": shading_clean,
                "target": target or "all",
                "resolution": res,
                "cols": cols,
                "rows": rows,
                "gap": gap if n > 1 else 0,
                "pw": pw,
                "ph": ph,
                "total_w": grid.size[0],
                "total_h": grid.size[1],
                "panels": panel_cameras,
            }
            return img_bytes, look_info
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    def _encode_compact_jpeg_b64(self, img_bytes: bytes, max_dim: int = 768, quality: int = 80) -> tuple[str, int, int]:
        im = PILImage.open(io.BytesIO(img_bytes)).convert("RGB")
        md = max(256, min(1280, int(max_dim or 768)))
        q = max(50, min(95, int(quality or 80)))
        if max(im.size) > md:
            im.thumbnail((md, md), PILImage.LANCZOS)
        out = io.BytesIO()
        im.save(out, format="JPEG", quality=q, optimize=True)
        return base64.b64encode(out.getvalue()).decode("ascii"), im.size[0], im.size[1]

    def _pick_object_at(self, x: float, y: float) -> dict:
        """Raycast from the clicked normalized (x, y) pixel in the latest `look` render."""
        info = self._last_look_info
        panels = info.get("panels") or []
        if not panels:
            return {"hit": False, "message": "No active look capture yet. Click Refresh first."}

        nx = max(0.0, min(1.0, float(x)))
        ny = max(0.0, min(1.0, float(y)))
        total_w = int(info.get("total_w", 1))
        total_h = int(info.get("total_h", 1))
        cols = int(info.get("cols", 1))
        rows = int(info.get("rows", 1))
        pw = int(info.get("pw", total_w))
        ph = int(info.get("ph", total_h))
        gap = int(info.get("gap", 0))

        px = nx * total_w
        py = ny * total_h
        col = min(cols - 1, max(0, int(px // (pw + gap))))
        row = min(rows - 1, max(0, int(py // (ph + gap))))
        idx = row * cols + col
        if idx >= len(panels):
            return {"hit": False, "message": "Clicked outside rendered panels."}

        panel = panels[idx]
        if "cam_matrix" not in panel:
            return {"hit": False, "message": "Camera metadata unavailable for this panel."}

        local_x = max(0.0, min(float(pw), px - col * (pw + gap)))
        local_y = max(0.0, min(float(ph), py - row * (ph + gap)))
        u = local_x / max(1.0, float(pw))
        v = local_y / max(1.0, float(ph))

        code = f"""
import bpy, json
from mathutils import Matrix, Vector

panel = {repr(panel)}
u = {u!r}
v = {v!r}
scene = bpy.context.scene
orig_frame = scene.frame_current
try:
    if "frame" in panel and panel["frame"] is not None:
        scene.frame_set(int(panel["frame"]))
    depsgraph = bpy.context.evaluated_depsgraph_get()
    mw = Matrix(panel["cam_matrix"])
    origin = mw.translation.copy()

    res_x = max(1, int(panel.get("res_x", 512)))
    res_y = max(1, int(panel.get("res_y", 512)))
    aspect = res_x / float(res_y)
    sw = float(panel.get("sensor_width", 36.0))
    sh = float(panel.get("sensor_height", 24.0))
    fit = panel.get("sensor_fit", "AUTO")
    lens = max(1.0, float(panel.get("lens", 50.0)))

    if fit == "VERTICAL" or (fit == "AUTO" and aspect < 1.0):
        sensor_h = sh if fit == "VERTICAL" else sw
        sensor_w = sensor_h * aspect
    else:
        sensor_w = sw
        sensor_h = sensor_w / aspect

    ndc_x = (u - 0.5) * 2.0
    ndc_y = (0.5 - v) * 2.0

    if panel.get("cam_type") == "ORTHO":
        ortho = float(panel.get("ortho_scale", 6.0))
        ox = ndc_x * (ortho * 0.5) * (aspect if aspect >= 1.0 else 1.0)
        oy = ndc_y * (ortho * 0.5) / (1.0 if aspect >= 1.0 else aspect)
        ray_origin = mw @ Vector((ox, oy, 0.0))
        ray_dir = (mw.to_3x3() @ Vector((0.0, 0.0, -1.0))).normalized()
    else:
        dir_cam = Vector((ndc_x * (sensor_w * 0.5) / lens, ndc_y * (sensor_h * 0.5) / lens, -1.0)).normalized()
        ray_origin = origin
        ray_dir = (mw.to_3x3() @ dir_cam).normalized()

    hit, loc, normal, face_idx, obj, _mat = scene.ray_cast(depsgraph, ray_origin, ray_dir)
    if hit and obj is not None:
        mats = [m.name for m in getattr(obj.data, "materials", []) if m] if obj.data else []
        res = {{
            "hit": True,
            "object": obj.name,
            "type": obj.type,
            "materials": mats[:4],
            "hit_location": [round(loc.x, 3), round(loc.y, 3), round(loc.z, 3)],
            "panel": panel.get("label", ""),
        }}
    else:
        res = {{"hit": False, "panel": panel.get("label", ""), "message": "No object hit at that pixel."}}
    print("__BRIDGE_JSON__" + json.dumps(res))
finally:
    scene.frame_set(orig_frame)
"""
        return self._run_blender_json(code, timeout=20.0)

    def _run_blender_json(self, bpy_code: str, timeout: float = 45.0) -> dict:
        resp = self._send_to_blender("execute_code", {"code": bpy_code}, timeout=timeout)
        if resp.get("status") != "success":
            return {"status": "error", "message": resp.get("message") or str(resp)}
        out = str((resp.get("result") or {}).get("result", ""))
        marker = "__BRIDGE_JSON__"
        if marker in out:
            raw = out.split(marker, 1)[1].strip()
            try:
                return json.loads(raw)
            except Exception as exc:
                return {"status": "error", "message": f"JSON parse failed: {exc}", "raw": raw[:1000]}
        return {"status": "ok", "raw": out}

    def _inspect_scene_detailed(
        self,
        query: str = "",
        root: str = "",
        include_health: bool = True,
        limit: int = 40,
    ) -> dict:
        q_repr = repr((query or "").strip().lower())
        r_repr = repr((root or "").strip().lower())
        lim = max(1, min(200, int(limit or 40)))
        hlth = bool(include_health)
        code = f"""
import bpy, json
from mathutils import Vector

scene = bpy.context.scene
q = {q_repr}
root_q = {r_repr}
limit = {lim}
include_health = {hlth}

objs = list(scene.objects)
if root_q:
    root_obj = next((o for o in objs if o.name.lower() == root_q or root_q in o.name.lower()), None)
    if root_obj:
        def collect_tree(o):
            res = [o]
            for ch in o.children:
                res.extend(collect_tree(ch))
            return res
        objs = collect_tree(root_obj)
if q:
    objs = [o for o in objs if q in o.name.lower() or q in o.type.lower()]

total_matched = len(objs)
items = []
for o in objs[:limit]:
    entry = {{
        "name": o.name,
        "type": o.type,
        "visible": (not o.hide_viewport and not o.hide_render),
        "parent": o.parent.name if o.parent else None,
    }}
    if o.type == 'MESH' and o.data:
        entry["verts"] = len(o.data.vertices)
        entry["polys"] = len(o.data.polygons)
        entry["materials"] = [m.name for m in o.data.materials if m]
        entry["modifiers"] = [f"{{m.name}}:{{m.type}}" for m in o.modifiers]
        if o.bound_box:
            mw = o.matrix_world
            pts = [mw @ Vector(c) for c in o.bound_box]
            entry["bbox"] = {{
                "min": [round(min(p.x for p in pts), 3), round(min(p.y for p in pts), 3), round(min(p.z for p in pts), 3)],
                "max": [round(max(p.x for p in pts), 3), round(max(p.y for p in pts), 3), round(max(p.z for p in pts), 3)],
            }}
    elif o.type == 'ARMATURE' and o.data:
        entry["bones"] = len(o.data.bones)
    items.append(entry)

result = {{
    "filepath": bpy.data.filepath,
    "engine": scene.render.engine,
    "view_transform": scene.view_settings.view_transform,
    "resolution": [scene.render.resolution_x, scene.render.resolution_y],
    "frame_current": scene.frame_current,
    "frame_range": [scene.frame_start, scene.frame_end],
    "fps": scene.render.fps,
    "active_camera": scene.camera.name if scene.camera else None,
    "total_objects": len(scene.objects),
    "matched_objects": total_matched,
    "objects": items,
}}

if include_health:
    unapplied_scale = []
    empty_meshes = []
    armature_issues = []
    for o in scene.objects:
        if o.hide_render:
            continue
        if o.type == 'MESH':
            sx, sy, sz = o.scale
            if abs(sx - 1.0) > 0.02 or abs(sy - 1.0) > 0.02 or abs(sz - 1.0) > 0.02:
                unapplied_scale.append({{"name": o.name, "scale": [round(sx, 3), round(sy, 3), round(sz, 3)]}})
            if o.data and len(o.data.vertices) == 0:
                empty_meshes.append(o.name)
        elif o.type == 'ARMATURE' and o.pose:
            posed = [pb.name for pb in o.pose.bones if pb.location.length > 1e-4 or abs(pb.rotation_quaternion.w - 1.0) > 1e-4 or sum(abs(v) for v in pb.rotation_euler) > 1e-4]
            armature_issues.append({{"armature": o.name, "bones": len(o.data.bones), "posed_bones_count": len(posed), "posed_bones": posed[:12]}})
    missing_imgs = [img.name for img in bpy.data.images if img.filepath and not img.packed_file and not bpy.path.abspath(img.filepath)]
    result["health"] = {{
        "unapplied_scale_count": len(unapplied_scale),
        "unapplied_scale": unapplied_scale[:12],
        "empty_meshes": empty_meshes[:12],
        "armatures": armature_issues,
        "missing_images": missing_imgs[:12],
    }}

print("__BRIDGE_JSON__" + json.dumps(result))
"""
        return self._run_blender_json(code, timeout=45.0)

    def _inspect_object(self, object_name: str) -> dict:
        name_repr = repr((object_name or "").strip())
        code = f"""
import bpy, json
from mathutils import Vector

name = {name_repr}
obj = bpy.data.objects.get(name)
if not obj:
    low = name.lower()
    obj = next((o for o in bpy.data.objects if low in o.name.lower()), None)
if not obj:
    print("__BRIDGE_JSON__" + json.dumps({{"error": f"Object '{{name}}' not found"}}))
else:
    mw = obj.matrix_world
    pts = [mw @ Vector(c) for c in obj.bound_box] if obj.bound_box else []
    info = {{
        "name": obj.name,
        "type": obj.type,
        "visible_viewport": not obj.hide_viewport,
        "visible_render": not obj.hide_render,
        "location": [round(v, 4) for v in obj.location],
        "rotation_euler_deg": [round(v * 57.2958, 2) for v in obj.rotation_euler],
        "scale": [round(v, 4) for v in obj.scale],
        "parent": obj.parent.name if obj.parent else None,
        "children": [c.name for c in obj.children],
        "collections": [c.name for c in obj.users_collection],
        "constraints": [{{"name": c.name, "type": c.type}} for c in obj.constraints],
    }}
    if pts:
        info["world_bbox"] = {{
            "min": [round(min(p.x for p in pts), 4), round(min(p.y for p in pts), 4), round(min(p.z for p in pts), 4)],
            "max": [round(max(p.x for p in pts), 4), round(max(p.y for p in pts), 4), round(max(p.z for p in pts), 4)],
        }}
    if obj.type == 'MESH' and obj.data:
        info["verts"] = len(obj.data.vertices)
        info["edges"] = len(obj.data.edges)
        info["polys"] = len(obj.data.polygons)
        info["materials"] = [m.name if m else None for m in obj.data.materials]
        info["vertex_groups"] = [g.name for g in obj.vertex_groups[:40]]
        info["shape_keys"] = [k.name for k in obj.data.shape_keys.key_blocks] if obj.data.shape_keys else []
        mods = []
        for m in obj.modifiers:
            md = {{"name": m.name, "type": m.type, "viewport": m.show_viewport, "render": m.show_render}}
            for attr in ("thickness", "strength", "levels", "render_levels", "vertex_group", "object"):
                if hasattr(m, attr):
                    val = getattr(m, attr)
                    md[attr] = val.name if hasattr(val, "name") else (round(val, 5) if isinstance(val, float) else val)
            mods.append(md)
        info["modifiers"] = mods
    elif obj.type == 'ARMATURE' and obj.data:
        bones = []
        for b in obj.data.bones:
            h = mw @ b.head_local
            t = mw @ b.tail_local
            bones.append({{
                "name": b.name,
                "parent": b.parent.name if b.parent else None,
                "head": [round(h.x, 3), round(h.y, 3), round(h.z, 3)],
                "tail": [round(t.x, 3), round(t.y, 3), round(t.z, 3)],
            }})
        info["bones"] = bones
    print("__BRIDGE_JSON__" + json.dumps(info))
"""
        return self._run_blender_json(code, timeout=30.0)

    def _inspect_node_tree(self, name: str, context: str = "material") -> dict:
        name_repr = repr((name or "").strip())
        ctx_repr = repr((context or "material").strip().lower())
        code = f"""
import bpy, json

name = {name_repr}
ctx = {ctx_repr}
nt = None
resolved_name = name

if ctx == "world":
    w = bpy.data.worlds.get(name) if name else bpy.context.scene.world
    if w and w.use_nodes:
        nt = w.node_tree
        resolved_name = w.name
elif ctx == "geometry":
    ng = bpy.data.node_groups.get(name)
    if not ng and name:
        ng = next((g for g in bpy.data.node_groups if name.lower() in g.name.lower()), None)
    if ng:
        nt = ng
        resolved_name = ng.name
else:
    mat = bpy.data.materials.get(name)
    if not mat and name:
        mat = next((m for m in bpy.data.materials if name.lower() in m.name.lower()), None)
    if mat and mat.use_nodes:
        nt = mat.node_tree
        resolved_name = mat.name

if not nt:
    print("__BRIDGE_JSON__" + json.dumps({{"error": f"Node tree '{{name}}' (context={{ctx}}) not found or has no nodes"}}))
else:
    nodes = []
    for n in nt.nodes:
        nd = {{"name": n.name, "type": n.type}}
        if n.type == 'VALTORGB':
            nd["stops"] = [{{"pos": round(e.position, 3), "color": [round(c, 3) for c in e.color]}} for e in n.color_ramp.elements]
        elif n.type == 'MIX':
            nd["blend_type"] = n.blend_type
            nd["factor"] = round(float(n.inputs[0].default_value), 3) if hasattr(n.inputs[0], "default_value") else None
        elif n.type == 'BSDF_PRINCIPLED':
            nd["base_color"] = [round(c, 3) for c in n.inputs["Base Color"].default_value[:3]]
            nd["roughness"] = round(float(n.inputs["Roughness"].default_value), 3)
            nd["metallic"] = round(float(n.inputs["Metallic"].default_value), 3)
        elif n.type == 'RGB':
            nd["color"] = [round(c, 3) for c in n.outputs[0].default_value[:3]]
        elif n.type == 'TEX_IMAGE' and n.image:
            nd["image"] = n.image.name
        nodes.append(nd)
    links = [f"{{l.from_node.name}}.{{l.from_socket.name}} -> {{l.to_node.name}}.{{l.to_socket.name}}" for l in nt.links]
    print("__BRIDGE_JSON__" + json.dumps({{"name": resolved_name, "context": ctx, "nodes": nodes, "links": links}}))
"""
        return self._run_blender_json(code, timeout=30.0)

    def _http_get_json(self, url: str, timeout: float = 20.0) -> dict:
        req = urllib.request.Request(url, headers={"User-Agent": f"BlenderBridge-MCP/{APP_VERSION}"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def _download_file(self, url: str, dest: Path, timeout: float = 60.0) -> Path:
        dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": f"BlenderBridge-MCP/{APP_VERSION}"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        return dest

    def _search_polyhaven(
        self,
        asset_type: str = "all",
        categories: str = "",
        query: str = "",
        limit: int = 15,
    ) -> dict:
        atype = (asset_type or "all").strip().lower()
        if atype not in ("all", "hdris", "textures", "models"):
            atype = "all"
        params = {"t": atype}
        if (categories or "").strip():
            params["c"] = categories.strip()
        url = "https://api.polyhaven.com/assets?" + urllib.parse.urlencode(params)
        try:
            data = self._http_get_json(url, timeout=20.0)
        except Exception as exc:
            return {"status": "error", "message": f"Poly Haven API error: {exc}"}

        q_terms = [t for t in (query or "").strip().lower().split() if t]
        matches = []
        for aid, meta in data.items():
            if not isinstance(meta, dict):
                continue
            hay = " ".join([
                aid.lower(),
                str(meta.get("name", "")).lower(),
                " ".join(meta.get("categories", [])).lower(),
                " ".join(meta.get("tags", [])).lower(),
            ])
            if q_terms and not all(t in hay for t in q_terms):
                continue
            matches.append({
                "id": aid,
                "name": meta.get("name", aid),
                "type": {0: "hdris", 1: "textures", 2: "models"}.get(meta.get("type"), atype),
                "categories": meta.get("categories", [])[:6],
                "tags": meta.get("tags", [])[:8],
                "downloads": meta.get("download_count", 0),
            })
        matches.sort(key=lambda x: x["downloads"], reverse=True)
        lim = max(1, min(40, int(limit or 15)))
        return {"status": "ok", "total_matches": len(matches), "results": matches[:lim]}

    def _import_polyhaven(
        self,
        asset_id: str,
        asset_type: str = "hdris",
        resolution: str = "1k",
        target_object: str = "",
    ) -> dict:
        aid = (asset_id or "").strip()
        if not aid:
            return {"status": "error", "message": "asset_id is required"}
        atype = (asset_type or "hdris").strip().lower()
        res = (resolution or "1k").strip().lower()

        try:
            files_data = self._http_get_json(f"https://api.polyhaven.com/files/{urllib.parse.quote(aid)}", timeout=20.0)
        except Exception as exc:
            return {"status": "error", "message": f"Failed to fetch Poly Haven files for '{aid}': {exc}"}

        cache_dir = Path(tempfile.gettempdir()) / "blender_bridge_polyhaven" / aid
        cache_dir.mkdir(parents=True, exist_ok=True)

        if atype == "hdris":
            hdri_block = files_data.get("hdri", {})
            res_block = hdri_block.get(res) or hdri_block.get("2k") or hdri_block.get("1k") or next(iter(hdri_block.values()), None)
            if not isinstance(res_block, dict):
                return {"status": "error", "message": f"No HDRI files found for '{aid}'"}
            fmt_block = res_block.get("hdr") or res_block.get("exr") or next(iter(res_block.values()), None)
            dl_url = fmt_block.get("url") if isinstance(fmt_block, dict) else None
            if not dl_url:
                return {"status": "error", "message": f"No downloadable HDRI URL found for '{aid}'"}
            ext = ".hdr" if "hdr" in res_block else ".exr"
            local_file = cache_dir / f"{aid}_{res}{ext}"
            if not local_file.exists():
                self._download_file(dl_url, local_file)
            code = f"""
import bpy, json
path = {repr(str(local_file))}
scene = bpy.context.scene
if not scene.world:
    scene.world = bpy.data.worlds.new("World")
world = scene.world
world.use_nodes = True
nt = world.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputWorld")
bg = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 1.0
env = nt.nodes.new("ShaderNodeTexEnvironment")
img = bpy.data.images.load(path, check_existing=True)
env.image = img
nt.links.new(env.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
print("__BRIDGE_JSON__" + json.dumps({{"status": "ok", "imported": "hdri", "asset_id": {repr(aid)}, "file": path, "world": world.name}}))
"""
            return self._run_blender_json(code, timeout=45.0)

        if atype == "textures":
            downloaded: dict[str, str] = {}
            for map_key in ("Diffuse", "Rough", "nor_gl", "AO", "Displacement"):
                mblock = files_data.get(map_key)
                if not isinstance(mblock, dict):
                    continue
                rblock = mblock.get(res) or mblock.get("1k") or next(iter(mblock.values()), None)
                if not isinstance(rblock, dict):
                    continue
                fblock = rblock.get("jpg") or rblock.get("png") or next(iter(rblock.values()), None)
                dl_url = fblock.get("url") if isinstance(fblock, dict) else None
                if dl_url:
                    ext = Path(urllib.parse.urlparse(dl_url).path).suffix or ".jpg"
                    local_file = cache_dir / f"{aid}_{map_key}_{res}{ext}"
                    if not local_file.exists():
                        self._download_file(dl_url, local_file)
                    downloaded[map_key] = str(local_file)
            if not downloaded:
                return {"status": "error", "message": f"No texture maps found for '{aid}'"}
            code = f"""
import bpy, json
maps = {repr(downloaded)}
aid = {repr(aid)}
target_name = {repr((target_object or '').strip())}
mat_name = f"PH_{{aid}}"
mat = bpy.data.materials.get(mat_name) or bpy.data.materials.new(mat_name)
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

def load_tex(p, colorspace='sRGB'):
    n = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(p, check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    n.image = img
    return n

if "Diffuse" in maps:
    t = load_tex(maps["Diffuse"], "sRGB")
    nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
if "Rough" in maps:
    t = load_tex(maps["Rough"], "Non-Color")
    nt.links.new(t.outputs["Color"], bsdf.inputs["Roughness"])
if "nor_gl" in maps:
    t = load_tex(maps["nor_gl"], "Non-Color")
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(t.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

assigned = None
if target_name:
    obj = bpy.data.objects.get(target_name) or next((o for o in bpy.data.objects if target_name.lower() in o.name.lower()), None)
    if obj and obj.type == 'MESH':
        if obj.data.materials:
            obj.data.materials[0] = mat
        else:
            obj.data.materials.append(mat)
        assigned = obj.name
print("__BRIDGE_JSON__" + json.dumps({{"status": "ok", "imported": "texture", "material": mat.name, "maps": list(maps.keys()), "assigned_to": assigned}}))
"""
            return self._run_blender_json(code, timeout=45.0)

        if atype == "models":
            gltf_block = files_data.get("gltf", {})
            res_block = gltf_block.get(res) or gltf_block.get("1k") or next(iter(gltf_block.values()), None)
            if not isinstance(res_block, dict):
                return {"status": "error", "message": f"No GLTF model files found for '{aid}'"}
            fmt_block = res_block.get("gltf") or next(iter(res_block.values()), None)
            if not isinstance(fmt_block, dict) or not fmt_block.get("url"):
                return {"status": "error", "message": f"No downloadable GLTF URL for '{aid}'"}
            main_url = fmt_block["url"]
            main_name = Path(urllib.parse.urlparse(main_url).path).name or f"{aid}.gltf"
            main_file = cache_dir / main_name
            if not main_file.exists():
                self._download_file(main_url, main_file)
            includes = fmt_block.get("include") or {}
            for rel_path, inc_meta in includes.items():
                if isinstance(inc_meta, dict) and inc_meta.get("url"):
                    inc_dest = cache_dir / rel_path
                    if not inc_dest.exists():
                        self._download_file(inc_meta["url"], inc_dest)
            code = f"""
import bpy, json
path = {repr(str(main_file))}
before = set(o.name for o in bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=path)
after = sorted(set(o.name for o in bpy.data.objects) - before)
print("__BRIDGE_JSON__" + json.dumps({{"status": "ok", "imported": "model", "asset_id": {repr(aid)}, "objects": after}}))
"""
            return self._run_blender_json(code, timeout=60.0)

        return {"status": "error", "message": f"Unsupported asset_type '{atype}'. Use 'hdris', 'textures', or 'models'."}

    def _list_datablocks(self, kind: str = "all", query: str = "", limit: int = 60) -> dict:
        k_repr = repr((kind or "all").strip().lower())
        q_repr = repr((query or "").strip().lower())
        lim = max(1, min(200, int(limit or 60)))
        code = f"""
import bpy, json

kind = {k_repr}
q = {q_repr}
limit = {lim}

collections_map = {{
    "meshes": bpy.data.meshes,
    "materials": bpy.data.materials,
    "actions": bpy.data.actions,
    "armatures": bpy.data.armatures,
    "images": bpy.data.images,
    "node_groups": bpy.data.node_groups,
    "collections": bpy.data.collections,
    "lights": bpy.data.lights,
    "cameras": bpy.data.cameras,
    "worlds": bpy.data.worlds,
}}
if hasattr(bpy.data, "grease_pencils_v3"):
    collections_map["grease_pencils"] = bpy.data.grease_pencils_v3
elif hasattr(bpy.data, "grease_pencils"):
    collections_map["grease_pencils"] = bpy.data.grease_pencils

targets = collections_map if kind == "all" else ({{kind: collections_map[kind]}} if kind in collections_map else {{}})
if not targets:
    print("__BRIDGE_JSON__" + json.dumps({{"error": f"Unknown kind '{{kind}}'. Use 'all' or one of: {{list(collections_map.keys())}}"}}))
else:
    summary = {{}}
    for k, col in targets.items():
        items = []
        for db in col:
            if q and q not in db.name.lower():
                continue
            items.append({{"name": db.name, "users": db.users}})
        summary[k] = {{"count": len(items), "items": items[:limit]}}
    print("__BRIDGE_JSON__" + json.dumps({{"blender_version": ".".join(str(x) for x in bpy.app.version), "datablocks": summary}}))
"""
        return self._run_blender_json(code, timeout=30.0)

    def _inspect_blender_api(self, symbol: str = "", query: str = "") -> dict:
        sym_repr = repr((symbol or "").strip())
        q_repr = repr((query or "").strip().lower())
        code = f"""
import bpy, json, inspect

sym = {sym_repr}
q = {q_repr}
ver = ".".join(str(x) for x in bpy.app.version)

if sym:
    parts = sym.split(".")
    obj = bpy if parts[0] == "bpy" else getattr(bpy, parts[0], None)
    start = 1 if parts[0] == "bpy" else 0
    for p in parts[start:]:
        if obj is None:
            break
        obj = getattr(obj, p, None)
    if obj is None:
        print("__BRIDGE_JSON__" + json.dumps({{"blender_version": ver, "error": f"Symbol '{{sym}}' not found in Blender {{ver}}"}}))
    else:
        info = {{
            "blender_version": ver,
            "symbol": sym,
            "type": str(type(obj)),
            "doc": (inspect.getdoc(obj) or "")[:1200],
        }}
        rna = getattr(obj, "bl_rna", None)
        if rna is not None:
            props = []
            for prop in list(rna.properties)[:60]:
                props.append({{"id": prop.identifier, "type": prop.type, "desc": (prop.description or "")[:120]}})
            info["rna_properties"] = props
            funcs = [f.identifier for f in list(rna.functions)[:40]]
            if funcs:
                info["rna_functions"] = funcs
        else:
            attrs = [a for a in dir(obj) if not a.startswith("_")][:80]
            info["attributes"] = attrs
        print("__BRIDGE_JSON__" + json.dumps(info))
elif q:
    matched_types = [t for t in dir(bpy.types) if q in t.lower()][:40]
    matched_ops = []
    for cat in dir(bpy.ops):
        if cat.startswith("_"):
            continue
        try:
            sub = getattr(bpy.ops, cat)
            for op in dir(sub):
                if not op.startswith("_") and (q in op.lower() or q in f"{{cat}}.{{op}}".lower()):
                    matched_ops.append(f"bpy.ops.{{cat}}.{{op}}")
                    if len(matched_ops) >= 40:
                        break
        except Exception:
            pass
        if len(matched_ops) >= 40:
            break
    print("__BRIDGE_JSON__" + json.dumps({{"blender_version": ver, "query": q, "types": matched_types, "ops": matched_ops}}))
else:
    print("__BRIDGE_JSON__" + json.dumps({{"blender_version": ver, "hint": "Pass symbol (e.g. 'bpy.types.ShaderNodeMix' or 'bpy.ops.mesh.bevel') or query (e.g. 'solidify')."}}))
"""
        return self._run_blender_json(code, timeout=30.0)

    def _resolve_skills_dir(self) -> Path | None:
        cfg_dir = (self.config.get("skills_dir") or "").strip()
        exe_dir = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent
        candidates = []
        if cfg_dir:
            candidates.append(Path(cfg_dir))
        candidates.extend([
            exe_dir.parent / "geminiwork3d" / "skills",
            exe_dir / "skills",
            Path(r"C:\Users\Vicky\Desktop\projects\3D & Animation\geminiwork3d\skills"),
        ])
        for c in candidates:
            if c.is_dir():
                return c
        return None

    def _parse_skill_frontmatter(self, text: str) -> tuple[str, str]:
        name, desc = "", ""
        if text.startswith("---"):
            parts = text.split("---", 2)
            if len(parts) >= 3:
                for line in parts[1].splitlines():
                    if line.lower().startswith("name:"):
                        name = line.split(":", 1)[1].strip().strip('"\' ')
                    elif line.lower().startswith("description:"):
                        desc = line.split(":", 1)[1].strip().strip('"\' ')
        return name, desc

    def _list_skills(self, query: str = "") -> dict:
        sdir = self._resolve_skills_dir()
        if not sdir:
            return {"status": "error", "message": "Skills folder not found. Set 'skills_dir' in Settings."}
        q = (query or "").strip().lower()
        skills = []
        for child in sorted(sdir.iterdir()):
            if not child.is_dir():
                continue
            sm = child / "SKILL.md"
            if not sm.is_file():
                continue
            try:
                head = sm.read_text(encoding="utf-8", errors="replace")[:1200]
                sname, sdesc = self._parse_skill_frontmatter(head)
            except Exception:
                sname, sdesc = child.name, ""
            sname = sname or child.name
            hay = f"{child.name} {sname} {sdesc}".lower()
            if q and q not in hay:
                continue
            skills.append({"id": child.name, "name": sname, "description": sdesc[:220]})
        return {"status": "ok", "skills_dir": str(sdir), "count": len(skills), "skills": skills}

    def _read_skill(self, name: str, max_chars: int = 24000) -> dict:
        sdir = self._resolve_skills_dir()
        if not sdir:
            return {"status": "error", "message": "Skills folder not found."}
        req = (name or "").strip().lower()
        if not req:
            return {"status": "error", "message": "Skill name is required."}
        target_dir = None
        for child in sdir.iterdir():
            if child.is_dir() and (child.name.lower() == req or req in child.name.lower()):
                if (child / "SKILL.md").is_file():
                    target_dir = child
                    if child.name.lower() == req:
                        break
        if not target_dir:
            return {"status": "error", "message": f"Skill '{name}' not found in {sdir}"}
        sm = target_dir / "SKILL.md"
        content = sm.read_text(encoding="utf-8", errors="replace")
        lim = max(1000, min(60000, int(max_chars or 24000)))
        extra_files = [str(p.relative_to(target_dir)) for p in target_dir.rglob("*") if p.is_file() and p.name != "SKILL.md"][:30]
        return {
            "status": "ok",
            "skill": target_dir.name,
            "truncated": len(content) > lim,
            "extra_files": extra_files,
            "content": content[:lim],
        }

    # --- Hub / Module / Folder management ---

    def is_module_enabled(self, module_id: str) -> bool:
        mods = self.config.get("modules") or {}
        entry = mods.get(module_id)
        if isinstance(entry, dict):
            return bool(entry.get("enabled", True))
        meta = get_module_meta(module_id)
        return bool(meta["default_enabled"]) if meta else False

    def _require_module(self, module_id: str) -> dict | None:
        if not self.is_module_enabled(module_id):
            meta = get_module_meta(module_id)
            label = meta["name"] if meta else module_id
            return {
                "status": "error",
                "message": f"{label} module is disabled in Articulous Hub.",
            }
        return None

    def get_hub_state(self) -> dict:
        mods_cfg = self.config.get("modules") or default_modules_config()
        modules = []
        for meta in MODULE_REGISTRY:
            item = dict(meta)
            if meta["status"] == "available":
                item["enabled"] = self.is_module_enabled(meta["id"])
            else:
                item["enabled"] = False
            modules.append(item)
        folders = []
        for raw in self.config.get("folders") or []:
            f = normalize_folder_entry(raw)
            f["exists"] = Path(f["path"]).is_dir()
            folders.append(f)
        return {
            "ok": True,
            "modules": modules,
            "folders": folders,
            "enabled_tools_count": count_enabled_tools(mods_cfg),
        }

    def set_module_enabled(self, module_id: str, enabled: bool) -> dict:
        meta = get_module_meta(module_id)
        if not meta or meta["status"] != "available":
            return {"ok": False, "message": f"Module '{module_id}' is not available."}
        mods = dict(self.config.get("modules") or default_modules_config())
        mods[module_id] = {"enabled": bool(enabled)}
        self.config["modules"] = mods
        save_config(self.config)
        state = "enabled" if enabled else "disabled"
        self._log(f"Module '{meta['short_name']}' {state}.")
        return {
            "ok": True,
            "module_id": module_id,
            "enabled": bool(enabled),
            "hub": self.get_hub_state(),
            "message": f"{meta['short_name']} {state}.",
        }

    def pick_folder(self) -> dict:
        win = getattr(self, "_window", None)
        if win is None:
            return {"ok": False, "cancelled": True, "message": "Window unavailable for folder dialog."}
        try:
            dialog_type = getattr(webview, "FileDialog", None)
            folder_const = dialog_type.FOLDER if dialog_type is not None else getattr(webview, "FOLDER_DIALOG", 20)
            res = win.create_file_dialog(folder_const)
            if not res:
                return {"ok": False, "cancelled": True, "message": "Cancelled."}
            chosen = res[0] if isinstance(res, (list, tuple)) else str(res)
            return {"ok": True, "path": str(chosen)}
        except Exception as exc:
            self._log(f"Folder picker error: {exc}")
            return {"ok": False, "cancelled": False, "message": f"Folder picker failed: {exc}"}

    def add_folder(
        self,
        path: str,
        alias: str = "",
        allow_write: bool = False,
        allow_delete: bool = False,
    ) -> dict:
        raw_path = (path or "").strip()
        if not raw_path:
            return {"ok": False, "message": "Folder path is required."}
        p = Path(raw_path)
        if not p.exists() or not p.is_dir():
            return {"ok": False, "message": f"Directory not found: {raw_path}"}
        resolved = str(p.resolve())
        existing = [normalize_folder_entry(f) for f in (self.config.get("folders") or [])]
        for f in existing:
            try:
                if str(Path(f["path"]).resolve()).lower() == resolved.lower():
                    return {"ok": False, "message": f"Folder is already connected as '{f['alias']}'."}
            except Exception:
                pass
        base_alias = slugify_alias(alias or p.name or "folder")
        used = {f["alias"].lower() for f in existing}
        final_alias = base_alias
        n = 2
        while final_alias.lower() in used:
            final_alias = f"{base_alias}-{n}"
            n += 1
        entry = normalize_folder_entry(
            {
                "id": f"{final_alias}-{int(time.time() * 1000) % 100000}",
                "alias": final_alias,
                "path": resolved,
                "enabled": True,
                "allow_write": bool(allow_write),
                "allow_delete": bool(allow_delete),
            }
        )
        existing.append(entry)
        self.config["folders"] = existing
        save_config(self.config)
        self._log(f"Connected folder '{entry['alias']}' ({resolved}).")
        return {
            "ok": True,
            "folder": entry,
            "hub": self.get_hub_state(),
            "message": f"Connected '{entry['alias']}' (read-only).",
        }

    def update_folder(self, folder_id: str, patch: dict) -> dict:
        folders = [normalize_folder_entry(f) for f in (self.config.get("folders") or [])]
        target = None
        for f in folders:
            if f["id"] == folder_id:
                target = f
                break
        if target is None:
            return {"ok": False, "message": "Folder not found."}
        if isinstance(patch, dict):
            if "alias" in patch and str(patch["alias"]).strip():
                new_alias = slugify_alias(str(patch["alias"]))
                used = {f["alias"].lower() for f in folders if f["id"] != folder_id}
                if new_alias.lower() in used:
                    return {"ok": False, "message": f"Alias '{new_alias}' is already in use."}
                target["alias"] = new_alias
            if "enabled" in patch:
                target["enabled"] = bool(patch["enabled"])
            if "allow_write" in patch:
                target["allow_write"] = bool(patch["allow_write"])
            if "allow_delete" in patch:
                target["allow_delete"] = bool(patch["allow_delete"])
        self.config["folders"] = folders
        save_config(self.config)
        return {
            "ok": True,
            "folder": target,
            "hub": self.get_hub_state(),
            "message": f"Updated '{target['alias']}'.",
        }

    def remove_folder(self, folder_id: str) -> dict:
        folders = [normalize_folder_entry(f) for f in (self.config.get("folders") or [])]
        kept = [f for f in folders if f["id"] != folder_id]
        if len(kept) == len(folders):
            return {"ok": False, "message": "Folder not found."}
        removed = [f for f in folders if f["id"] == folder_id][0]
        self.config["folders"] = kept
        save_config(self.config)
        self._log(f"Disconnected folder '{removed['alias']}'.")
        return {
            "ok": True,
            "hub": self.get_hub_state(),
            "message": f"Disconnected '{removed['alias']}'.",
        }

    # --- JS API methods exposed to pywebview ---

    def get_initial_state(self) -> dict:
        ngrok_bin = find_ngrok_cross_platform(self.config.get("ngrok_path", ""))
        installs = detect_blender_installations(self.config.get("blender_exe", ""))
        return {
            "config": self.config,
            "version": APP_VERSION,
            "addon_version": ADDON_TARGET_VERSION,
            "platform": sys.platform,
            "ngrok_found": bool(ngrok_bin),
            "ngrok_bin": ngrok_bin or "",
            "blender_installs": installs,
            "hub": self.get_hub_state(),
            "running": self._running,
            "logs": list(self.logs),
        }

    def get_blender_installs(self) -> dict:
        installs = detect_blender_installations(self.config.get("blender_exe", ""))
        return {"ok": True, "installs": installs, "target_version": ADDON_TARGET_VERSION}

    def install_addon(self, auto_start: bool = True) -> dict:
        res = install_blender_addon(
            enable_autostart=bool(auto_start),
            blender_port=int(self.config.get("blender_port", 9876)),
            custom_blender_exe=self.config.get("blender_exe", ""),
            log_fn=self._log,
        )
        res["installs"] = detect_blender_installations(self.config.get("blender_exe", ""))
        return res

    def run_doctor(self) -> dict:
        self._log("Running Smart Doctor diagnostics...")
        res = run_smart_doctor(self)
        self._log(f"Smart Doctor completed: overall={res.get('overall')}")
        return res

    def run_doctor_fix(self, action: str) -> dict:
        return apply_doctor_fix(self, action)

    def check_ngrok_status(self) -> dict:
        ngrok_bin = find_ngrok_cross_platform(self.config.get("ngrok_path", ""))
        version = ""
        if ngrok_bin:
            try:
                out = subprocess.check_output(
                    [ngrok_bin, "version"],
                    creationflags=CREATE_NO_WINDOW,
                    stderr=subprocess.STDOUT,
                    timeout=5,
                ).decode("utf-8", errors="replace").strip()
                version = out
            except Exception:
                pass
        return {"found": bool(ngrok_bin), "path": ngrok_bin or "", "version": version}

    def install_ngrok(self) -> dict:
        custom_path = self.config.get("ngrok_path", "")
        existing = find_ngrok_cross_platform(custom_path)
        if existing:
            self._ngrok_dl_progress = {
                "active": False, "done": True, "ok": True,
                "phase": "Ready", "percent": 100.0,
                "downloaded_mb": 0.0, "total_mb": 0.0,
                "message": "ngrok is already installed.", "path": existing,
            }
            return {"ok": True, "already_installed": True, "message": "ngrok is already installed.", "path": existing}

        cur = getattr(self, "_ngrok_dl_progress", None)
        if cur and cur.get("active"):
            return {"ok": True, "started": True, "message": "Download already in progress."}

        self._ngrok_dl_progress = {
            "active": True, "done": False, "ok": False,
            "phase": "Starting download...", "percent": 1.0,
            "downloaded_mb": 0.0, "total_mb": 0.0,
            "message": "", "path": "",
        }

        def on_progress(phase: str, percent: float, dl_mb: float, total_mb: float):
            self._ngrok_dl_progress.update({
                "phase": phase,
                "percent": percent,
                "downloaded_mb": dl_mb,
                "total_mb": total_mb,
            })

        def worker():
            res = install_ngrok_zero_cli(
                custom_path=custom_path,
                log_fn=self._log,
                progress_cb=on_progress,
            )
            self._ngrok_dl_progress.update({
                "active": False,
                "done": True,
                "ok": bool(res.get("ok")),
                "percent": 100.0 if res.get("ok") else self._ngrok_dl_progress.get("percent", 0.0),
                "message": res.get("message", ""),
                "path": res.get("path", ""),
            })

        threading.Thread(target=worker, daemon=True).start()
        return {"ok": True, "started": True, "message": "Downloading ngrok..."}

    def get_ngrok_install_progress(self) -> dict:
        prog = getattr(self, "_ngrok_dl_progress", None)
        if not prog:
            return {
                "active": False, "done": False, "ok": False,
                "phase": "", "percent": 0.0,
                "downloaded_mb": 0.0, "total_mb": 0.0,
                "message": "", "path": "",
            }
        return dict(prog)

    def get_powershell_checks(self) -> dict:
        exe_dir = str(Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent)
        return {"ok": True, "checks": get_powershell_checks(self.config, exe_dir=exe_dir)}

    def submit_issue_report(self, message: str, images: list | None = None) -> dict:
        """Prepare an issue report email to vickyasadharan@gmail.com with up to 3 attached image previews (no links allowed)."""
        recipient = "vickyasadharan@gmail.com"
        body_text = (message or "").strip()
        if not body_text:
            return {"ok": False, "message": "Please describe what went wrong before sending."}
        # Strictly reject URLs / links
        if re.search(r"(https?://|www\.|[a-zA-Z0-9-]+\.(com|org|net|io|dev|gg|me|co|app|xyz)\b)", body_text, re.IGNORECASE):
            return {"ok": False, "message": "Links are not allowed in issue reports."}

        imgs = images or []
        if len(imgs) > 3:
            return {"ok": False, "message": "Maximum 3 images allowed."}

        saved_files: list[str] = []
        attach_dir = get_app_data_dir(APP_NAME) / "issue_attachments"
        if imgs:
            try:
                if attach_dir.exists():
                    shutil.rmtree(attach_dir, ignore_errors=True)
                attach_dir.mkdir(parents=True, exist_ok=True)
                for idx, item in enumerate(imgs, start=1):
                    data_url = str((item or {}).get("data_url") or "")
                    if not data_url.startswith("data:image/"):
                        continue
                    header, b64_part = data_url.split(",", 1) if "," in data_url else ("", "")
                    ext = "png"
                    if "jpeg" in header or "jpg" in header:
                        ext = "jpg"
                    elif "webp" in header:
                        ext = "webp"
                    raw = base64.b64decode(b64_part)
                    if len(raw) > 8 * 1024 * 1024:
                        return {"ok": False, "message": f"Image #{idx} exceeds 8 MB limit."}
                    out_file = attach_dir / f"issue_image_{idx}.{ext}"
                    out_file.write_bytes(raw)
                    saved_files.append(str(out_file))
            except Exception as exc:
                return {"ok": False, "message": f"Could not save images: {exc}"}

        # Include safe non-secret diagnostics summary
        st = self.get_live_status()
        diag_summary = (
            f"\n\n---\n"
            f"Articulous {APP_VERSION} ({sys.platform})\n"
            f"Blender socket: {'OK' if st.get('blender_ok') else 'Offline'}\n"
            f"Bridge core: {'OK' if st.get('bridge_ok') else 'Stopped'}\n"
            f"ngrok online: {'OK' if st.get('ngrok_ok') else 'Offline'}\n"
            f"Enabled tools: {st.get('tools_count', 0)}\n"
            f"Screenshots prepared: {len(saved_files)}\n"
        )
        full_body = body_text + diag_summary
        self.copy_to_clipboard(full_body)

        subject = f"Articulous {APP_VERSION} Issue Report"
        mailto_url = (
            f"mailto:{recipient}?subject={urllib.parse.quote(subject)}"
            f"&body={urllib.parse.quote(full_body)}"
        )
        try:
            webbrowser.open(mailto_url)
        except Exception as exc:
            return {"ok": False, "message": f"Could not open email app: {exc}"}

        # Open attachment folder so user can drag & drop the 1-3 images right into the email
        if saved_files:
            try:
                if sys.platform == "win32":
                    os.startfile(str(attach_dir))
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", str(attach_dir)])
                else:
                    subprocess.Popen(["xdg-open", str(attach_dir)])
            except Exception:
                pass
            return {
                "ok": True,
                "saved_count": len(saved_files),
                "message": f"Email opened to {recipient}. Drag the {len(saved_files)} image(s) from the opened folder into the email.",
            }
        return {
            "ok": True,
            "saved_count": 0,
            "message": f"Email opened to {recipient} (report also copied to clipboard).",
        }

    def update_ngrok(self) -> dict:
        ngrok_bin = find_ngrok_cross_platform(self.config.get("ngrok_path", ""))
        if not ngrok_bin:
            return {"ok": False, "message": "ngrok not found on this device."}
        self._log("Updating ngrok agent...")
        try:
            proc = subprocess.run(
                [ngrok_bin, "update"],
                creationflags=CREATE_NO_WINDOW,
                capture_output=True,
                text=True,
                timeout=60,
            )
            out = (proc.stdout or proc.stderr or "Done").strip().splitlines()
            msg = out[-1] if out else "ngrok is up to date."
            self._log(f"ngrok update: {msg}")
            return {"ok": proc.returncode == 0, "message": msg}
        except Exception as exc:
            return {"ok": False, "message": str(exc)}

    def save_settings(self, payload: dict) -> dict:
        token = (payload.get("authtoken") or "").strip()
        domain = sanitize_domain(payload.get("domain") or "")
        blender_host = (payload.get("blender_host") or "127.0.0.1").strip() or "127.0.0.1"
        try:
            blender_port = int(payload.get("blender_port", 9876))
            bridge_port = int(payload.get("bridge_port", 8000))
            obs_port = int(payload.get("obs_port", self.config.get("obs_port", 4455)))
        except ValueError:
            return {"ok": False, "message": "Ports must be valid numbers."}
        obs_password = str(payload.get("obs_password", self.config.get("obs_password", "")))
        ngrok_path = (payload.get("ngrok_path") or "").strip()
        blender_exe = (payload.get("blender_exe") or self.config.get("blender_exe", "")).strip()
        skills_dir = (payload.get("skills_dir") or self.config.get("skills_dir", "")).strip()

        if not domain:
            return {"ok": False, "message": "Enter your static ngrok domain (e.g. your-name.ngrok-free.dev)."}

        ngrok_bin = find_ngrok_cross_platform(ngrok_path)
        if token and ngrok_bin:
            try:
                proc = subprocess.run(
                    [ngrok_bin, "config", "add-authtoken", token],
                    creationflags=CREATE_NO_WINDOW,
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                if proc.returncode == 0:
                    self._log("Saved ngrok authtoken.")
                else:
                    err = (proc.stderr or proc.stdout or "").strip()
                    self._log(f"Authtoken warning: {err}")
                    return {"ok": False, "message": f"ngrok rejected authtoken: {err}"}
            except Exception as exc:
                return {"ok": False, "message": f"Failed to set authtoken: {exc}"}

        was_running = self._running
        if was_running:
            self.stop_bridge()

        self.config.update(
            {
                "authtoken": token,
                "domain": domain,
                "blender_host": blender_host,
                "blender_port": blender_port,
                "bridge_port": bridge_port,
                "obs_port": obs_port,
                "obs_password": obs_password,
                "ngrok_path": ngrok_path,
                "blender_exe": blender_exe,
                "skills_dir": skills_dir,
                "setup_complete": True,
                "dev_mode": bool(payload.get("dev_mode", self.config.get("dev_mode", False))),
                "theme": "frost",
            }
        )
        save_config(self.config)
        self._log(f"Saved local config for {domain}.")

        if was_running:
            self.start_bridge()

        return {"ok": True, "config": self.config}

    def set_dev_mode(self, enabled: bool) -> dict:
        self.config["dev_mode"] = bool(enabled)
        save_config(self.config)
        self._log(f"Dev Mode {'enabled' if enabled else 'disabled'}.")
        return {"ok": True, "dev_mode": self.config["dev_mode"], "config": self.config}

    def test_mcp_endpoint(self) -> dict:
        domain = sanitize_domain(self.config.get("domain", ""))
        bridge_port = int(self.config.get("bridge_port", 8000))
        ngrok_ok, _ = check_ngrok_online()
        scheme = "https" if (domain and ngrok_ok) else "http"
        netloc = domain if (domain and ngrok_ok) else f"127.0.0.1:{bridge_port}"
        target_url = urllib.parse.urlunparse((scheme, netloc, "/mcp", "", "", ""))
        payload = json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-03-26",
                "capabilities": {},
                "clientInfo": {"name": "ArticulousTest", "version": "2.0.0"},
            },
        }).encode("utf-8")
        req = urllib.request.Request(
            target_url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "ngrok-skip-browser-warning": "true",
            },
            method="POST",
        )
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=6) as resp:
                ms = int((time.perf_counter() - t0) * 1000)
                if resp.status == 200:
                    self._log(f"MCP handshake OK ({ms}ms) -> {target_url}")
                    return {"ok": True, "message": f"MCP handshake OK ({ms}ms)", "url": target_url, "latency_ms": ms}
                return {"ok": False, "message": f"HTTP {resp.status} from endpoint", "url": target_url}
        except Exception as exc:
            self._log(f"MCP test failed ({target_url}): {exc}")
            return {"ok": False, "message": "Endpoint unreachable — connect bridge or check Doctor.", "detail": str(exc)}

    def reset_setup(self) -> dict:
        if self._running:
            self.stop_bridge()
        self.config = dict(DEFAULT_CONFIG)
        save_config(self.config)
        self._log("Local configuration reset.")
        return {"ok": True, "config": self.config}

    def open_url(self, url: str) -> dict:
        webbrowser.open(url)
        return {"ok": True}

    def copy_to_clipboard(self, text: str) -> dict:
        value = str(text or "")
        if not value:
            return {"ok": False, "message": "Nothing to copy."}
        try:
            if sys.platform == "win32":
                import ctypes
                from ctypes import wintypes

                CF_UNICODETEXT = 13
                GMEM_MOVEABLE = 0x0002

                user32 = ctypes.windll.user32
                kernel32 = ctypes.windll.kernel32
                user32.OpenClipboard.argtypes = [wintypes.HWND]
                user32.OpenClipboard.restype = wintypes.BOOL
                user32.EmptyClipboard.restype = wintypes.BOOL
                user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
                user32.SetClipboardData.restype = wintypes.HANDLE
                user32.CloseClipboard.restype = wintypes.BOOL
                kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
                kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
                kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
                kernel32.GlobalLock.restype = wintypes.LPVOID
                kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
                kernel32.GlobalUnlock.restype = wintypes.BOOL

                data = (value + "\0").encode("utf-16-le")
                opened = False
                for _ in range(5):
                    if user32.OpenClipboard(None):
                        opened = True
                        break
                    time.sleep(0.03)
                if not opened:
                    raise OSError("Clipboard is busy.")
                try:
                    user32.EmptyClipboard()
                    h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
                    if not h_mem:
                        raise MemoryError("GlobalAlloc failed.")
                    ptr = kernel32.GlobalLock(h_mem)
                    if not ptr:
                        raise MemoryError("GlobalLock failed.")
                    try:
                        ctypes.memmove(ptr, data, len(data))
                    finally:
                        kernel32.GlobalUnlock(h_mem)
                    if not user32.SetClipboardData(CF_UNICODETEXT, h_mem):
                        raise OSError("SetClipboardData failed.")
                finally:
                    user32.CloseClipboard()
                return {"ok": True}
            elif sys.platform == "darwin":
                subprocess.run(["pbcopy"], input=value.encode("utf-8"), check=True, timeout=5)
                return {"ok": True}
            else:
                for cmd in (["wl-copy"], ["xclip", "-selection", "clipboard"], ["xsel", "--clipboard", "--input"]):
                    if shutil.which(cmd[0]):
                        subprocess.run(cmd, input=value.encode("utf-8"), check=True, timeout=5)
                        return {"ok": True}
                return {"ok": False, "message": "No clipboard tool found."}
        except Exception as exc:
            self._log(f"Clipboard copy failed: {exc}")
            return {"ok": False, "message": f"Copy failed: {exc}"}

    def _build_mcp_server(self) -> FastMCP:
        mcp = FastMCP("Articulous")
        controller = self

        @mcp.resource(LOOK_MCP_APP_URI, mime_type=UI_MIME_TYPE)
        def look_viewer_app() -> str:
            """Interactive SEP-1865 MCP App viewport viewer for Articulous `look`."""
            return LOOK_MCP_APP_HTML

        @mcp.tool()
        def get_scene_info(
            query: str = "",
            root: str = "",
            include_health: bool = True,
            limit: int = 40,
        ) -> dict:
            """Get structured facts about the open Blender scene: render/timeline settings, filtered objects with world bounds/materials/modifiers, and mesh/rig health diagnostics."""
            if (gate := controller._require_module("blender")):
                return gate
            controller._record_call(f"get_scene_info(query={query or 'all'}, health={include_health})")
            return controller._inspect_scene_detailed(
                query=query, root=root, include_health=include_health, limit=limit
            )

        @mcp.tool()
        def get_object_info(object_name: str) -> dict:
            """Inspect a single Blender object in detail: world bbox, transforms, modifiers, materials, vertex groups, shape keys, constraints, and armature bones."""
            if (gate := controller._require_module("blender")):
                return gate
            controller._record_call(f"get_object_info({object_name})")
            return controller._inspect_object(object_name)

        @mcp.tool()
        def get_node_tree(name: str, context: str = "material") -> dict:
            """Read a Blender node tree (context='material', 'world', or 'geometry') including nodes, color ramps, colors, and links."""
            if (gate := controller._require_module("blender")):
                return gate
            controller._record_call(f"get_node_tree({name}, {context})")
            return controller._inspect_node_tree(name, context=context)

        @mcp.tool()
        def execute_code(code: str) -> dict:
            """Execute Python (bpy) code inside the open Blender session."""
            if (gate := controller._require_module("blender")):
                return gate
            controller._record_call("execute_code(...)")
            return controller._send_to_blender("execute_code", {"code": code})

        @mcp.tool(app=AppConfig(resource_uri=LOOK_MCP_APP_URI))
        def look(
            mode: str = "quad",
            shading: str = "rendered",
            target: str = "",
            resolution: int = 512,
            frame: int | None = None,
            frames: list[int] | None = None,
            frame_count: int = 4,
            view: str = "camera",
            return_base64: bool = False,
        ) -> list:
            """Capture a live visual image from the open Blender scene (returns native MCP ImageContent, interactive MCP App UI, saved file metadata, and optional compact base64 for cloud-only hosts).
            - mode: 'quad' (default 2x2 turnaround), 'orbit' (2x2 wide environment), 'camera' (active camera), or 'frames' (2-12 animation strip).
            - shading: 'rendered' (default, active engine), 'solid' (fast Workbench studio clay), or 'wireframe' (viewport wireframe / X-ray).
            - target: optional object name (or substring) to auto-frame.
            - resolution: per-panel resolution in pixels (256-1024, default 512).
            - frame: optional single timeline frame to inspect.
            - frames: optional explicit list of 2-12 frame numbers (for mode='frames').
            - frame_count: number of evenly spaced frames to sample across the timeline (2-12, default 4, for mode='frames').
            - view: for mode='frames': 'camera' (default), 'front', 'three_quarter', 'right', 'left', 'back', or 'top'.
            - return_base64: set True on cloud-only MCP hosts that strip ImageContent to also include a compact JPEG base64 string in the JSON metadata.
            """
            if (gate := controller._require_module("blender")):
                return [TextContent(type="text", text=json.dumps(gate))]
            controller._record_call(
                f"look(mode={mode}, shading={shading}, target={target or 'all'}, res={resolution})"
            )
            img_bytes, look_info = controller._capture_look_image(
                mode=mode,
                shading=shading,
                target=target,
                resolution=resolution,
                frame=frame,
                frames=frames,
                frame_count=frame_count,
                view=view,
            )
            sdir = controller._resolve_skills_dir()
            out_dir = (sdir.parent / "_bridge_look") if sdir else (Path(tempfile.gettempdir()) / "blender_bridge_look")
            out_dir.mkdir(parents=True, exist_ok=True)
            latest_path = out_dir / "look_latest.jpg"
            latest_path.write_bytes(img_bytes)

            look_info["saved_path"] = str(latest_path)
            look_info["jpeg_bytes"] = img_bytes
            controller._last_look_info = look_info

            meta = {
                "status": "ok",
                "blend_file": look_info["blend_file"],
                "timestamp": look_info["timestamp"],
                "mode": look_info["mode"],
                "shading": look_info["shading"],
                "target": look_info["target"],
                "resolution": look_info["resolution"],
                "bytes": len(img_bytes),
                "saved_path": str(latest_path),
            }
            if return_base64:
                b64, cw, ch = controller._encode_compact_jpeg_b64(img_bytes, max_dim=768, quality=80)
                meta["image_b64"] = b64
                meta["image_mime"] = "image/jpeg"
                meta["image_size"] = [cw, ch]

            return [
                MCPImage(data=img_bytes, format="jpeg").to_image_content(),
                TextContent(type="text", text=json.dumps(meta)),
            ]

        @mcp.tool(app=AppConfig(visibility=["app"]))
        def pick_object_at(x: float, y: float) -> dict:
            """App-only raycast tool invoked by the interactive `look` MCP App when the user clicks an object in the viewport."""
            if (gate := controller._require_module("blender")):
                return gate
            controller._record_call(f"pick_object_at(x={x:.3f}, y={y:.3f})")
            return controller._pick_object_at(x, y)

        @mcp.tool()
        def get_render_base64(max_dim: int = 768, quality: int = 80) -> dict:
            """Return the latest `look` render as a compact JPEG base64 string (for cloud-only MCP hosts that strip ImageContent so the assistant can decode to /tmp/look.jpg and inspect real pixels)."""
            if (gate := controller._require_module("blender")):
                return gate
            controller._record_call(f"get_render_base64(max_dim={max_dim})")
            info = controller._last_look_info
            raw_bytes = info.get("jpeg_bytes")
            if not raw_bytes:
                saved = info.get("saved_path")
                if saved and Path(saved).is_file():
                    raw_bytes = Path(saved).read_bytes()
            if not raw_bytes:
                return {"status": "error", "message": "No render captured yet. Call `look` first."}
            b64, cw, ch = controller._encode_compact_jpeg_b64(raw_bytes, max_dim=max_dim, quality=quality)
            return {
                "status": "ok",
                "blend_file": info.get("blend_file", "Untitled.blend"),
                "timestamp": info.get("timestamp", ""),
                "mode": info.get("mode", "quad"),
                "shading": info.get("shading", "rendered"),
                "mime_type": "image/jpeg",
                "size": [cw, ch],
                "base64_jpeg": b64,
            }

        @mcp.tool()
        def search_polyhaven_assets(
            asset_type: str = "all",
            categories: str = "",
            query: str = "",
            limit: int = 15,
        ) -> dict:
            """Search free CC0 Poly Haven assets (asset_type: 'all', 'hdris', 'textures', or 'models') by keyword/category."""
            if (gate := controller._require_module("blender")):
                return gate
            controller._record_call(f"search_polyhaven({asset_type}, q={query})")
            return controller._search_polyhaven(
                asset_type=asset_type, categories=categories, query=query, limit=limit
            )

        @mcp.tool()
        def import_polyhaven_asset(
            asset_id: str,
            asset_type: str = "hdris",
            resolution: str = "1k",
            target_object: str = "",
        ) -> dict:
            """Download and import a free CC0 Poly Haven asset ('hdris', 'textures', or 'models') directly into the open Blender scene."""
            if (gate := controller._require_module("blender")):
                return gate
            controller._record_call(f"import_polyhaven({asset_id}, {asset_type}, {resolution})")
            return controller._import_polyhaven(
                asset_id=asset_id, asset_type=asset_type, resolution=resolution, target_object=target_object
            )

        @mcp.tool()
        def list_datablocks(kind: str = "all", query: str = "", limit: int = 60) -> dict:
            """List datablocks in the open Blender file (meshes, materials, actions, armatures, images, node_groups, collections, lights, cameras, worlds, grease_pencils)."""
            if (gate := controller._require_module("blender")):
                return gate
            controller._record_call(f"list_datablocks({kind}, q={query})")
            return controller._list_datablocks(kind=kind, query=query, limit=limit)

        @mcp.tool()
        def inspect_blender_api(symbol: str = "", query: str = "") -> dict:
            """Inspect live Blender 4.x/5.x Python/RNA API docs directly inside the running Blender session (pass symbol like 'bpy.types.ShaderNodeMix' or search query like 'solidify')."""
            if (gate := controller._require_module("blender")):
                return gate
            controller._record_call(f"inspect_blender_api({symbol or query})")
            return controller._inspect_blender_api(symbol=symbol, query=query)

        @mcp.tool()
        def list_skills(query: str = "") -> dict:
            """List all local Blender 5.2/5.3, 3D engine, and LAST STOP pipeline skills available in the local skills hub."""
            if (gate := controller._require_module("blender")):
                return gate
            controller._record_call(f"list_skills(q={query})")
            return controller._list_skills(query=query)

        @mcp.tool()
        def read_skill(name: str, max_chars: int = 24000) -> dict:
            """Read the full SKILL.md instructions for a local Blender or pipeline skill (e.g. 'blender-clothing', 'blender-hair-grooming', 'last-stop-movie-pipeline')."""
            if (gate := controller._require_module("blender")):
                return gate
            controller._record_call(f"read_skill({name})")
            return controller._read_skill(name=name, max_chars=max_chars)

        # Scoped Local Folders MCP module (11 tools)
        register_folder_tools(mcp, controller)

        # DaVinci Resolve MCP module (7 tools)
        register_davinci_tools(mcp, controller)

        # OBS Studio WebSocket v5 MCP module (7 tools)
        register_obs_tools(mcp, controller)

        # Adobe After Effects & Photoshop ExtendScript MCP module (5 tools)
        register_adobe_tools(mcp, controller)

        return mcp

    def start_bridge(self) -> dict:
        if self._running:
            return {"ok": True, "message": "Already running."}

        domain = sanitize_domain(self.config.get("domain", ""))
        bridge_port = int(self.config.get("bridge_port", 8000))
        ngrok_bin = find_ngrok_cross_platform(self.config.get("ngrok_path", ""))

        if not domain:
            return {"ok": False, "message": "Set your ngrok domain in Settings first."}
        if not ngrok_bin:
            return {"ok": False, "message": "ngrok not found. Install it in Setup Guide or Smart Doctor."}
        if check_tcp("127.0.0.1", bridge_port, timeout=0.25):
            return {"ok": False, "message": f"Port {bridge_port} is busy. Open Smart Doctor to free it."}

        token = (self.config.get("authtoken") or "").strip()
        if token:
            try:
                subprocess.run(
                    [ngrok_bin, "config", "add-authtoken", token],
                    creationflags=CREATE_NO_WINDOW,
                    capture_output=True,
                    timeout=10,
                )
            except Exception:
                pass

        try:
            mcp = self._build_mcp_server()
            app = mcp.http_app(
                path="/mcp",
                stateless_http=True,
                transport="http",
                allowed_hosts=["127.0.0.1:*", "localhost:*", domain],
            )
            uv_cfg = uvicorn.Config(
                app,
                host="127.0.0.1",
                port=bridge_port,
                log_level="warning",
                access_log=False,
            )
            server = uvicorn.Server(uv_cfg)
            server.install_signal_handlers = lambda: None
            self._uvicorn_server = server

            def run_server():
                try:
                    server.run()
                except Exception as exc:
                    self._log(f"Bridge error: {exc}")

            t = threading.Thread(target=run_server, daemon=True)
            t.start()
            self._bridge_thread = t
            self._log(f"MCP HTTP bridge active on 127.0.0.1:{bridge_port}/mcp (MCP Apps enabled)")
        except Exception as exc:
            self._log(f"Failed to start MCP bridge: {exc}")
            return {"ok": False, "message": f"Bridge failed: {exc}"}

        for _ in range(15):
            if check_tcp("127.0.0.1", bridge_port, timeout=0.2):
                break
            time.sleep(0.15)

        try:
            cmd = [
                ngrok_bin,
                "http",
                f"--url={domain}",
                f"--host-header=127.0.0.1:{bridge_port}",
                str(bridge_port),
            ]
            self._ngrok_proc = subprocess.Popen(
                cmd,
                creationflags=CREATE_NO_WINDOW,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            self._log(f"HTTPS tunnel launching for {domain}")

            def watch_ngrok():
                proc = self._ngrok_proc
                if not proc or not proc.stdout:
                    return
                for line in proc.stdout:
                    clean = line.strip()
                    if clean and ("ERR_NGROK" in clean or "ERROR" in clean.upper()):
                        self._log(f"ngrok: {clean[:180]}")

            threading.Thread(target=watch_ngrok, daemon=True).start()
        except Exception as exc:
            self.stop_bridge()
            self._log(f"Failed to launch ngrok: {exc}")
            return {"ok": False, "message": f"ngrok launch failed: {exc}"}

        self._running = True
        return {"ok": True, "message": "Bridge & HTTPS tunnel live."}

    def stop_bridge(self) -> dict:
        if self._ngrok_proc is not None:
            try:
                self._ngrok_proc.terminate()
                self._ngrok_proc.wait(timeout=3)
            except Exception:
                try:
                    self._ngrok_proc.kill()
                except Exception:
                    pass
            self._ngrok_proc = None
            self._log("HTTPS tunnel stopped.")

        if self._uvicorn_server is not None:
            try:
                self._uvicorn_server.should_exit = True
            except Exception:
                pass
            self._uvicorn_server = None
            self._log("Local MCP bridge stopped.")

        self._running = False
        return {"ok": True}

    def get_live_status(self) -> dict:
        b_host = self.config.get("blender_host", "127.0.0.1")
        b_port = int(self.config.get("blender_port", 9876))
        br_port = int(self.config.get("bridge_port", 8000))

        blender_ok = check_tcp(b_host, b_port)
        bridge_ok = check_tcp("127.0.0.1", br_port)
        ngrok_ok, public_url = check_ngrok_online()

        now = time.time()
        if blender_ok:
            if now - self._blender_meta.get("ts", 0.0) > 4.0:
                resp = self._send_to_blender("ping", {}, timeout=0.45)
                if resp.get("status") == "success" and isinstance(resp.get("result"), dict):
                    r = resp["result"]
                    self._blender_meta = {
                        "filename": r.get("filename") or "Untitled.blend",
                        "scene": r.get("scene") or "Scene",
                        "ts": now,
                    }
                else:
                    self._blender_meta["ts"] = now
        else:
            self._blender_meta = {"filename": "", "scene": "", "ts": 0.0}

        ngrok_exited = False
        if self._running and self._ngrok_proc is not None and self._ngrok_proc.poll() is not None:
            ngrok_exited = True

        return {
            "running": self._running,
            "blender_ok": blender_ok,
            "blender_port": b_port,
            "bridge_ok": bridge_ok,
            "bridge_port": br_port,
            "ngrok_ok": ngrok_ok,
            "public_url": public_url,
            "ngrok_exited": ngrok_exited,
            "blend_file": self._blender_meta.get("filename", ""),
            "active_scene": self._blender_meta.get("scene", ""),
            "call_count": self._call_count,
            "tools_count": count_enabled_tools(self.config.get("modules")),
            "folders_count": sum(1 for f in (self.config.get("folders") or []) if f.get("enabled", True)),
            "blender_enabled": self.is_module_enabled("blender"),
            "folders_enabled": self.is_module_enabled("folders"),
            "dev_mode": bool(self.config.get("dev_mode", False)),
            "logs": list(self.logs[-40:]),
        }


from articulous_ui import HTML_UI


def main():
    controller = BridgeController()
    window = webview.create_window(
        APP_TITLE,
        html=HTML_UI,
        js_api=controller,
        width=470,
        height=640,
        min_size=(430, 560),
        resizable=True,
    )
    controller._window = window

    def on_closing():
        controller.stop_bridge()

    window.events.closing += on_closing
    if sys.platform == "win32":
        webview.start(gui="edgechromium")
    else:
        webview.start()


if __name__ == "__main__":
    main()
