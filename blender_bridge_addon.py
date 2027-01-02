bl_info = {
    "name": "Articulous MCP Server",
    "author": "Articulous",
    "version": (2, 0, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > Articulous",
    "description": "Local TCP JSON bridge for Articulous v2.0 Universal Blender MCP (Claude, Gemini, ChatGPT, Cursor).",
    "category": "System",
}

import contextlib
import io
import json
import queue
import socket
import threading
import traceback

import bpy
from bpy.app.handlers import persistent


ADDON_VERSION = "2.0.0"

_server_instance = None
_main_thread_queue: queue.Queue = queue.Queue()
_timer_registered = False


def _execute_in_main_thread(command: dict) -> dict:
    cmd_type = command.get("type", "")
    params = command.get("params") or {}

    if cmd_type == "ping":
        scene = bpy.context.scene
        return {
            "status": "success",
            "result": {
                "pong": True,
                "addon_version": ADDON_VERSION,
                "blender_version": ".".join(str(x) for x in bpy.app.version),
                "filepath": bpy.data.filepath or "",
                "filename": bpy.path.basename(bpy.data.filepath) if bpy.data.filepath else "Untitled.blend",
                "scene": scene.name if scene else "",
                "objects_count": len(scene.objects) if scene else 0,
            },
        }

    if cmd_type == "get_scene_info":
        scene = bpy.context.scene
        objs = [
            {
                "name": o.name,
                "type": o.type,
                "location": [round(v, 4) for v in o.location],
            }
            for o in list(scene.objects)[:100]
        ]
        return {
            "status": "success",
            "result": {
                "name": scene.name,
                "filepath": bpy.data.filepath or "",
                "object_count": len(scene.objects),
                "objects": objs,
            },
        }

    if cmd_type == "execute_code":
        code = params.get("code", "")
        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        ns = {"bpy": bpy}
        try:
            with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
                exec(code, ns, ns)
            out = stdout_buf.getvalue()
            err = stderr_buf.getvalue()
            combined = out + (("\n" + err) if err else "")
            return {
                "status": "success",
                "result": {"executed": True, "result": combined},
            }
        except Exception as exc:
            tb = traceback.format_exc()
            return {
                "status": "error",
                "message": f"{exc}\n{tb}",
            }

    return {"status": "error", "message": f"Unknown command type: {cmd_type}"}


def _process_queue_timer():
    global _timer_registered
    try:
        while True:
            command, resp_event, resp_box = _main_thread_queue.get_nowait()
            try:
                resp_box["data"] = _execute_in_main_thread(command)
            except Exception as exc:
                resp_box["data"] = {"status": "error", "message": str(exc)}
            finally:
                resp_event.set()
    except queue.Empty:
        pass

    if _server_instance is not None and _server_instance.running:
        return 0.03
    _timer_registered = False
    return None


def _ensure_timer():
    global _timer_registered
    if not _timer_registered:
        _timer_registered = True
        bpy.app.timers.register(_process_queue_timer, first_interval=0.03, persistent=True)


class ArticulousTCPServer:
    def __init__(self, host: str = "127.0.0.1", port: int = 9876):
        self.host = host
        self.port = int(port)
        self.running = False
        self._sock = None
        self._thread = None

    def start(self) -> tuple[bool, str]:
        if self.running:
            return True, f"Already listening on {self.host}:{self.port}"
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind((self.host, self.port))
            sock.listen(8)
            sock.settimeout(0.5)
            self._sock = sock
            self.running = True
            _ensure_timer()
            self._thread = threading.Thread(target=self._accept_loop, daemon=True)
            self._thread.start()
            return True, f"Listening on {self.host}:{self.port}"
        except Exception as exc:
            self.running = False
            if self._sock:
                try:
                    self._sock.close()
                except Exception:
                    pass
                self._sock = None
            return False, str(exc)

    def stop(self) -> None:
        self.running = False
        if self._sock:
            try:
                self._sock.close()
            except Exception:
                pass
            self._sock = None

    def _accept_loop(self) -> None:
        while self.running and self._sock is not None:
            try:
                client, _addr = self._sock.accept()
                threading.Thread(target=self._handle_client, args=(client,), daemon=True).start()
            except socket.timeout:
                continue
            except OSError:
                break
            except Exception:
                continue

    def _handle_client(self, client: socket.socket) -> None:
        try:
            client.settimeout(120.0)
            chunks = []
            payload = None
            while True:
                data = client.recv(65536)
                if not data:
                    break
                chunks.append(data)
                try:
                    payload = json.loads(b"".join(chunks).decode("utf-8"))
                    break
                except json.JSONDecodeError:
                    continue

            if not isinstance(payload, dict):
                resp = {"status": "error", "message": "Invalid JSON command"}
            else:
                ev = threading.Event()
                box: dict = {}
                _main_thread_queue.put((payload, ev, box))
                if ev.wait(timeout=180.0):
                    resp = box.get("data", {"status": "error", "message": "No response"})
                else:
                    resp = {"status": "error", "message": "Blender main-thread execution timed out"}

            client.sendall(json.dumps(resp).encode("utf-8"))
        except Exception:
            pass
        finally:
            try:
                client.close()
            except Exception:
                pass


def get_prefs():
    addon = bpy.context.preferences.addons.get(__name__)
    return addon.preferences if addon else None


def start_bridge_server(port: int | None = None) -> tuple[bool, str]:
    global _server_instance
    if _server_instance is not None and _server_instance.running:
        return True, f"Running on 127.0.0.1:{_server_instance.port}"
    prefs = get_prefs()
    use_port = int(port if port is not None else (prefs.port if prefs else 9876))
    srv = ArticulousTCPServer("127.0.0.1", use_port)
    ok, msg = srv.start()
    if ok:
        _server_instance = srv
    return ok, msg


def stop_bridge_server() -> None:
    global _server_instance
    if _server_instance is not None:
        _server_instance.stop()
        _server_instance = None


class ArticulousPreferences(bpy.types.AddonPreferences):
    bl_idname = __name__

    port: bpy.props.IntProperty(
        name="Port",
        description="Local TCP port for Articulous MCP",
        default=9876,
        min=1024,
        max=65535,
    )
    auto_start: bpy.props.BoolProperty(
        name="Auto-start server on Blender launch",
        description="Automatically start the Articulous MCP socket whenever Blender opens",
        default=True,
    )

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "port")
        layout.prop(self, "auto_start")


class ARTICULOUS_OT_start(bpy.types.Operator):
    bl_idname = "articulous.start_server"
    bl_label = "Start Articulous Server"
    bl_description = "Start the Articulous MCP socket server"

    def execute(self, context):
        ok, msg = start_bridge_server()
        self.report({"INFO" if ok else "ERROR"}, msg)
        return {"FINISHED"}


class ARTICULOUS_OT_stop(bpy.types.Operator):
    bl_idname = "articulous.stop_server"
    bl_label = "Stop Articulous Server"
    bl_description = "Stop the Articulous MCP socket server"

    def execute(self, context):
        stop_bridge_server()
        self.report({"INFO"}, "Articulous server stopped")
        return {"FINISHED"}


class ARTICULOUS_PT_panel(bpy.types.Panel):
    bl_label = "Articulous v2.0"
    bl_idname = "ARTICULOUS_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Articulous"

    def draw(self, context):
        layout = self.layout
        prefs = get_prefs()
        running = _server_instance is not None and _server_instance.running
        port = _server_instance.port if running else (prefs.port if prefs else 9876)

        box = layout.box()
        row = box.row()
        row.label(
            text=f"Status: {'LIVE' if running else 'STOPPED'} (:{port})",
            icon="CHECKMARK" if running else "PAUSE",
        )
        if running:
            layout.operator("articulous.stop_server", icon="CANCEL")
        else:
            layout.operator("articulous.start_server", icon="PLAY")

        if prefs:
            layout.separator()
            layout.prop(prefs, "port")
            layout.prop(prefs, "auto_start")


def _delayed_autostart():
    prefs = get_prefs()
    if prefs is None or prefs.auto_start:
        if _server_instance is None or not _server_instance.running:
            start_bridge_server()
    return None


@persistent
def _on_load_post(_dummy):
    prefs = get_prefs()
    if prefs is None or prefs.auto_start:
        if _server_instance is None or not _server_instance.running:
            bpy.app.timers.register(_delayed_autostart, first_interval=0.5)


CLASSES = (
    ArticulousPreferences,
    ARTICULOUS_OT_start,
    ARTICULOUS_OT_stop,
    ARTICULOUS_PT_panel,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    if _on_load_post not in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.append(_on_load_post)
    bpy.app.timers.register(_delayed_autostart, first_interval=0.6)


def unregister():
    stop_bridge_server()
    if _on_load_post in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(_on_load_post)
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
