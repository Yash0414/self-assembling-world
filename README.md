# SELF-ASSEMBLING WORLD

### A procedural isometric city simulation built with Python and Pygame.

Watch a city assemble itself from an empty grid into a living isometric world.

[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/Pygame-CE-green)](https://pyga.me/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/Yash0414/self-assembling-world?style=social)](https://github.com/Yash0414/self-assembling-world)

---


## Demo

### Watch the city come alive

<p align="center">
  <img src="assets/demo.gif" width="100%" alt="Self-Assembling World Animation">
</p>

## Screenshots

### Day Mode

<p align="center">
  <img src="assets/day-preview.png" width="100%" alt="Self-Assembling World - Day Mode">
</p>

### Night Mode

<p align="center">
  <img src="assets/night-preview.png" width="100%" alt="Self-Assembling World - Night Mode">
</p>


## About the Project

Self-Assembling World is a procedural city simulation that generates an animated isometric environment using Python.

The world is built using procedural generation techniques, with roads, buildings, rivers, traffic, lighting and interactive elements.

The goal is to combine programming, algorithms and creative visual simulation into one interactive experience.

## Features

- **Procedural City Generation:** Build cities using Wave Function Collapse (WFC).
- **River Generation:** Procedurally generate and reroute rivers.
- **Animated Construction:** Watch the city assemble progressively.
- **Isometric Rendering:** Render a stylized isometric world.
- **Dynamic Lighting:** Day and night lighting transitions.
- **Traffic Simulation:** Animated traffic elements.
- **Interactive Camera:** Smooth zoom, pan and camera reset.
- **Interactive World:** Place landmarks and bridges.
- **Synthesized Audio:** Procedurally generated sound effects.
- **Reel Recording:** Export vertical 1080 × 1920 MP4 videos with audio.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Pygame CE | Graphics and simulation |
| NumPy | Numerical operations |
| ImageIO FFmpeg | Video recording |

## Getting Started

### Requirements

- Python 3.12 recommended
- Windows, macOS or Linux
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Yash0414/self-assembling-world.git
cd self-assembling-world
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Run the simulation

```bash
python main.py
```

## Controls

| Key / Input | Action |
|---|---|
| Mouse Wheel | Zoom in / out |
| Middle Mouse Drag | Pan camera |
| HOME | Reset camera |
| Left Click | Place landmark / bridge |
| Right Click | Reroute river |
| N | Generate a new city |
| SPACE | Pause / Resume |
| L | Toggle day / night |
| S | Take screenshot |
| M | Mute / Unmute audio |
| V | Record vertical MP4 Reel |
| ESC | Quit |

## Project Structure

```text
self-assembling-world/
│
├── audio/
│   └── sound_engine.py
│
├── engine/
│   ├── river_generator.py
│   ├── tiles.py
│   └── wfc.py
│
├── recording/
│   └── video_recorder.py
│
├── rendering/
│   ├── camera.py
│   ├── geometry.py
│   └── sprites.py
│
├── simulation/
│   └── world.py
│
├── tests/
│   └── test_engine.py
│
├── config.py
├── main.py
├── requirements.txt
└── README.md
```

## Future Improvements

- More building and road variations
- Enhanced environmental effects
- Improved procedural world generation
- More interactive simulation elements

## Contributing

Contributions, suggestions and bug reports are welcome.

1. Fork this repository.
2. Create a new branch.
3. Make your changes.
4. Submit a Pull Request.

If you find a bug, please open an issue with steps to reproduce it.


## Creator

**Yash Ghormade**

Building projects at the intersection of robotics, programming and creative technology.

- Instagram: [@build_with_yaash](https://www.instagram.com/build_with_yaash/)
- GitHub: [@Yash0414](https://github.com/Yash0414)

If you find this project interesting, consider giving it a star on GitHub.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

**Explore. Build. Experiment.**
