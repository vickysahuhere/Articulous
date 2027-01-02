"""Cross-platform Blender add-on installer, zero-CLI ngrok installer, and Smart Doctor diagnostics."""

from __future__ import annotations

import http.client
import io
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path

CREATE_NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0
ADDON_MODULE_NAME = "blender_bridge_addon"
ADDON_FILENAME = f"{ADDON_MODULE_NAME}.py"
ADDON_TARGET_VERSION = "2.0.0"


def get_app_data_dir(app_name: str = "Articulous") -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or Path.home())
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))
    d = base / app_name
    d.mkdir(parents=True, exist_ok=True)
    return d


def get_bundled_addon_source() -> Path | None:
    candidates = []
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        candidates.append(Path(sys._MEIPASS) / ADDON_FILENAME)
    here = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
    candidates.append(here / ADDON_FILENAME)
    candidates.append(Path(__file__).resolve().parent / ADDON_FILENAME)
    for c in candidates:
        if c.is_file():
            return c
    return None


def find_ngrok_cross_platform(custom_path: str = "") -> str | None:
    if custom_path and Path(custom_path).is_file():
        return custom_path
    found = shutil.which("ngrok")
    if found:
        return found

    exe_dir = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
    app_bin = get_app_data_dir() / "bin"
    candidates: list[Path] = []

    if sys.platform == "win32":
        local_app = os.environ.get("LOCALAPPDATA", "")
        user_prof = os.environ.get("USERPROFILE", "")
        candidates.extend([
            app_bin / "ngrok.exe",
            exe_dir / "ngrok.exe",
            Path(local_app) / "Microsoft" / "WinGet" / "Links" / "ngrok.exe",
            Path(local_app) / "Programs" / "ngrok" / "ngrok.exe",
            Path(user_prof) / "scoop" / "shims" / "ngrok.exe",
            Path(r"C:\ProgramData\chocolatey\bin\ngrok.exe"),
        ])
        # Also scan WinGet Packages directory (WinGet often doesn't expose Links on stale PATH)
        winget_pkgs = Path(local_app) / "Microsoft" / "WinGet" / "Packages"
        if winget_pkgs.is_dir():
            try:
                for p in sorted(winget_pkgs.glob("Ngrok.Ngrok*/ngrok.exe"), reverse=True):
                    candidates.append(p)
            except Exception:
                pass
    elif sys.platform == "darwin":
        candidates.extend([
            app_bin / "ngrok",
            exe_dir / "ngrok",
            Path("/opt/homebrew/bin/ngrok"),
            Path("/usr/local/bin/ngrok"),
            Path.home() / "Applications" / "ngrok",
        ])
    else:
        candidates.extend([
            app_bin / "ngrok",
            exe_dir / "ngrok",
            Path("/usr/local/bin/ngrok"),
            Path("/usr/bin/ngrok"),
            Path.home() / ".local" / "bin" / "ngrok",
        ])

    for c in candidates:
        if c.is_file():
            return str(c)
    return None


def _get_ngrok_download_url() -> tuple[str, str]:
    """Return (download_url, archive_kind) for the official ngrok v3 binary."""
    arch = (platform.machine() or "").lower()
    if sys.platform == "win32":
        if "arm" in arch or "aarch64" in arch:
            return "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-arm64.zip", "zip"
        return "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-amd64.zip", "zip"
    if sys.platform == "darwin":
        if "arm" in arch or "aarch64" in arch:
            return "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-darwin-arm64.zip", "zip"
        return "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-darwin-amd64.zip", "zip"
    if "arm" in arch or "aarch64" in arch:
        return "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-arm64.tgz", "tgz"
    return "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.tgz", "tgz"


def install_ngrok_zero_cli(custom_path: str = "", log_fn=None, progress_cb=None) -> dict:
    """Download & install ngrok directly from ngrok's official CDN with live progress, with package-manager fallback."""

    def emit(phase: str, percent: float, dl_mb: float = 0.0, total_mb: float = 0.0):
        if progress_cb:
            try:
                progress_cb(phase, round(max(0.0, min(100.0, percent)), 1), round(dl_mb, 2), round(total_mb, 2))
            except Exception:
                pass

    existing = find_ngrok_cross_platform(custom_path)
    if existing:
        emit("Ready", 100.0, 0.0, 0.0)
        return {"ok": True, "message": f"ngrok is already installed at {existing}.", "path": existing}

    url, kind = _get_ngrok_download_url()
    app_bin = get_app_data_dir() / "bin"
    app_bin.mkdir(parents=True, exist_ok=True)
    exe_name = "ngrok.exe" if sys.platform == "win32" else "ngrok"
    dest_exe = app_bin / exe_name

    # Primary: direct streaming download with exact byte progress (no winget/admin required!)
    tmp_archive = None
    try:
        if log_fn:
            log_fn(f"Downloading official ngrok binary from {url}...")
        emit("Connecting to ngrok CDN...", 2.0, 0.0, 0.0)
        req = urllib.request.Request(url, headers={"User-Agent": "Articulous/2.0"})
        chunks: list[bytes] = []
        downloaded = 0
        with urllib.request.urlopen(req, timeout=30) as resp:
            total_bytes = int(resp.headers.get("Content-Length") or 0)
            total_mb = total_bytes / (1024 * 1024) if total_bytes > 0 else 0.0
            chunk_size = 65536
            while True:
                chunk = resp.read(chunk_size)
                if not chunk:
                    break
                chunks.append(chunk)
                downloaded += len(chunk)
                dl_mb = downloaded / (1024 * 1024)
                pct = (downloaded / total_bytes * 88.0) if total_bytes > 0 else min(85.0, dl_mb * 6.0)
                emit("Downloading ngrok...", pct, dl_mb, total_mb)

        dl_mb_final = downloaded / (1024 * 1024)
        emit("Extracting ngrok...", 92.0, dl_mb_final, total_mb or dl_mb_final)
        archive_buf = io.BytesIO(b"".join(chunks))
        if kind == "zip":
            with zipfile.ZipFile(archive_buf, "r") as zf:
                member = next((n for n in zf.namelist() if Path(n).name.lower() == exe_name), None)
                if not member:
                    raise RuntimeError(f"Archive did not contain {exe_name}.")
                exe_bytes = zf.read(member)
        else:
            with tarfile.open(fileobj=archive_buf, mode="r:gz") as tf:
                member = next((m for m in tf.getmembers() if Path(m.name).name.lower() == exe_name), None)
                if not member:
                    raise RuntimeError(f"Archive did not contain {exe_name}.")
                src = tf.extractfile(member)
                if src is None:
                    raise RuntimeError(f"Failed to extract {exe_name}.")
                exe_bytes = src.read()
        dest_exe.write_bytes(exe_bytes)

        if sys.platform != "win32":
            os.chmod(dest_exe, 0o755)

        emit("Verifying ngrok...", 97.0, dl_mb_final, total_mb or dl_mb_final)
        proc = subprocess.run(
            [str(dest_exe), "version"],
            creationflags=CREATE_NO_WINDOW,
            capture_output=True,
            text=True,
            timeout=10,
        )
        ver_text = (proc.stdout or proc.stderr or "").strip()
        if proc.returncode != 0:
            raise RuntimeError(f"ngrok verification failed: {ver_text}")

        emit(f"Ready ({ver_text})", 100.0, dl_mb_final, total_mb or dl_mb_final)
        if log_fn:
            log_fn(f"ngrok installed directly to {dest_exe} ({ver_text}).")
        return {"ok": True, "message": f"ngrok installed ({ver_text}).", "path": str(dest_exe)}
    except Exception as exc:
        if log_fn:
            log_fn(f"Direct ngrok download failed: {exc}")
        direct_err = str(exc)
    finally:
        if tmp_archive:
            try:
                Path(tmp_archive).unlink(missing_ok=True)
            except OSError:
                pass

    # Secondary fallback: native OS package manager
    if sys.platform == "win32":
        installers = []
        if shutil.which("winget"):
            installers.append((
                "winget",
                [
                    "winget",
                    "install",
                    "Ngrok.Ngrok",
                    "--accept-source-agreements",
                    "--accept-package-agreements",
                    "--silent",
                ],
            ))
        if shutil.which("choco"):
            installers.append(("choco", ["choco", "install", "ngrok", "-y"]))
        if shutil.which("scoop"):
            installers.append(("scoop", ["scoop", "install", "ngrok"]))

        for label, cmd in installers:
            emit(f"Trying {label} fallback...", 50.0, 0.0, 0.0)
            if log_fn:
                log_fn(f"Trying {label} fallback to install ngrok...")
            try:
                proc = subprocess.run(
                    cmd,
                    creationflags=CREATE_NO_WINDOW,
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                combined = (proc.stdout + proc.stderr).lower()
                if proc.returncode == 0 or "already installed" in combined:
                    found = find_ngrok_cross_platform(custom_path)
                    if found:
                        emit("Ready", 100.0, 0.0, 0.0)
                        if log_fn:
                            log_fn(f"ngrok installed via {label}: {found}")
                        return {"ok": True, "message": f"ngrok installed via {label}.", "path": found}
            except Exception as exc:
                if log_fn:
                    log_fn(f"{label} fallback failed: {exc}")

        emit("Failed", 0.0, 0.0, 0.0)
        return {
            "ok": False,
            "message": f"Download failed: {direct_err}. Check internet/firewall or use the PowerShell check commands in Doctor.",
            "path": "",
        }

    if sys.platform == "darwin" and shutil.which("brew"):
        emit("Trying Homebrew fallback...", 50.0, 0.0, 0.0)
        try:
            proc = subprocess.run(["brew", "install", "ngrok/ngrok/ngrok"], capture_output=True, text=True, timeout=120)
            if proc.returncode == 0:
                found = find_ngrok_cross_platform(custom_path)
                if found:
                    emit("Ready", 100.0, 0.0, 0.0)
                    return {"ok": True, "message": "ngrok installed via Homebrew.", "path": found}
        except Exception as exc:
            if log_fn:
                log_fn(f"Homebrew install failed: {exc}")

    emit("Failed", 0.0, 0.0, 0.0)
    return {
        "ok": False,
        "message": f"Download failed: {direct_err}. Download ngrok manually from ngrok.com.",
        "path": "",
    }


def get_powershell_checks(config: dict, exe_dir: str = "") -> list[dict]:
    """Return ready-to-copy PowerShell diagnostic commands with proper cd paths."""
    app_dir = exe_dir or str(Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent)
    ngrok_bin = find_ngrok_cross_platform(config.get("ngrok_path", "")) or str(get_app_data_dir() / "bin" / "ngrok.exe")
    ngrok_dir = str(Path(ngrok_bin).parent)
    ngrok_name = Path(ngrok_bin).name
    domain = (config.get("domain") or "your-domain.ngrok-free.dev").strip()
    b_port = int(config.get("blender_port") or 9876)
    br_port = int(config.get("bridge_port") or 8000)
    return [
        {
            "title": "1. Check ngrok install & version",
            "cmd": f'cd "{ngrok_dir}"\n.\\{ngrok_name} version',
        },
        {
            "title": "2. Manual ngrok download (if blocked)",
            "cmd": 'cd "$env:APPDATA\\Articulous\\bin"\nInvoke-WebRequest -Uri "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-amd64.zip" -OutFile "ngrok.zip"\nExpand-Archive -Path "ngrok.zip" -DestinationPath "." -Force\n.\\ngrok.exe version',
        },
        {
            "title": "3. Check Blender & Bridge local ports",
            "cmd": f'cd "{app_dir}"\nTest-NetConnection 127.0.0.1 -Port {b_port} | Select ComputerName, RemotePort, TcpTestSucceeded\nTest-NetConnection 127.0.0.1 -Port {br_port} | Select ComputerName, RemotePort, TcpTestSucceeded',
        },
        {
            "title": "4. Test live public HTTPS /mcp endpoint",
            "cmd": f'cd "{app_dir}"\nInvoke-WebRequest -Uri "https://{domain}/mcp" -Method POST -ContentType "application/json" -Headers @{{"Accept"="application/json, text/event-stream"}} -Body \'{{"jsonrpc":"2.0","id":1,"method":"initialize","params":{{"protocolVersion":"2024-11-05","capabilities":{{}},"clientInfo":{{"name":"ps-check","version":"1.0"}}}}}}\' | Select StatusCode',
        },
    ]


def _read_installed_addon_version(addon_path: Path) -> str | None:
    if not addon_path.is_file():
        return None
    try:
        txt = addon_path.read_text(encoding="utf-8", errors="replace")[:2000]
        m = re.search(r'ADDON_VERSION\s*=\s*"([^"]+)"', txt)
        if m:
            return m.group(1)
        m2 = re.search(r'"version"\s*:\s*\((\d+)\s*,\s*(\d+)\s*,\s*(\d+)\)', txt)
        if m2:
            return f"{m2.group(1)}.{m2.group(2)}.{m2.group(3)}"
        return "unknown"
    except Exception:
        return "unknown"


def detect_blender_installations(custom_blender_exe: str = "") -> list[dict]:
    """Detect installed Blender versions, config addon folders, and executables across Windows/macOS."""
    found: dict[str, dict] = {}

    if sys.platform == "win32":
        cfg_root = Path(os.environ.get("APPDATA") or Path.home()) / "Blender Foundation" / "Blender"
        prog_roots = [
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Blender Foundation",
            Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Blender Foundation",
        ]
        if cfg_root.is_dir():
            for child in sorted(cfg_root.iterdir(), reverse=True):
                if child.is_dir() and re.match(r"^\d+\.\d+", child.name):
                    addons_dir = child / "scripts" / "addons"
                    addon_file = addons_dir / ADDON_FILENAME
                    ver_installed = _read_installed_addon_version(addon_file)
                    found[child.name] = {
                        "version": child.name,
                        "config_dir": str(child),
                        "addons_dir": str(addons_dir),
                        "addon_installed": addon_file.is_file(),
                        "addon_version": ver_installed,
                        "addon_up_to_date": ver_installed == ADDON_TARGET_VERSION,
                        "exe_path": "",
                    }
        for proot in prog_roots:
            if not proot.is_dir():
                continue
            for child in sorted(proot.iterdir(), reverse=True):
                exe = child / "blender.exe"
                if exe.is_file():
                    m = re.search(r"(\d+\.\d+)", child.name)
                    ver = m.group(1) if m else child.name
                    if ver not in found:
                        addons_dir = cfg_root / ver / "scripts" / "addons"
                        addon_file = addons_dir / ADDON_FILENAME
                        ver_installed = _read_installed_addon_version(addon_file)
                        found[ver] = {
                            "version": ver,
                            "config_dir": str(cfg_root / ver),
                            "addons_dir": str(addons_dir),
                            "addon_installed": addon_file.is_file(),
                            "addon_version": ver_installed,
                            "addon_up_to_date": ver_installed == ADDON_TARGET_VERSION,
                            "exe_path": str(exe),
                        }
                    else:
                        found[ver]["exe_path"] = str(exe)
    elif sys.platform == "darwin":
        cfg_root = Path.home() / "Library" / "Application Support" / "Blender"
        if cfg_root.is_dir():
            for child in sorted(cfg_root.iterdir(), reverse=True):
                if child.is_dir() and re.match(r"^\d+\.\d+", child.name):
                    addons_dir = child / "scripts" / "addons"
                    addon_file = addons_dir / ADDON_FILENAME
                    ver_installed = _read_installed_addon_version(addon_file)
                    found[child.name] = {
                        "version": child.name,
                        "config_dir": str(child),
                        "addons_dir": str(addons_dir),
                        "addon_installed": addon_file.is_file(),
                        "addon_version": ver_installed,
                        "addon_up_to_date": ver_installed == ADDON_TARGET_VERSION,
                        "exe_path": "",
                    }
        mac_exe = Path("/Applications/Blender.app/Contents/MacOS/Blender")
        if mac_exe.is_file():
            if found:
                first_key = next(iter(found))
                found[first_key]["exe_path"] = str(mac_exe)
            else:
                addons_dir = cfg_root / "5.0" / "scripts" / "addons"
                addon_file = addons_dir / ADDON_FILENAME
                ver_installed = _read_installed_addon_version(addon_file)
                found["macOS"] = {
                    "version": "macOS",
                    "config_dir": str(cfg_root / "5.0"),
                    "addons_dir": str(addons_dir),
                    "addon_installed": addon_file.is_file(),
                    "addon_version": ver_installed,
                    "addon_up_to_date": ver_installed == ADDON_TARGET_VERSION,
                    "exe_path": str(mac_exe),
                }
    else:
        cfg_root = Path.home() / ".config" / "blender"
        if cfg_root.is_dir():
            for child in sorted(cfg_root.iterdir(), reverse=True):
                if child.is_dir() and re.match(r"^\d+\.\d+", child.name):
                    addons_dir = child / "scripts" / "addons"
                    addon_file = addons_dir / ADDON_FILENAME
                    ver_installed = _read_installed_addon_version(addon_file)
                    found[child.name] = {
                        "version": child.name,
                        "config_dir": str(child),
                        "addons_dir": str(addons_dir),
                        "addon_installed": addon_file.is_file(),
                        "addon_version": ver_installed,
                        "addon_up_to_date": ver_installed == ADDON_TARGET_VERSION,
                        "exe_path": shutil.which("blender") or "",
                    }

    if custom_blender_exe and Path(custom_blender_exe).is_file():
        if not any(v.get("exe_path") == custom_blender_exe for v in found.values()):
            found["custom"] = {
                "version": "Custom",
                "config_dir": "",
                "addons_dir": "",
                "addon_installed": False,
                "addon_version": None,
                "addon_up_to_date": False,
                "exe_path": custom_blender_exe,
            }

    return list(found.values())


def install_blender_addon(
    enable_autostart: bool = True,
    blender_port: int = 9876,
    custom_blender_exe: str = "",
    log_fn=None,
) -> dict:
    """Install and auto-enable our bundled Blender Bridge v2.0 add-on into all detected Blender versions."""
    src = get_bundled_addon_source()
    if not src:
        return {"ok": False, "message": f"Bundled add-on {ADDON_FILENAME} not found."}

    installs = detect_blender_installations(custom_blender_exe=custom_blender_exe)
    if not installs:
        return {
            "ok": False,
            "message": "No Blender installation found. Open Blender once or set a custom Blender path in Settings.",
            "installed_versions": [],
        }

    installed_versions = []
    enabled_versions = []

    for inst in installs:
        addons_dir = Path(inst["addons_dir"]) if inst.get("addons_dir") else None
        if addons_dir:
            try:
                addons_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, addons_dir / ADDON_FILENAME)
                installed_versions.append(inst["version"])
                if log_fn:
                    log_fn(f"Installed Blender Bridge add-on v{ADDON_TARGET_VERSION} into Blender {inst['version']}.")
            except Exception as exc:
                if log_fn:
                    log_fn(f"Add-on copy failed for Blender {inst['version']}: {exc}")
                continue

        exe = inst.get("exe_path") or ""
        if exe and Path(exe).is_file():
            py_expr = (
                "import bpy, addon_utils; "
                f"addon_utils.enable('{ADDON_MODULE_NAME}', default_set=True, persistent=True); "
                f"a=bpy.context.preferences.addons.get('{ADDON_MODULE_NAME}'); "
                f"a and setattr(a.preferences, 'auto_start', {bool(enable_autostart)}); "
                f"a and setattr(a.preferences, 'port', {int(blender_port)}); "
                "bpy.ops.wm.save_userpref()"
            )
            try:
                proc = subprocess.run(
                    [exe, "--background", "--python-expr", py_expr],
                    creationflags=CREATE_NO_WINDOW,
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                if proc.returncode == 0:
                    enabled_versions.append(inst["version"])
                    if log_fn:
                        log_fn(f"Auto-enabled add-on in Blender {inst['version']} (auto-start={'ON' if enable_autostart else 'OFF'}).")
            except Exception as exc:
                if log_fn:
                    log_fn(f"Background enable skipped for Blender {inst['version']}: {exc}")

    if not installed_versions:
        return {"ok": False, "message": "Could not write add-on into any Blender folder."}

    ver_str = ", ".join(installed_versions)
    if enabled_versions:
        msg = f"Installed & enabled v{ADDON_TARGET_VERSION} in Blender {ver_str}. Restart Blender if already open."
    else:
        msg = f"Installed v{ADDON_TARGET_VERSION} in Blender {ver_str}. Enable 'Blender Bridge MCP Server' in Preferences > Add-ons."
    return {
        "ok": True,
        "message": msg,
        "installed_versions": installed_versions,
        "enabled_versions": enabled_versions,
    }


def _find_pid_on_port(port: int) -> int | None:
    """Find PID listening on a local TCP port (Windows/macOS)."""
    try:
        if sys.platform == "win32":
            out = subprocess.check_output(
                ["netstat", "-ano", "-p", "TCP"],
                creationflags=CREATE_NO_WINDOW,
                text=True,
                timeout=5,
            )
            for line in out.splitlines():
                if f":{port} " in line and "LISTENING" in line.upper():
                    parts = line.split()
                    if parts and parts[-1].isdigit():
                        return int(parts[-1])
        else:
            out = subprocess.check_output(["lsof", "-ti", f"tcp:{port}", "-sTCP:LISTEN"], text=True, timeout=5)
            first = out.strip().splitlines()[0] if out.strip() else ""
            if first.isdigit():
                return int(first)
    except Exception:
        pass
    return None


def _kill_pid(pid: int) -> bool:
    try:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/F", "/PID", str(pid)], creationflags=CREATE_NO_WINDOW, capture_output=True, timeout=8)
        else:
            os.kill(pid, 15)
        return True
    except Exception:
        return False


def _kill_stray_ngrok(exclude_pid: int | None = None) -> int:
    killed = 0
    try:
        if sys.platform == "win32":
            out = subprocess.check_output(
                ["tasklist", "/FI", "IMAGENAME eq ngrok.exe", "/FO", "CSV", "/NH"],
                creationflags=CREATE_NO_WINDOW,
                text=True,
                timeout=5,
            )
            for line in out.splitlines():
                if "ngrok.exe" in line.lower():
                    parts = [p.strip('"') for p in line.split(",")]
                    if len(parts) >= 2 and parts[1].isdigit():
                        pid = int(parts[1])
                        if pid != exclude_pid and _kill_pid(pid):
                            killed += 1
        else:
            out = subprocess.check_output(["pgrep", "-x", "ngrok"], text=True, timeout=5)
            for line in out.splitlines():
                if line.strip().isdigit():
                    pid = int(line.strip())
                    if pid != exclude_pid and _kill_pid(pid):
                        killed += 1
    except Exception:
        pass
    return killed


def _check_tcp(host: str, port: int, timeout: float = 0.5) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False


def run_smart_doctor(controller) -> dict:
    """Run comprehensive hop-by-hop diagnostics and return plain-English findings with 1-click fix IDs."""
    checks: list[dict] = []
    cfg = controller.config
    b_host = cfg.get("blender_host", "127.0.0.1")
    b_port = int(cfg.get("blender_port", 9876))
    br_port = int(cfg.get("bridge_port", 8000))
    domain = (cfg.get("domain") or "").strip()
    token = (cfg.get("authtoken") or "").strip()

    # 1. Blender Installation & Bundled Add-on
    installs = detect_blender_installations(cfg.get("blender_exe", ""))
    if not installs:
        checks.append({
            "id": "blender_install",
            "title": "Blender & Bundled Add-on",
            "status": "warn",
            "detail": "No Blender config folder detected yet. Open Blender once or set a custom path in Settings.",
            "fix_action": "",
            "fix_label": "",
        })
    else:
        up_to_date = [i["version"] for i in installs if i["addon_up_to_date"]]
        outdated = [i["version"] for i in installs if i["addon_installed"] and not i["addon_up_to_date"]]
        missing = [i["version"] for i in installs if not i["addon_installed"]]
        if up_to_date and not outdated and not missing:
            checks.append({
                "id": "blender_install",
                "title": "Blender & Bundled Add-on",
                "status": "ok",
                "detail": f"Add-on v{ADDON_TARGET_VERSION} installed for Blender {', '.join(up_to_date)}.",
                "fix_action": "",
                "fix_label": "",
            })
        else:
            parts = []
            if up_to_date:
                parts.append(f"ready: {', '.join(up_to_date)}")
            if outdated:
                parts.append(f"outdated: {', '.join(outdated)}")
            if missing:
                parts.append(f"missing: {', '.join(missing)}")
            checks.append({
                "id": "blender_install",
                "title": "Blender & Bundled Add-on",
                "status": "warn",
                "detail": "Bundled add-on needs install/update (" + "; ".join(parts) + ").",
                "fix_action": "install_addon",
                "fix_label": "Install / Update Add-on",
            })

    # 2. Live Blender Socket + Ping
    if _check_tcp(b_host, b_port, timeout=0.6):
        ping_resp = controller._send_to_blender("ping", {}, timeout=3.0)
        if ping_resp.get("status") == "success":
            r = ping_resp.get("result") or {}
            bver = r.get("blender_version", "?")
            fname = r.get("filename") or "Untitled.blend"
            checks.append({
                "id": "blender_socket",
                "title": "Blender Live Socket",
                "status": "ok",
                "detail": f"Connected to Blender {bver} ({fname}) on port {b_port}.",
                "fix_action": "",
                "fix_label": "",
            })
        else:
            ec = controller._send_to_blender("execute_code", {"code": "import bpy; print(bpy.app.version_string)"}, timeout=4.0)
            if ec.get("status") == "success":
                checks.append({
                    "id": "blender_socket",
                    "title": "Blender Live Socket",
                    "status": "ok",
                    "detail": f"Blender responding on port {b_port} (legacy add-on — upgrade recommended).",
                    "fix_action": "install_addon",
                    "fix_label": "Upgrade Add-on",
                })
            else:
                checks.append({
                    "id": "blender_socket",
                    "title": "Blender Live Socket",
                    "status": "error",
                    "detail": f"Port {b_port} is open but did not respond to Blender MCP commands.",
                    "fix_action": "",
                    "fix_label": "",
                })
    else:
        checks.append({
            "id": "blender_socket",
            "title": "Blender Live Socket",
            "status": "warn",
            "detail": f"Nothing listening on port {b_port}. Open Blender and click Start Bridge Server (or enable Auto-start).",
            "fix_action": "install_addon",
            "fix_label": "Install Auto-Start Add-on",
        })

    # 3. Local Bridge Port Conflict / Zombie Process
    if not controller._running and _check_tcp("127.0.0.1", br_port, timeout=0.3):
        pid = _find_pid_on_port(br_port)
        checks.append({
            "id": "bridge_port",
            "title": f"Bridge Port {br_port}",
            "status": "error",
            "detail": f"Port {br_port} is already occupied by another process (PID {pid or 'unknown'}). This will block startup.",
            "fix_action": "free_bridge_port",
            "fix_label": f"Free Port {br_port}",
        })
    else:
        checks.append({
            "id": "bridge_port",
            "title": f"Bridge Port {br_port}",
            "status": "ok",
            "detail": f"Port {br_port} is {'active with Blender Bridge' if controller._running else 'free and ready'}.",
            "fix_action": "",
            "fix_label": "",
        })

    # 4. ngrok Binary
    ngrok_bin = find_ngrok_cross_platform(cfg.get("ngrok_path", ""))
    if ngrok_bin:
        checks.append({
            "id": "ngrok_binary",
            "title": "ngrok Tunnel Agent",
            "status": "ok",
            "detail": f"Detected at {ngrok_bin}",
            "fix_action": "",
            "fix_label": "",
        })
    else:
        checks.append({
            "id": "ngrok_binary",
            "title": "ngrok Tunnel Agent",
            "status": "error",
            "detail": "ngrok binary not found. Click to install automatically (zero terminal).",
            "fix_action": "install_ngrok",
            "fix_label": "Auto-Install ngrok",
        })

    # 5. Credentials & Domain Validation
    cred_issues = []
    if not token:
        cred_issues.append("Authtoken is blank")
    elif any(ch.isspace() for ch in token) or len(token) < 20:
        cred_issues.append("Authtoken looks malformed (too short or contains spaces)")
    if not domain:
        cred_issues.append("Static domain is blank")
    elif "://" in domain or "/" in domain or " " in domain or "." not in domain:
        cred_issues.append(f"Domain '{domain}' has invalid characters (use only host like name.ngrok-free.dev)")
    if cred_issues:
        checks.append({
            "id": "credentials",
            "title": "ngrok Credentials & Domain",
            "status": "error",
            "detail": "; ".join(cred_issues) + ".",
            "fix_action": "open_settings",
            "fix_label": "Open Settings",
        })
    else:
        checks.append({
            "id": "credentials",
            "title": "ngrok Credentials & Domain",
            "status": "ok",
            "detail": f"Static domain '{domain}' and authtoken look valid.",
            "fix_action": "",
            "fix_label": "",
        })

    # 6. Stray ngrok / 1-Session Limit Check
    recent_logs = "\n".join(controller.logs[-25:])
    has_108 = "ERR_NGROK_108" in recent_logs
    if has_108:
        checks.append({
            "id": "ngrok_sessions",
            "title": "ngrok Session Limit",
            "status": "error",
            "detail": "ngrok reported ERR_NGROK_108 (free plan allows 1 active tunnel). Kill stray ngrok processes and reconnect.",
            "fix_action": "kill_stray_ngrok",
            "fix_label": "Kill Stray ngrok & Restart",
        })
    else:
        checks.append({
            "id": "ngrok_sessions",
            "title": "ngrok Session Limit",
            "status": "ok",
            "detail": "No ngrok session conflicts detected.",
            "fix_action": "",
            "fix_label": "",
        })

    # 7. Internet & Hop-by-Hop End-to-End MCP Reachability
    inet_ok = False
    try:
        conn = http.client.HTTPSConnection("api.ngrok.com", timeout=3.0)
        conn.request("HEAD", "/")
        conn.getresponse()
        conn.close()
        inet_ok = True
    except Exception:
        inet_ok = False

    if not inet_ok:
        checks.append({
            "id": "internet_e2e",
            "title": "Internet & End-to-End MCP",
            "status": "error",
            "detail": "Cannot reach api.ngrok.com. Check your internet connection or firewall/VPN.",
            "fix_action": "",
            "fix_label": "",
        })
    elif controller._running and domain:
        try:
            init_payload = json.dumps({
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {},
                    "clientInfo": {"name": "ArticulousDoctor", "version": "2.0.0"},
                },
            }).encode("utf-8")
            req = urllib.request.Request(
                f"https://{domain}/mcp",
                data=init_payload,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json, text/event-stream",
                    "ngrok-skip-browser-warning": "true",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=8.0) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                if resp.status == 200 and ("Blender Bridge" in body or "serverInfo" in body or "protocolVersion" in body):
                    checks.append({
                        "id": "internet_e2e",
                        "title": "Internet & End-to-End MCP",
                        "status": "ok",
                        "detail": f"Public endpoint https://{domain}/mcp passed live MCP handshake!",
                        "fix_action": "",
                        "fix_label": "",
                    })
                else:
                    checks.append({
                        "id": "internet_e2e",
                        "title": "Internet & End-to-End MCP",
                        "status": "warn",
                        "detail": f"Public URL responded with HTTP {resp.status}. Check tunnel logs.",
                        "fix_action": "kill_stray_ngrok",
                        "fix_label": "Restart Tunnel",
                    })
        except Exception as exc:
            checks.append({
                "id": "internet_e2e",
                "title": "Internet & End-to-End MCP",
                "status": "warn",
                "detail": f"Public MCP probe failed ({exc}). Tunnel may still be warming up.",
                "fix_action": "kill_stray_ngrok",
                "fix_label": "Restart Tunnel",
            })
    else:
        checks.append({
            "id": "internet_e2e",
            "title": "Internet & End-to-End MCP",
            "status": "ok",
            "detail": "Internet reachable. Connect the bridge to run a live public MCP handshake test.",
            "fix_action": "",
            "fix_label": "",
        })

    overall = "ok"
    if any(c["status"] == "error" for c in checks):
        overall = "error"
    elif any(c["status"] == "warn" for c in checks):
        overall = "warn"

    return {"overall": overall, "checks": checks, "blender_installs": installs}


def apply_doctor_fix(controller, action: str) -> dict:
    """Execute a 1-click Smart Doctor remediation."""
    if action == "install_addon":
        return install_blender_addon(
            enable_autostart=True,
            blender_port=int(controller.config.get("blender_port", 9876)),
            custom_blender_exe=controller.config.get("blender_exe", ""),
            log_fn=controller._log,
        )
    if action == "install_ngrok":
        return controller.install_ngrok()
    if action == "free_bridge_port":
        br_port = int(controller.config.get("bridge_port", 8000))
        pid = _find_pid_on_port(br_port)
        if pid and _kill_pid(pid):
            controller._log(f"Terminated stray process PID {pid} on port {br_port}.")
            return {"ok": True, "message": f"Freed port {br_port} (stopped PID {pid})."}
        return {"ok": False, "message": f"Could not free port {br_port}. Try changing Bridge Port to {br_port + 1} in Settings."}
    if action == "kill_stray_ngrok":
        was_running = controller._running
        if was_running:
            controller.stop_bridge()
        killed = _kill_stray_ngrok()
        controller._log(f"Cleared {killed} stray ngrok process(es).")
        if was_running:
            res = controller.start_bridge()
            return {"ok": res.get("ok", False), "message": f"Cleared stray ngrok & restarted: {res.get('message', '')}"}
        return {"ok": True, "message": f"Cleared {killed} stray ngrok process(es)."}
    return {"ok": False, "message": f"Unknown fix action: {action}"}
