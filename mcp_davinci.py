"""DaVinci Resolve MCP connector module using the official local Scripting API."""

from __future__ import annotations

import base64
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any

from fastmcp.utilities.types import Image as MCPImage
from mcp.types import TextContent


def _find_resolve_modules_dir() -> Path | None:
    env_api = os.environ.get("RESOLVE_SCRIPT_API", "").strip()
    candidates: list[Path] = []
    if env_api:
        candidates.append(Path(env_api) / "Modules")
    if sys.platform == "win32":
        prog_data = os.environ.get("PROGRAMDATA", r"C:\ProgramData")
        candidates.append(Path(prog_data) / "Blackmagic Design" / "DaVinci Resolve" / "Support" / "Developer" / "Scripting" / "Modules")
    elif sys.platform == "darwin":
        candidates.append(Path("/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting/Modules"))
    else:
        candidates.append(Path("/opt/resolve/Developer/Scripting/Modules"))
    for p in candidates:
        if p.is_dir():
            return p
    return None


def _connect_resolve() -> tuple[Any | None, dict | None]:
    """Return (resolve_obj, error_dict) using local DaVinciResolveScript."""
    mod_dir = _find_resolve_modules_dir()
    if mod_dir is None:
        return None, {
            "status": "error",
            "message": "DaVinci Resolve Scripting API folder not found. Install DaVinci Resolve and ensure scripting support is present.",
        }
    mod_str = str(mod_dir)
    if mod_str not in sys.path:
        sys.path.insert(0, mod_str)
    try:
        import DaVinciResolveScript as dvr  # type: ignore
    except Exception as exc:
        return None, {
            "status": "error",
            "message": f"Could not load DaVinciResolveScript: {exc}. Enable External scripting (Local) in Resolve Preferences.",
        }
    try:
        resolve = dvr.scriptapp("Resolve")
    except Exception as exc:
        return None, {
            "status": "error",
            "message": f"Failed connecting to DaVinci Resolve: {exc}",
        }
    if resolve is None:
        return None, {
            "status": "error",
            "message": "DaVinci Resolve is not running or External Scripting is disabled (Preferences > System > General > External scripting using: Local).",
        }
    return resolve, None


def _get_project(resolve: Any) -> tuple[Any | None, dict | None]:
    pm = resolve.GetProjectManager()
    if pm is None:
        return None, {"status": "error", "message": "Could not access Resolve ProjectManager."}
    proj = pm.GetCurrentProject()
    if proj is None:
        return None, {"status": "error", "message": "No DaVinci Resolve project is currently open."}
    return proj, None


def register_davinci_tools(mcp: Any, controller: Any) -> None:
    """Register all 7 DaVinci Resolve MCP tools."""

    @mcp.tool()
    def resolve_status() -> dict:
        """Check connection to a running DaVinci Resolve session (version, page, project, active timeline)."""
        if (gate := controller._require_module("davinci_resolve")):
            return gate
        controller._record_call("resolve_status()")
        resolve, err = _connect_resolve()
        if err:
            return err
        proj, _ = _get_project(resolve)
        tl = proj.GetCurrentTimeline() if proj else None
        return {
            "status": "ok",
            "version": resolve.GetVersionString(),
            "current_page": resolve.GetCurrentPage(),
            "project": proj.GetName() if proj else "",
            "timeline": tl.GetName() if tl else "",
        }

    @mcp.tool()
    def resolve_get_project_info() -> dict:
        """Inspect the open DaVinci Resolve project settings, resolution, FPS, and timeline count."""
        if (gate := controller._require_module("davinci_resolve")):
            return gate
        controller._record_call("resolve_get_project_info()")
        resolve, err = _connect_resolve()
        if err:
            return err
        proj, perr = _get_project(resolve)
        if perr:
            return perr
        tl_count = proj.GetTimelineCount() or 0
        timelines = []
        for idx in range(1, tl_count + 1):
            t = proj.GetTimelineByIndex(idx)
            if t:
                timelines.append(t.GetName())
        return {
            "status": "ok",
            "project": proj.GetName(),
            "resolution": f"{proj.GetSetting('timelineResolutionWidth')}x{proj.GetSetting('timelineResolutionHeight')}",
            "frame_rate": proj.GetSetting("timelineFrameRate"),
            "current_timeline": proj.GetCurrentTimeline().GetName() if proj.GetCurrentTimeline() else "",
            "timeline_count": tl_count,
            "timelines": timelines,
        }

    @mcp.tool()
    def resolve_list_timelines() -> dict:
        """List all timelines in the open DaVinci Resolve project with track counts."""
        if (gate := controller._require_module("davinci_resolve")):
            return gate
        controller._record_call("resolve_list_timelines()")
        resolve, err = _connect_resolve()
        if err:
            return err
        proj, perr = _get_project(resolve)
        if perr:
            return perr
        cur = proj.GetCurrentTimeline()
        cur_name = cur.GetName() if cur else ""
        items = []
        for idx in range(1, (proj.GetTimelineCount() or 0) + 1):
            t = proj.GetTimelineByIndex(idx)
            if not t:
                continue
            name = t.GetName()
            items.append(
                {
                    "index": idx,
                    "name": name,
                    "active": name == cur_name,
                    "video_tracks": t.GetTrackCount("video"),
                    "audio_tracks": t.GetTrackCount("audio"),
                    "subtitle_tracks": t.GetTrackCount("subtitle"),
                    "start_frame": t.GetStartFrame(),
                    "end_frame": t.GetEndFrame(),
                }
            )
        return {"status": "ok", "count": len(items), "timelines": items}

    @mcp.tool()
    def resolve_switch_timeline(name: str) -> dict:
        """Switch the active DaVinci Resolve timeline by exact name."""
        if (gate := controller._require_module("davinci_resolve")):
            return gate
        controller._record_call(f"resolve_switch_timeline({name})")
        resolve, err = _connect_resolve()
        if err:
            return err
        proj, perr = _get_project(resolve)
        if perr:
            return perr
        for idx in range(1, (proj.GetTimelineCount() or 0) + 1):
            t = proj.GetTimelineByIndex(idx)
            if t and t.GetName() == name:
                ok = bool(proj.SetCurrentTimeline(t))
                return {"status": "ok" if ok else "error", "timeline": name}
        return {"status": "error", "message": f"Timeline not found: {name}"}

    @mcp.tool()
    def resolve_list_media(folder_name: str = "") -> dict:
        """List clips in the DaVinci Resolve Media Pool (optionally matching a subfolder/bin name)."""
        if (gate := controller._require_module("davinci_resolve")):
            return gate
        controller._record_call(f"resolve_list_media({folder_name or 'root'})")
        resolve, err = _connect_resolve()
        if err:
            return err
        proj, perr = _get_project(resolve)
        if perr:
            return perr
        mp = proj.GetMediaPool()
        root = mp.GetRootFolder() if mp else None
        if root is None:
            return {"status": "error", "message": "Could not access Media Pool root folder."}
        target = root
        if folder_name.strip():
            def find_sub(folder: Any) -> Any | None:
                if folder.GetName().lower() == folder_name.strip().lower():
                    return folder
                for sub in folder.GetSubFolderList() or []:
                    hit = find_sub(sub)
                    if hit:
                        return hit
                return None
            found = find_sub(root)
            if found is None:
                return {"status": "error", "message": f"Media Pool folder not found: {folder_name}"}
            target = found
        clips = []
        for c in target.GetClipList() or []:
            props = c.GetClipProperty() or {}
            clips.append(
                {
                    "name": c.GetName(),
                    "duration": props.get("Duration", ""),
                    "fps": props.get("FPS", ""),
                    "resolution": props.get("Resolution", ""),
                    "type": props.get("Type", ""),
                }
            )
        subfolders = [sf.GetName() for sf in (target.GetSubFolderList() or [])]
        return {"status": "ok", "folder": target.GetName(), "subfolders": subfolders, "count": len(clips), "clips": clips}

    @mcp.tool()
    def resolve_add_render_job(target_dir: str = "", custom_name: str = "", preset: str = "") -> dict:
        """Add the active DaVinci Resolve timeline to the Deliver render queue."""
        if (gate := controller._require_module("davinci_resolve")):
            return gate
        controller._record_call(f"resolve_add_render_job({custom_name or 'active'})")
        resolve, err = _connect_resolve()
        if err:
            return err
        proj, perr = _get_project(resolve)
        if perr:
            return perr
        if preset.strip():
            proj.LoadRenderPreset(preset.strip())
        settings: dict[str, Any] = {}
        if target_dir.strip():
            settings["TargetDir"] = target_dir.strip()
        if custom_name.strip():
            settings["CustomName"] = custom_name.strip()
        if settings:
            proj.SetRenderSettings(settings)
        job_id = proj.AddRenderJob()
        if not job_id:
            return {"status": "error", "message": "Failed to add render job. Check TargetDir and active timeline."}
        return {"status": "ok", "job_id": job_id}

    @mcp.tool()
    def resolve_execute_python(code: str) -> dict:
        """Execute Python code against the live DaVinci Resolve objects (`resolve`, `project`, `media_pool`, `timeline`)."""
        if (gate := controller._require_module("davinci_resolve")):
            return gate
        controller._record_call("resolve_execute_python(...)")
        resolve, err = _connect_resolve()
        if err:
            return err
        proj, _ = _get_project(resolve)
        mp = proj.GetMediaPool() if proj else None
        tl = proj.GetCurrentTimeline() if proj else None
        ns: dict[str, Any] = {
            "resolve": resolve,
            "project": proj,
            "media_pool": mp,
            "timeline": tl,
            "result": None,
        }
        try:
            exec(code, ns)
            return {"status": "ok", "result": ns.get("result")}
        except Exception as exc:
            return {"status": "error", "message": f"Resolve script error: {exc}"}

    @mcp.tool()
    def resolve_look(max_dim: int = 1024, quality: int = 82, return_base64: bool = False) -> list:
        """Capture the current DaVinci Resolve viewer frame as an image (returns native MCP ImageContent + metadata; optional base64).
        Tip: Assigning a project folder in Articulous Hub is recommended to keep exported frames, scripts, and briefs organized."""
        if (gate := controller._require_module("davinci_resolve")):
            return [TextContent(type="text", text=json.dumps(gate))]
        controller._record_call("resolve_look()")
        resolve, err = _connect_resolve()
        if err:
            return [TextContent(type="text", text=json.dumps(err))]
        proj, perr = _get_project(resolve)
        if perr:
            return [TextContent(type="text", text=json.dumps(perr))]
        tl = proj.GetCurrentTimeline()
        fd, tmp_path = tempfile.mkstemp(prefix="articulous_resolve_", suffix=".png")
        os.close(fd)
        Path(tmp_path).unlink(missing_ok=True)
        try:
            ok = bool(proj.ExportCurrentFrameAsStill(tmp_path))
            out_file = Path(tmp_path)
            if not ok or not out_file.is_file() or out_file.stat().st_size == 0:
                return [TextContent(type="text", text=json.dumps({
                    "status": "error",
                    "message": "ExportCurrentFrameAsStill failed. Open a timeline with a frame visible on the Color/Edit page.",
                }))]
            raw = out_file.read_bytes()
            b64, cw, ch = controller._encode_compact_jpeg_b64(raw, max_dim=max_dim, quality=quality)
            jpeg_bytes = base64.b64decode(b64)
            meta: dict[str, Any] = {
                "status": "ok",
                "app": "davinci_resolve",
                "project": proj.GetName(),
                "timeline": tl.GetName() if tl else "",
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
        except Exception as exc:
            return [TextContent(type="text", text=json.dumps({"status": "error", "message": f"resolve_look failed: {exc}"}))]
        finally:
            try:
                Path(tmp_path).unlink(missing_ok=True)
            except OSError:
                pass
