#!/usr/bin/env python3
import base64
import hashlib
import json
import socket
import subprocess
import sys
import time
from pathlib import Path

CONFIG = Path.home() / ".var/app/com.obsproject.Studio/config/obs-studio/plugin_config/obs-websocket/config.json"
LAUNCHER = Path.home() / ".local/bin/content-studio-record"


def connect_obs():
    import websocket

    config = json.loads(CONFIG.read_text())
    ws = websocket.create_connection(
        f"ws://127.0.0.1:{config.get('server_port', 4455)}",
        timeout=1.5,
    )
    hello = json.loads(ws.recv())["d"]
    identify = {"rpcVersion": 1}
    if "authentication" in hello:
        auth = hello["authentication"]
        secret = base64.b64encode(
            hashlib.sha256((config["server_password"] + auth["salt"]).encode()).digest()
        ).decode()
        identify["authentication"] = base64.b64encode(
            hashlib.sha256((secret + auth["challenge"]).encode()).digest()
        ).decode()
    ws.send(json.dumps({"op": 1, "d": identify}))
    if json.loads(ws.recv()).get("op") != 2:
        ws.close()
        raise RuntimeError("OBS authentication failed")
    return ws


def request(ws, request_type):
    request_id = str(time.time_ns())
    ws.send(json.dumps({"op": 6, "d": {"requestType": request_type, "requestId": request_id}}))
    while True:
        message = json.loads(ws.recv())
        if message.get("op") == 7 and message["d"].get("requestId") == request_id:
            data = message["d"]
            if not data["requestStatus"]["result"]:
                raise RuntimeError(data["requestStatus"].get("comment", request_type))
            return data.get("responseData", {})


def status():
    try:
        ws = connect_obs()
        recording = request(ws, "GetRecordStatus")["outputActive"]
        ws.close()
        result = {
            "text": "● REC" if recording else "● OBS",
            "tooltip": "Click to stop recording" if recording else "Click to start recording",
            "class": "recording" if recording else "ready",
        }
    except Exception:
        result = {"text": "● OBS", "tooltip": "OBS is closed", "class": "closed"}
    print(json.dumps(result))


def toggle():
    try:
        ws = connect_obs()
    except Exception:
        subprocess.Popen([str(LAUNCHER)], start_new_session=True)
        deadline = time.monotonic() + 45
        while time.monotonic() < deadline:
            time.sleep(1)
            try:
                ws = connect_obs()
                request(ws, "StartRecord")
                ws.close()
                subprocess.run(["notify-send", "Content Studio", "Recording started"], check=False)
                return
            except Exception:
                continue
        subprocess.run(
            ["notify-send", "Content Studio", "OBS did not become ready. Check that it opened successfully."],
            check=False,
        )
        return

    active = request(ws, "GetRecordStatus")["outputActive"]
    request(ws, "StopRecord" if active else "StartRecord")
    ws.close()
    subprocess.run(
        ["notify-send", "Content Studio", "Recording saved" if active else "Recording started"],
        check=False,
    )


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"status", "toggle"}:
        raise SystemExit("Usage: waybar-obs.py status|toggle")
    status() if sys.argv[1] == "status" else toggle()
