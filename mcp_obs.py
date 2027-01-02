"""Pure-stdlib OBS Studio WebSocket v5 MCP connector module (zero external deps)."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import socket
import struct
import uuid
from typing import Any

from fastmcp.utilities.types import Image as MCPImage
from mcp.types import TextContent


class _SimpleWSClient:
    """Minimal RFC-6455 WebSocket client over localhost TCP for OBS WebSocket v5."""

    def __init__(self, host: str, port: int, timeout: float = 5.0):
        self.sock = socket.create_connection((host, int(port)), timeout=timeout)
        self.sock.settimeout(timeout)
        self._handshake(host, int(port))

    def _handshake(self, host: str, port: int) -> None:
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET / HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode("ascii"))
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("OBS closed connection during WebSocket handshake.")
            buf += chunk
        header = buf.split(b"\r\n", 1)[0].decode("ascii", errors="replace")
        if "101" not in header:
            raise ConnectionError(f"OBS WebSocket upgrade rejected: {header}")
        self._leftover = buf.split(b"\r\n\r\n", 1)[1]

    def _recv_exact(self, n: int) -> bytes:
        data = self._leftover[:n]
        self._leftover = self._leftover[n:]
        while len(data) < n:
            chunk = self.sock.recv(n - len(data))
            if not chunk:
                raise ConnectionError("OBS WebSocket closed unexpectedly.")
            data += chunk
        return data

    def send_json(self, obj: dict) -> None:
        payload = json.dumps(obj).encode("utf-8")
        mask = os.urandom(4)
        length = len(payload)
        head = bytearray([0x81])  # FIN + text frame
        if length < 126:
            head.append(0x80 | length)
        elif length < 65536:
            head.append(0x80 | 126)
            head.extend(struct.pack("!H", length))
        else:
            head.append(0x80 | 127)
            head.extend(struct.pack("!Q", length))
        head.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes(head) + masked)

    def recv_json(self) -> dict:
        while True:
            b1, b2 = self._recv_exact(2)
            opcode = b1 & 0x0F
            masked = bool(b2 & 0x80)
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._recv_exact(8))[0]
            mask = self._recv_exact(4) if masked else b""
            payload = self._recv_exact(length)
            if masked:
                payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
            if opcode == 0x8:  # Close
                raise ConnectionError("OBS closed the WebSocket session.")
            if opcode == 0x9:  # Ping -> Pong
                self.sock.sendall(b"\x8A\x80" + b"\x00\x00\x00\x00")
                continue
            if opcode == 0x1:  # Text JSON
                return json.loads(payload.decode("utf-8"))

    def close(self) -> None:
        try:
            self.sock.close()
        except Exception:
            pass


def _obs_auth_string(password: str, salt: str, challenge: str) -> str:
    secret_hash = base64.b64encode(hashlib.sha256((password + salt).encode("utf-8")).digest()).decode("ascii")
    return base64.b64encode(hashlib.sha256((secret_hash + challenge).encode("utf-8")).digest()).decode("ascii")


def _obs_request(controller: Any, request_type: str, request_data: dict | None = None) -> dict:
    host = str(controller.config.get("obs_host") or "127.0.0.1")
    port = int(controller.config.get("obs_port") or 4455)
    password = str(controller.config.get("obs_password") or "")
    ws = None
    try:
        ws = _SimpleWSClient(host, port, timeout=4.0)
        hello = ws.recv_json()
        if hello.get("op") != 0:
            return {"status": "error", "message": "Unexpected OBS WebSocket greeting."}
        identify: dict[str, Any] = {"op": 1, "d": {"rpcVersion": 1, "eventSubscriptions": 0}}
        auth = (hello.get("d") or {}).get("authentication")
        if auth:
            if not password:
                return {
                    "status": "error",
                    "message": "OBS WebSocket requires a password. Set obs_password in Articulous Settings (Dev Mode).",
                }
            identify["d"]["authentication"] = _obs_auth_string(
                password, auth.get("salt", ""), auth.get("challenge", "")
            )
        ws.send_json(identify)
        identified = ws.recv_json()
        if identified.get("op") != 2:
            return {"status": "error", "message": "OBS WebSocket authentication failed. Check password."}

        req_id = str(uuid.uuid4())
        payload: dict[str, Any] = {
            "op": 6,
            "d": {"requestType": request_type, "requestId": req_id},
        }
        if request_data:
            payload["d"]["requestData"] = request_data
        ws.send_json(payload)
        while True:
            msg = ws.recv_json()
            if msg.get("op") == 7 and (msg.get("d") or {}).get("requestId") == req_id:
                d = msg["d"]
                status = d.get("requestStatus") or {}
                if not status.get("result"):
                    return {
                        "status": "error",
                        "message": status.get("comment") or f"OBS rejected '{request_type}' (code {status.get('code')}).",
                    }
                return {"status": "ok", "data": d.get("responseData") or {}}
    except (ConnectionRefusedError, TimeoutError, OSError) as exc:
        return {
            "status": "error",
            "message": f"Cannot reach OBS WebSocket on {host}:{port} ({exc}). Enable Tools > WebSocket Server Settings in OBS Studio.",
        }
    except Exception as exc:
        return {"status": "error", "message": f"OBS error: {exc}"}
    finally:
        if ws is not None:
            ws.close()


def register_obs_tools(mcp: Any, controller: Any) -> None:
    """Register all 7 OBS Studio MCP tools."""

    @mcp.tool()
    def obs_status() -> dict:
        """Get OBS Studio version, active scene, recording state, and streaming state."""
        if (gate := controller._require_module("obs_studio")):
            return gate
        controller._record_call("obs_status()")
        ver = _obs_request(controller, "GetVersion")
        if ver["status"] != "ok":
            return ver
        scene = _obs_request(controller, "GetCurrentProgramScene")
        rec = _obs_request(controller, "GetRecordStatus")
        stream = _obs_request(controller, "GetStreamStatus")
        return {
            "status": "ok",
            "obs_version": ver["data"].get("obsVersion", ""),
            "ws_version": ver["data"].get("obsWebSocketVersion", ""),
            "current_scene": (scene.get("data") or {}).get("currentProgramSceneName", ""),
            "recording": bool((rec.get("data") or {}).get("outputActive", False)),
            "recording_paused": bool((rec.get("data") or {}).get("outputPaused", False)),
            "streaming": bool((stream.get("data") or {}).get("outputActive", False)),
        }

    @mcp.tool()
    def obs_list_scenes() -> dict:
        """List all OBS scenes and indicate which one is currently live."""
        if (gate := controller._require_module("obs_studio")):
            return gate
        controller._record_call("obs_list_scenes()")
        res = _obs_request(controller, "GetSceneList")
        if res["status"] != "ok":
            return res
        d = res["data"]
        cur = d.get("currentProgramSceneName", "")
        scenes = [s.get("sceneName", "") for s in (d.get("scenes") or [])]
        return {"status": "ok", "current_scene": cur, "scenes": scenes}

    @mcp.tool()
    def obs_switch_scene(scene_name: str) -> dict:
        """Switch the active OBS program scene by exact name."""
        if (gate := controller._require_module("obs_studio")):
            return gate
        controller._record_call(f"obs_switch_scene({scene_name})")
        res = _obs_request(controller, "SetCurrentProgramScene", {"sceneName": scene_name})
        return {"status": "ok", "current_scene": scene_name} if res["status"] == "ok" else res

    @mcp.tool()
    def obs_list_sources(scene_name: str = "") -> dict:
        """List sources/items in an OBS scene (defaults to the active program scene)."""
        if (gate := controller._require_module("obs_studio")):
            return gate
        controller._record_call(f"obs_list_sources({scene_name or 'active'})")
        target = scene_name.strip()
        if not target:
            cur = _obs_request(controller, "GetCurrentProgramScene")
            if cur["status"] != "ok":
                return cur
            target = (cur["data"] or {}).get("currentProgramSceneName", "")
        res = _obs_request(controller, "GetSceneItemList", {"sceneName": target})
        if res["status"] != "ok":
            return res
        items = [
            {
                "id": it.get("sceneItemId"),
                "name": it.get("sourceName", ""),
                "enabled": bool(it.get("sceneItemEnabled", False)),
                "type": it.get("inputKind", it.get("sourceType", "")),
            }
            for it in (res["data"].get("sceneItems") or [])
        ]
        return {"status": "ok", "scene": target, "count": len(items), "sources": items}

    @mcp.tool()
    def obs_set_source_visible(source_name: str, visible: bool, scene_name: str = "") -> dict:
        """Show or hide a source inside an OBS scene."""
        if (gate := controller._require_module("obs_studio")):
            return gate
        controller._record_call(f"obs_set_source_visible({source_name}, {visible})")
        target = scene_name.strip()
        if not target:
            cur = _obs_request(controller, "GetCurrentProgramScene")
            if cur["status"] != "ok":
                return cur
            target = (cur["data"] or {}).get("currentProgramSceneName", "")
        item_res = _obs_request(controller, "GetSceneItemId", {"sceneName": target, "sourceName": source_name})
        if item_res["status"] != "ok":
            return item_res
        item_id = item_res["data"].get("sceneItemId")
        res = _obs_request(
            controller,
            "SetSceneItemEnabled",
            {"sceneName": target, "sceneItemId": item_id, "sceneItemEnabled": bool(visible)},
        )
        return {"status": "ok", "scene": target, "source": source_name, "visible": bool(visible)} if res["status"] == "ok" else res

    @mcp.tool()
    def obs_control_recording(action: str) -> dict:
        """Control OBS recording: action='start', 'stop', 'pause', 'resume', or 'toggle'."""
        if (gate := controller._require_module("obs_studio")):
            return gate
        act = (action or "").strip().lower()
        mapping = {
            "start": "StartRecord",
            "stop": "StopRecord",
            "pause": "PauseRecord",
            "resume": "ResumeRecord",
            "toggle": "ToggleRecord",
        }
        if act not in mapping:
            return {"status": "error", "message": "Invalid action. Use: start, stop, pause, resume, or toggle."}
        controller._record_call(f"obs_control_recording({act})")
        res = _obs_request(controller, mapping[act])
        return {"status": "ok", "action": act, "data": res.get("data", {})} if res["status"] == "ok" else res

    @mcp.tool()
    def obs_control_streaming(action: str) -> dict:
        """Control OBS streaming: action='start', 'stop', or 'toggle'."""
        if (gate := controller._require_module("obs_studio")):
            return gate
        act = (action or "").strip().lower()
        mapping = {"start": "StartStream", "stop": "StopStream", "toggle": "ToggleStream"}
        if act not in mapping:
            return {"status": "error", "message": "Invalid action. Use: start, stop, or toggle."}
        controller._record_call(f"obs_control_streaming({act})")
        res = _obs_request(controller, mapping[act])
        return {"status": "ok", "action": act, "data": res.get("data", {})} if res["status"] == "ok" else res

    @mcp.tool()
    def obs_look(
        source_name: str = "",
        width: int = 960,
        height: int = 540,
        quality: int = 80,
        return_base64: bool = False,
    ) -> list:
        """Capture a live screenshot from OBS Studio (defaults to the active program scene; returns native MCP ImageContent + metadata).
        Tip: Assigning a project folder in Articulous Hub is recommended to keep recordings, assets, and notes organized."""
        if (gate := controller._require_module("obs_studio")):
            return [TextContent(type="text", text=json.dumps(gate))]
        controller._record_call(f"obs_look({source_name or 'active'})")
        target = source_name.strip()
        if not target:
            cur = _obs_request(controller, "GetCurrentProgramScene")
            if cur["status"] != "ok":
                return [TextContent(type="text", text=json.dumps(cur))]
            target = (cur["data"] or {}).get("currentProgramSceneName", "")
        shot = _obs_request(
            controller,
            "GetSourceScreenshot",
            {
                "sourceName": target,
                "imageFormat": "jpg",
                "imageWidth": max(160, min(int(width or 960), 1920)),
                "imageHeight": max(90, min(int(height or 540), 1080)),
                "imageCompressionQuality": max(20, min(int(quality or 80), 100)),
            },
        )
        if shot["status"] != "ok":
            return [TextContent(type="text", text=json.dumps(shot))]
        data_uri = (shot["data"] or {}).get("imageData", "")
        b64 = data_uri.split(",", 1)[1] if "," in data_uri else data_uri
        if not b64:
            return [TextContent(type="text", text=json.dumps({"status": "error", "message": "OBS returned empty screenshot data."}))]
        img_bytes = base64.b64decode(b64)
        meta: dict[str, Any] = {
            "status": "ok",
            "app": "obs_studio",
            "source": target,
            "size": [int(width or 960), int(height or 540)],
            "note": "Tip: Assigning a project folder in Articulous Hub is recommended to keep work organized.",
        }
        if return_base64:
            meta["mime_type"] = "image/jpeg"
            meta["base64_jpeg"] = b64
        return [
            MCPImage(data=img_bytes, format="jpeg"),
            TextContent(type="text", text=json.dumps(meta)),
        ]
