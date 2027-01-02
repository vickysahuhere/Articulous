"""Extensible MCP module/connector registry for Articulous Universal MCP Hub."""

from __future__ import annotations

MODULE_REGISTRY: list[dict] = [
    {
        "id": "blender",
        "name": "Blender 4.x / 5.x",
        "short_name": "Blender",
        "category": "3D & Animation",
        "status": "available",
        "description": "Live scene inspection, Python (bpy), shaders, Poly Haven assets, and interactive look viewport.",
        "tool_count": 13,
        "default_enabled": True,
        "transport": "Local TCP :9876",
    },
    {
        "id": "folders",
        "name": "Local Folders",
        "short_name": "Folders",
        "category": "Filesystem",
        "status": "available",
        "description": "Scoped read, search, grep, write, edit, move, and delete access to folders you explicitly allow.",
        "tool_count": 11,
        "default_enabled": True,
        "transport": "Direct Allowlist",
    },
    {
        "id": "davinci_resolve",
        "name": "DaVinci Resolve",
        "short_name": "DaVinci",
        "category": "Video & Color",
        "status": "available",
        "description": "Timelines, clips, media pool, render queue, and Python scripting control.",
        "tool_count": 8,
        "default_enabled": False,
        "transport": "Scripting API",
    },
    {
        "id": "obs_studio",
        "name": "OBS Studio",
        "short_name": "OBS",
        "category": "Streaming",
        "status": "available",
        "description": "Switch scenes, control recording/streaming, toggle sources, and read live status.",
        "tool_count": 8,
        "default_enabled": False,
        "transport": "WebSocket :4455",
    },
    {
        "id": "adobe_ae",
        "name": "After Effects & Photoshop",
        "short_name": "Adobe",
        "category": "Design & VFX",
        "status": "available",
        "description": "Layers, compositions, and ExtendScript automation for Photoshop & After Effects.",
        "tool_count": 7,
        "default_enabled": False,
        "transport": "ExtendScript",
    },
]

AVAILABLE_MODULE_IDS = tuple(m["id"] for m in MODULE_REGISTRY if m["status"] == "available")


def get_module_meta(module_id: str) -> dict | None:
    for mod in MODULE_REGISTRY:
        if mod["id"] == module_id:
            return mod
    return None


def default_modules_config() -> dict:
    return {
        m["id"]: {"enabled": bool(m["default_enabled"])}
        for m in MODULE_REGISTRY
        if m["status"] == "available"
    }


def count_enabled_tools(modules_cfg: dict | None) -> int:
    cfg = modules_cfg or {}
    total = 0
    for mod in MODULE_REGISTRY:
        if mod["status"] != "available":
            continue
        entry = cfg.get(mod["id"])
        enabled = bool(mod["default_enabled"]) if entry is None else bool(entry.get("enabled", True))
        if enabled:
            total += int(mod["tool_count"])
    return total
