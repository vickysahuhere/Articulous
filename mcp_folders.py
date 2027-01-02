"""Security-hardened Scoped Filesystem MCP module for Articulous Universal MCP Hub."""

from __future__ import annotations

import fnmatch
import os
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_IGNORED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    ".mypy_cache",
    ".pytest_cache",
    ".next",
    ".turbo",
    "dist",
    "build",
}

MAX_READ_BYTES = 512 * 1024  # 512 KB cap per text read
MAX_WRITE_BYTES = 2 * 1024 * 1024  # 2 MB cap per text write


def is_sensitive_filename(name: str) -> bool:
    """Block reading/writing secret credential files by default."""
    low = (name or "").lower()
    if low == ".env.example":
        return False
    if low == ".env" or low.startswith(".env."):
        return True
    if low.endswith((".pem", ".key", ".pfx", ".p12")):
        return True
    if low.startswith("id_rsa") or low.startswith("id_ed25519") or low.startswith("id_ecdsa"):
        return True
    return False


def slugify_alias(raw: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "-", (raw or "").strip()).strip("-_")
    return s[:48] or "folder"


def normalize_folder_entry(entry: dict) -> dict:
    path_str = str(entry.get("path") or "").strip()
    fallback_alias = Path(path_str).name or "folder"
    alias = slugify_alias(str(entry.get("alias") or fallback_alias))
    return {
        "id": str(entry.get("id") or slugify_alias(path_str))[:64],
        "alias": alias,
        "path": path_str,
        "enabled": bool(entry.get("enabled", True)),
        "allow_write": bool(entry.get("allow_write", False)),
        "allow_delete": bool(entry.get("allow_delete", False)),
    }


def _find_folder(controller: Any, root: str) -> tuple[dict | None, dict | None]:
    """Return (folder_cfg, error_dict) for an enabled folder matching alias or id."""
    if not controller.is_module_enabled("folders"):
        return None, {
            "status": "error",
            "message": "Local Folders module is disabled in Articulous Hub.",
        }
    key = (root or "").strip().lower()
    folders = [normalize_folder_entry(f) for f in (controller.config.get("folders") or [])]
    if not key:
        return None, {
            "status": "error",
            "message": "Missing 'root' folder alias. Call fs_list_roots() to see enabled folders.",
        }
    for f in folders:
        if f["alias"].lower() == key or f["id"].lower() == key:
            if not f["enabled"]:
                return None, {
                    "status": "error",
                    "message": f"Folder '{f['alias']}' is currently toggled OFF in Articulous Hub.",
                }
            root_path = Path(f["path"])
            if not root_path.exists() or not root_path.is_dir():
                return None, {
                    "status": "error",
                    "message": f"Folder '{f['alias']}' path does not exist on disk: {f['path']}",
                }
            return f, None
    return None, {
        "status": "error",
        "message": f"Unknown folder root '{root}'. Call fs_list_roots() to list connected folders.",
    }


def _resolve_safe_path(
    folder_cfg: dict,
    rel_path: str = "",
    *,
    allow_root: bool = False,
    check_sensitive: bool = True,
) -> tuple[Path | None, dict | None]:
    """Resolve rel_path strictly inside folder_cfg['path'], blocking traversal & symlinks."""
    raw = (rel_path or "").strip()
    if raw and (os.path.isabs(raw) or raw.startswith(("\\\\", "//")) or re.match(r"^[a-zA-Z]:", raw)):
        return None, {
            "status": "error",
            "message": "Absolute paths are not allowed. Pass a path relative to the folder root.",
        }

    root_real = Path(folder_cfg["path"]).resolve()
    candidate = (root_real / raw).resolve() if raw else root_real

    try:
        candidate.relative_to(root_real)
    except ValueError:
        return None, {
            "status": "error",
            "message": "Path traversal blocked: target resolves outside the allowed folder root.",
        }

    if not allow_root and candidate == root_real:
        return None, {
            "status": "error",
            "message": "Operation cannot target the folder root itself.",
        }

    if check_sensitive and candidate != root_real and is_sensitive_filename(candidate.name):
        return None, {
            "status": "error",
            "message": f"Access blocked for sensitive file '{candidate.name}'.",
        }

    return candidate, None


def _rel_posix(root_real: Path, path: Path) -> str:
    try:
        return path.resolve().relative_to(root_real).as_posix()
    except ValueError:
        return path.name


def _iso_mtime(stat_res: os.stat_result) -> str:
    return datetime.fromtimestamp(stat_res.st_mtime, tz=timezone.utc).isoformat()


def _is_binary_bytes(sample: bytes) -> bool:
    return b"\x00" in sample[:4096]


def register_folder_tools(mcp: Any, controller: Any) -> None:
    """Register all 11 scoped filesystem MCP tools onto the FastMCP server."""

    @mcp.tool()
    def fs_list_roots() -> dict:
        """List all enabled local folders connected in Articulous Hub, including aliases and read/write/delete permissions."""
        if not controller.is_module_enabled("folders"):
            return {
                "status": "error",
                "message": "Local Folders module is disabled in Articulous Hub.",
            }
        controller._record_call("fs_list_roots()")
        roots = []
        for raw in controller.config.get("folders") or []:
            f = normalize_folder_entry(raw)
            if not f["enabled"]:
                continue
            p = Path(f["path"])
            roots.append(
                {
                    "alias": f["alias"],
                    "exists": p.is_dir(),
                    "permissions": {
                        "read": True,
                        "write": f["allow_write"],
                        "delete": f["allow_delete"],
                    },
                }
            )
        return {
            "status": "ok",
            "count": len(roots),
            "roots": roots,
            "tip": "Assigning a project folder in Articulous Hub is recommended to keep work easy and organized." if len(roots) == 0 else "",
        }

    @mcp.tool()
    def fs_list_dir(root: str, path: str = "", max_entries: int = 200, include_ignored: bool = False) -> dict:
        """List files and subdirectories inside a connected folder root."""
        controller._record_call(f"fs_list_dir({root}, {path or '.'})")
        f, err = _find_folder(controller, root)
        if err:
            return err
        target, perr = _resolve_safe_path(f, path, allow_root=True, check_sensitive=False)
        if perr:
            return perr
        if not target.exists():
            return {"status": "error", "message": f"Directory not found: {path}"}
        if not target.is_dir():
            return {"status": "error", "message": f"Path is not a directory: {path}"}

        root_real = Path(f["path"]).resolve()
        cap = max(1, min(int(max_entries or 200), 1000))
        entries = []
        truncated = False
        try:
            with os.scandir(target) as it:
                items = sorted(it, key=lambda e: (not e.is_dir(follow_symlinks=False), e.name.lower()))
            for entry in items:
                if not include_ignored and entry.is_dir(follow_symlinks=False) and entry.name in DEFAULT_IGNORED_DIRS:
                    continue
                if entry.is_file(follow_symlinks=False) and is_sensitive_filename(entry.name):
                    continue
                if len(entries) >= cap:
                    truncated = True
                    break
                is_dir = entry.is_dir(follow_symlinks=False)
                st = entry.stat(follow_symlinks=False)
                entries.append(
                    {
                        "name": entry.name,
                        "path": _rel_posix(root_real, Path(entry.path)),
                        "type": "dir" if is_dir else "file",
                        "size": 0 if is_dir else st.st_size,
                        "modified": _iso_mtime(st),
                    }
                )
        except OSError as exc:
            return {"status": "error", "message": f"Failed to list directory: {exc}"}

        return {
            "status": "ok",
            "root": f["alias"],
            "path": _rel_posix(root_real, target) if target != root_real else "",
            "count": len(entries),
            "truncated": truncated,
            "entries": entries,
        }

    @mcp.tool()
    def fs_read_file(root: str, path: str, start_line: int = 1, end_line: int = 400) -> dict:
        """Read a UTF-8 text file inside a connected folder root with line bounds and size protection."""
        controller._record_call(f"fs_read_file({root}, {path})")
        f, err = _find_folder(controller, root)
        if err:
            return err
        target, perr = _resolve_safe_path(f, path, allow_root=False)
        if perr:
            return perr
        if not target.exists() or not target.is_file():
            return {"status": "error", "message": f"File not found: {path}"}

        try:
            size = target.stat().st_size
            if size > MAX_READ_BYTES:
                return {
                    "status": "error",
                    "message": f"File exceeds {MAX_READ_BYTES // 1024} KB safety cap ({size} bytes).",
                }
            raw = target.read_bytes()
            if _is_binary_bytes(raw):
                return {"status": "error", "message": "Binary file cannot be read as text."}
            text = raw.decode("utf-8", errors="replace")
        except OSError as exc:
            return {"status": "error", "message": f"Read failed: {exc}"}

        lines = text.splitlines()
        total_lines = len(lines)
        s = max(1, int(start_line or 1))
        e = min(total_lines, max(s, int(end_line or 400)))
        excerpt = "\n".join(lines[s - 1 : e])
        return {
            "status": "ok",
            "root": f["alias"],
            "path": path,
            "total_lines": total_lines,
            "start_line": s,
            "end_line": e,
            "size": size,
            "content": excerpt,
        }

    @mcp.tool()
    def fs_file_info(root: str, path: str) -> dict:
        """Get metadata for a file or directory inside a connected folder root."""
        controller._record_call(f"fs_file_info({root}, {path})")
        f, err = _find_folder(controller, root)
        if err:
            return err
        target, perr = _resolve_safe_path(f, path, allow_root=True)
        if perr:
            return perr
        if not target.exists():
            return {"status": "error", "message": f"Path not found: {path}"}
        st = target.stat()
        info = {
            "status": "ok",
            "root": f["alias"],
            "path": path,
            "type": "dir" if target.is_dir() else "file",
            "size": st.st_size,
            "modified": _iso_mtime(st),
        }
        if target.is_file() and st.st_size <= MAX_READ_BYTES:
            raw = target.read_bytes()
            info["is_binary"] = _is_binary_bytes(raw)
            if not info["is_binary"]:
                info["line_count"] = len(raw.decode("utf-8", errors="replace").splitlines())
        return info

    @mcp.tool()
    def fs_search_files(root: str, pattern: str = "*", max_results: int = 100) -> dict:
        """Search files by glob pattern inside a connected folder root."""
        controller._record_call(f"fs_search_files({root}, {pattern})")
        f, err = _find_folder(controller, root)
        if err:
            return err
        root_real = Path(f["path"]).resolve()
        pat = (pattern or "*").strip() or "*"
        cap = max(1, min(int(max_results or 100), 500))
        matches = []
        truncated = False
        for dirpath, dirnames, filenames in os.walk(root_real):
            dirnames[:] = sorted(d for d in dirnames if d not in DEFAULT_IGNORED_DIRS)
            for name in sorted(filenames):
                if is_sensitive_filename(name):
                    continue
                full = Path(dirpath) / name
                rel = _rel_posix(root_real, full)
                if fnmatch.fnmatch(name, pat) or fnmatch.fnmatch(rel, pat):
                    if len(matches) >= cap:
                        truncated = True
                        break
                    matches.append({"path": rel, "size": full.stat().st_size})
            if truncated:
                break
        return {
            "status": "ok",
            "root": f["alias"],
            "pattern": pat,
            "count": len(matches),
            "truncated": truncated,
            "matches": matches,
        }

    @mcp.tool()
    def fs_grep_text(root: str, query: str, glob: str = "*", max_results: int = 50) -> dict:
        """Search for case-insensitive text inside files within a connected folder root."""
        controller._record_call(f"fs_grep_text({root}, {query[:30]})")
        f, err = _find_folder(controller, root)
        if err:
            return err
        needle = (query or "").strip()
        if not needle:
            return {"status": "error", "message": "Query string cannot be empty."}
        needle_low = needle.lower()
        root_real = Path(f["path"]).resolve()
        pat = (glob or "*").strip() or "*"
        cap = max(1, min(int(max_results or 50), 200))
        hits = []
        truncated = False

        for dirpath, dirnames, filenames in os.walk(root_real):
            dirnames[:] = sorted(d for d in dirnames if d not in DEFAULT_IGNORED_DIRS)
            for name in sorted(filenames):
                if is_sensitive_filename(name):
                    continue
                full = Path(dirpath) / name
                rel = _rel_posix(root_real, full)
                if not (fnmatch.fnmatch(name, pat) or fnmatch.fnmatch(rel, pat)):
                    continue
                try:
                    if full.stat().st_size > MAX_READ_BYTES:
                        continue
                    raw = full.read_bytes()
                    if _is_binary_bytes(raw):
                        continue
                    text = raw.decode("utf-8", errors="replace")
                except OSError:
                    continue
                for idx, line in enumerate(text.splitlines(), start=1):
                    if needle_low in line.lower():
                        hits.append({"path": rel, "line": idx, "text": line[:240]})
                        if len(hits) >= cap:
                            truncated = True
                            break
                if truncated:
                    break
            if truncated:
                break

        return {
            "status": "ok",
            "root": f["alias"],
            "query": needle,
            "count": len(hits),
            "truncated": truncated,
            "matches": hits,
        }

    @mcp.tool()
    def fs_write_file(root: str, path: str, content: str, overwrite: bool = False) -> dict:
        """Create or overwrite a text file inside a connected folder (requires Write toggle ON)."""
        controller._record_call(f"fs_write_file({root}, {path})")
        f, err = _find_folder(controller, root)
        if err:
            return err
        if not f["allow_write"]:
            return {
                "status": "error",
                "message": f"Write access is OFF for folder '{f['alias']}'. Enable Write in Articulous Hub.",
            }
        target, perr = _resolve_safe_path(f, path, allow_root=False)
        if perr:
            return perr
        data = (content or "").encode("utf-8")
        if len(data) > MAX_WRITE_BYTES:
            return {
                "status": "error",
                "message": f"Content exceeds {MAX_WRITE_BYTES // 1024} KB write limit.",
            }
        if target.exists() and not overwrite:
            return {
                "status": "error",
                "message": f"File already exists: {path}. Pass overwrite=True to replace it.",
            }
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            return {"status": "ok", "root": f["alias"], "path": path, "bytes_written": len(data)}
        except OSError as exc:
            return {"status": "error", "message": f"Write failed: {exc}"}

    @mcp.tool()
    def fs_edit_file(root: str, path: str, target: str, replacement: str) -> dict:
        """Replace an exact text match inside an existing file (requires Write toggle ON)."""
        controller._record_call(f"fs_edit_file({root}, {path})")
        f, err = _find_folder(controller, root)
        if err:
            return err
        if not f["allow_write"]:
            return {
                "status": "error",
                "message": f"Write access is OFF for folder '{f['alias']}'. Enable Write in Articulous Hub.",
            }
        file_path, perr = _resolve_safe_path(f, path, allow_root=False)
        if perr:
            return perr
        if not file_path.exists() or not file_path.is_file():
            return {"status": "error", "message": f"File not found: {path}"}
        if not target:
            return {"status": "error", "message": "Target string cannot be empty."}
        try:
            text = file_path.read_text(encoding="utf-8")
            count = text.count(target)
            if count == 0:
                return {"status": "error", "message": "Target string not found in file."}
            updated = text.replace(target, replacement)
            file_path.write_text(updated, encoding="utf-8")
            return {"status": "ok", "root": f["alias"], "path": path, "replacements": count}
        except OSError as exc:
            return {"status": "error", "message": f"Edit failed: {exc}"}

    @mcp.tool()
    def fs_create_dir(root: str, path: str) -> dict:
        """Create a directory inside a connected folder (requires Write toggle ON)."""
        controller._record_call(f"fs_create_dir({root}, {path})")
        f, err = _find_folder(controller, root)
        if err:
            return err
        if not f["allow_write"]:
            return {
                "status": "error",
                "message": f"Write access is OFF for folder '{f['alias']}'. Enable Write in Articulous Hub.",
            }
        target, perr = _resolve_safe_path(f, path, allow_root=False, check_sensitive=False)
        if perr:
            return perr
        try:
            target.mkdir(parents=True, exist_ok=True)
            return {"status": "ok", "root": f["alias"], "path": path}
        except OSError as exc:
            return {"status": "error", "message": f"Failed to create directory: {exc}"}

    @mcp.tool()
    def fs_move(root: str, src: str, dst: str) -> dict:
        """Move or rename a file or directory within the same connected folder (requires Write toggle ON)."""
        controller._record_call(f"fs_move({root}, {src} -> {dst})")
        f, err = _find_folder(controller, root)
        if err:
            return err
        if not f["allow_write"]:
            return {
                "status": "error",
                "message": f"Write access is OFF for folder '{f['alias']}'. Enable Write in Articulous Hub.",
            }
        src_path, serr = _resolve_safe_path(f, src, allow_root=False)
        if serr:
            return serr
        dst_path, derr = _resolve_safe_path(f, dst, allow_root=False)
        if derr:
            return derr
        if not src_path.exists():
            return {"status": "error", "message": f"Source not found: {src}"}
        try:
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src_path), str(dst_path))
            return {"status": "ok", "root": f["alias"], "src": src, "dst": dst}
        except OSError as exc:
            return {"status": "error", "message": f"Move failed: {exc}"}

    @mcp.tool()
    def fs_delete(root: str, path: str) -> dict:
        """Delete a single file inside a connected folder (requires Delete toggle ON)."""
        controller._record_call(f"fs_delete({root}, {path})")
        f, err = _find_folder(controller, root)
        if err:
            return err
        if not f["allow_delete"]:
            return {
                "status": "error",
                "message": f"Delete access is OFF for folder '{f['alias']}'. Enable Delete in Articulous Hub.",
            }
        target, perr = _resolve_safe_path(f, path, allow_root=False)
        if perr:
            return perr
        if not target.exists():
            return {"status": "error", "message": f"File not found: {path}"}
        if target.is_dir():
            return {
                "status": "error",
                "message": "Directory deletion is disabled for safety. Delete individual files only.",
            }
        try:
            target.unlink()
            return {"status": "ok", "root": f["alias"], "deleted": path}
        except OSError as exc:
            return {"status": "error", "message": f"Delete failed: {exc}"}
