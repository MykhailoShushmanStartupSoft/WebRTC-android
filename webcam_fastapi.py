import argparse
import asyncio
import json
import logging
import os
import platform
import ssl
import subprocess
from typing import Optional

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from aiortc import (
    MediaStreamTrack,
    RTCPeerConnection,
    RTCRtpSender,
    RTCSessionDescription,
)
from aiortc.contrib.media import MediaPlayer, MediaRelay
import uvicorn

ROOT = os.path.dirname(__file__)

pcs = set()
relay = None
webcam = None

app = FastAPI(title="WebRTC Emulator Controller")

# Global configuration - will be set by command line args
config = {
    "play_from": None,
    "play_without_decoding": False,
    "audio_codec": None,
    "video_codec": None,
    "target_resolution": (1080, 2424)
}

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"WebSocket connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        print(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                print(f"Error broadcasting to WebSocket: {e}")
                # Remove broken connections
                if connection in self.active_connections:
                    self.active_connections.remove(connection)

manager = ConnectionManager()

def create_local_tracks(
    play_from: str, decode: bool
) -> tuple[Optional[MediaStreamTrack], Optional[MediaStreamTrack]]:
    global relay, webcam

    if play_from:
        # If a file name was given, play from that file.
        player = MediaPlayer(play_from, decode=decode)
        return player.audio, player.video
    else:
        # Otherwise, play from the system's default webcam or emulator stream.
        #
        # In order to serve the same webcam to multiple users we make use of
        # a `MediaRelay`. The webcam will stay open, so it is our responsability
        # to stop the webcam when the application shuts down in `on_shutdown`.
        target_width, target_height = config["target_resolution"]
        options = {
            "framerate": "30", 
            "video_size": f"{target_width}x{target_height}"
        }
        
        if relay is None:
            # Try to connect to emulator stream first, fallback to webcam
            try:
                webcam = MediaPlayer("tcp://127.0.0.1:8888", format="mpegts")
                print(f"Connected to emulator stream at {target_width}x{target_height}")
            except Exception as e:
                print(f"Failed to connect to emulator stream: {e}")
                # Fallback to webcam
                webcam = MediaPlayer("video=default", format="dshow", options=options)
                print(f"Using webcam as fallback at {target_width}x{target_height}")
            relay = MediaRelay()
        return None, relay.subscribe(webcam.video)


def force_codec(pc: RTCPeerConnection, sender: RTCRtpSender, forced_codec: str) -> None:
    kind = forced_codec.split("/")[0]
    codecs = RTCRtpSender.getCapabilities(kind).codecs
    transceiver = next(t for t in pc.getTransceivers() if t.sender == sender)
    transceiver.setCodecPreferences(
        [codec for codec in codecs if codec.mimeType == forced_codec]
    )


def validate_coordinates(x: int, y: int) -> tuple[int, int]:
    """Validate and clamp coordinates to target resolution"""
    target_width, target_height = config["target_resolution"]
    
    # Clamp coordinates to valid range
    clamped_x = max(0, min(x, target_width - 1))
    clamped_y = max(0, min(y, target_height - 1))
    
    # Log if coordinates were clamped
    if x != clamped_x or y != clamped_y:
        print(f"Coordinates clamped: ({x}, {y}) -> ({clamped_x}, {clamped_y})")
    
    return clamped_x, clamped_y


def inject_touch(x: int, y: int, action: str = "tap") -> bool:
    """Inject touch event into emulator using ADB"""
    # Validate coordinates
    x, y = validate_coordinates(x, y)
    target_width, target_height = config["target_resolution"]
    
    try:
        print(f"Injecting touch: x={x}, y={y}, action={action} (resolution: {target_width}x{target_height})")
        
        if action == "tap":
            # Method 1: Try the standard tap command
            adb_cmd = ["adb", "shell", "input", "tap", str(x), str(y)]
            result = subprocess.run(adb_cmd, capture_output=True, text=True, check=True, timeout=10)
            print(f"Touch injection result: {result.stdout.strip()}")
            return True
            
        elif action == "down":
            # Touch down event
            adb_cmd = ["adb", "shell", "input", "touchscreen", "down", str(x), str(y)]
            result = subprocess.run(adb_cmd, capture_output=True, text=True, check=True, timeout=10)
            print(f"Touch down injection result: {result.stdout.strip()}")
            return True
            
        elif action == "move":
            # Touch move event
            adb_cmd = ["adb", "shell", "input", "touchscreen", "move", str(x), str(y)]
            result = subprocess.run(adb_cmd, capture_output=True, text=True, check=True, timeout=10)
            print(f"Touch move injection result: {result.stdout.strip()}")
            return True
            
        elif action == "up":
            # Touch up event
            adb_cmd = ["adb", "shell", "input", "touchscreen", "up", str(x), str(y)]
            result = subprocess.run(adb_cmd, capture_output=True, text=True, check=True, timeout=10)
            print(f"Touch up injection result: {result.stdout.strip()}")
            return True
            
        else:
            print(f"Unknown touch action: {action}")
            return False
        
    except subprocess.CalledProcessError as e:
        print(f"Touch injection failed: {e}")
        print(f"Return code: {e.returncode}")
        print(f"Stderr: {e.stderr}")
        
        # Fallback: Try alternative touch commands
        try:
            if action == "tap":
                adb_cmd = ["adb", "shell", "input", "touchscreen", "tap", str(x), str(y)]
            elif action == "down":
                adb_cmd = ["adb", "shell", "input", "touchscreen", "down", str(x), str(y)]
            elif action == "move":
                adb_cmd = ["adb", "shell", "input", "touchscreen", "move", str(x), str(y)]
            elif action == "up":
                adb_cmd = ["adb", "shell", "input", "touchscreen", "up", str(x), str(y)]
            else:
                return False
                
            result = subprocess.run(adb_cmd, capture_output=True, text=True, check=True, timeout=10)
            print(f"Alternative touch injection result: {result.stdout.strip()}")
            return True
        except subprocess.CalledProcessError as e2:
            print(f"Alternative touch injection also failed: {e2}")
            return False
            
    except Exception as e:
        print(f"Unexpected error in touch injection: {e}")
        return False


@app.get("/", response_class=HTMLResponse)
async def index():
    """Serve the main HTML page"""
    with open(os.path.join(ROOT, "index.html"), "r") as f:
        content = f.read()
    return HTMLResponse(content=content)


@app.get("/client.js")
async def javascript():
    """Serve the JavaScript client code"""
    with open(os.path.join(ROOT, "client.js"), "r") as f:
        content = f.read()
    return HTMLResponse(content=content, media_type="application/javascript")


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time communication"""
    await manager.connect(websocket)
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message = json.loads(data)
            
            print(f"Received WebSocket message: {message}")
            
            # Handle different message types
            if message.get("type") == "touch":
                x = message.get("x", 0)
                y = message.get("y", 0)
                action = message.get("action", "tap")
                
                # Inject touch into emulator
                success = inject_touch(x, y, action)
                
                # Send response back to client
                response = {
                    "type": "touch_response",
                    "success": success,
                    "action": action,
                    "x": x,
                    "y": y,
                    "message": f"Touch {action} {'successful' if success else 'failed'}"
                }
                
                await manager.send_personal_message(json.dumps(response), websocket)
                
            elif message.get("type") == "ping":
                # Respond to ping with pong
                response = {
                    "type": "pong",
                    "timestamp": asyncio.get_event_loop().time()
                }
                await manager.send_personal_message(json.dumps(response), websocket)
                
            elif message.get("type") == "get_resolution":
                # Send current resolution info
                target_width, target_height = config["target_resolution"]
                response = {
                    "type": "resolution_info",
                    "width": target_width,
                    "height": target_height,
                    "resolution": f"{target_width}x{target_height}"
                }
                await manager.send_personal_message(json.dumps(response), websocket)
                
            else:
                # Unknown message type
                response = {
                    "type": "error",
                    "message": f"Unknown message type: {message.get('type')}"
                }
                await manager.send_personal_message(json.dumps(response), websocket)
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket)


@app.post("/offer")
async def offer(request: Request):
    """Handle WebRTC offer and return answer"""
    params = await request.json()
    offer = RTCSessionDescription(sdp=params["sdp"], type=params["type"])

    pc = RTCPeerConnection()
    pcs.add(pc)

    @pc.on("connectionstatechange")
    async def on_connectionstatechange() -> None:
        print("Connection state is %s" % pc.connectionState)
        if pc.connectionState == "failed":
            await pc.close()
            pcs.discard(pc)

    # open media source
    audio, video = create_local_tracks(
        config["play_from"], decode=not config["play_without_decoding"]
    )

    if audio:
        audio_sender = pc.addTrack(audio)
        if config["audio_codec"]:
            force_codec(pc, audio_sender, config["audio_codec"])
        elif config["play_without_decoding"]:
            raise Exception("You must specify the audio codec using --audio-codec")

    if video:
        video_sender = pc.addTrack(video)
        if config["video_codec"]:
            force_codec(pc, video_sender, config["video_codec"])
        elif config["play_without_decoding"]:
            raise Exception("You must specify the video codec using --video-codec")

    await pc.setRemoteDescription(offer)

    answer = await pc.createAnswer()
    await pc.setLocalDescription(answer)

    return {
        "sdp": pc.localDescription.sdp,
        "type": pc.localDescription.type
    }


@app.post("/click")
async def handle_click(request: Request):
    """Handle click events for emulator control (legacy HTTP endpoint)"""
    try:
        data = await request.json()
        x = data.get("x", 0)
        y = data.get("y", 0)
        
        target_width, target_height = config["target_resolution"]
        print(f"Received HTTP click event: x={x}, y={y} (target: {target_width}x{target_height})")
        
        # Inject touch into emulator
        success = inject_touch(x, y, "tap")
        
        return JSONResponse({
            "success": success,
            "message": "Touch injected successfully" if success else "Failed to inject touch",
            "resolution": f"{target_width}x{target_height}"
        })
        
    except Exception as e:
        print(f"Error handling click event: {e}")
        return JSONResponse({
            "success": False,
            "message": f"Error: {str(e)}"
        }, status_code=500)


@app.post("/touch")
async def handle_touch(request: Request):
    """Handle touch events for emulator control (legacy HTTP endpoint)"""
    try:
        data = await request.json()
        x = data.get("x", 0)
        y = data.get("y", 0)
        action = data.get("action", "tap")
        
        target_width, target_height = config["target_resolution"]
        print(f"Received HTTP touch event: x={x}, y={y}, action={action} (target: {target_width}x{target_height})")
        
        # Inject touch into emulator
        success = inject_touch(x, y, action)
        
        return JSONResponse({
            "success": success,
            "message": f"Touch {action} injected successfully" if success else f"Failed to inject touch {action}",
            "resolution": f"{target_width}x{target_height}"
        })
        
    except Exception as e:
        print(f"Error handling touch event: {e}")
        return JSONResponse({
            "success": False,
            "message": f"Error: {str(e)}"
        }, status_code=500)


@app.get("/resolution")
async def get_resolution():
    """Get current target resolution"""
    target_width, target_height = config["target_resolution"]
    return JSONResponse({
        "width": target_width,
        "height": target_height,
        "resolution": f"{target_width}x{target_height}"
    })


@app.on_event("shutdown")
async def on_shutdown():
    """Clean up resources on shutdown"""
    # Close peer connections.
    coros = [pc.close() for pc in pcs]
    await asyncio.gather(*coros)
    pcs.clear()

    # If a shared webcam was opened, stop it.
    if webcam is not None:
        webcam.video.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="WebRTC emulator controller")
    parser.add_argument("--cert-file", help="SSL certificate file (for HTTPS)")
    parser.add_argument("--key-file", help="SSL key file (for HTTPS)")
    parser.add_argument("--play-from", help="Read the media from a file and sent it.")
    parser.add_argument(
        "--play-without-decoding",
        help=(
            "Read the media without decoding it (experimental). "
            "For now it only works with an MPEGTS container with only H.264 video."
        ),
        action="store_true",
    )
    parser.add_argument(
        "--host", default="0.0.0.0", help="Host for HTTP server (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port", type=int, default=8080, help="Port for HTTP server (default: 8080)"
    )
    parser.add_argument("--verbose", "-v", action="count")
    parser.add_argument(
        "--audio-codec", help="Force a specific audio codec (e.g. audio/opus)"
    )
    parser.add_argument(
        "--video-codec", help="Force a specific video codec (e.g. video/H264)"
    )
    parser.add_argument(
        "--resolution", default="1080x2424", help="Target resolution (default: 1080x2424)"
    )

    args = parser.parse_args()

    # Parse resolution
    try:
        width, height = map(int, args.resolution.split('x'))
        config["target_resolution"] = (width, height)
        print(f"Target resolution set to: {width}x{height}")
    except ValueError:
        print(f"Invalid resolution format: {args.resolution}. Using default: 1080x2424")
        config["target_resolution"] = (1080, 2424)

    # Set global configuration
    config["play_from"] = args.play_from
    config["play_without_decoding"] = args.play_without_decoding
    config["audio_codec"] = args.audio_codec
    config["video_codec"] = args.video_codec

    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)

    # SSL configuration
    ssl_keyfile = args.key_file if args.cert_file else None
    ssl_certfile = args.cert_file if args.cert_file else None

    uvicorn.run(
        "webcam_fastapi:app",
        host=args.host,
        port=args.port,
        ssl_keyfile=ssl_keyfile,
        ssl_certfile=ssl_certfile,
        reload=False
    ) 