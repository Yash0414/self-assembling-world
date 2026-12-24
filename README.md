# Self-Assembling World

Procedural isometric city simulation using Wave Function Collapse, river routing, animated construction, traffic, day/night lighting, synthesized audio, camera zoom/pan, and vertical Reel recording.

## Windows setup (PowerShell)

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again.

## Controls
- Mouse wheel: smooth zoom in/out (cursor anchored)
- Middle mouse drag: pan
- HOME: reset camera
- Left click: place landmark / bridge on river
- Right click: reroute river through clicked area
- N: generate new city
- SPACE: pause/resume
- L: day/night
- S: screenshot in `output/`
- M: mute/unmute
- V: record a 1080x1920 MP4 Reel with synthesized audio
- ESC: quit

Recording uses `imageio-ffmpeg`; it is included in requirements. Regular simulation does not require recording to be used.

## Notes
The desktop camera affects only the live preview. Reel recording renders the full vertical composition independently, so zoom/pan will not crop the exported video.
