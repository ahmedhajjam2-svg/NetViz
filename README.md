# NetViz — Real-Time Network Traffic Monitor and Visualizer

NetViz is a Python desktop application for real-time network traffic monitoring, packet parsing, and geographic visualization.

## Quick Start (One-Click on Windows)

1. **Download or clone** this repository:
   ```bash
   git clone https://github.com/ahmedhajjam2-svg/NetViz.git
   ```
   *(Or click **Code → Download ZIP** on GitHub and extract it.)*
2. **Double-click `run.bat`** — it will automatically set up the Python virtual environment, install dependencies from `requirements.txt`, and launch NetViz.

## Manual Setup

```bash
git clone https://github.com/ahmedhajjam2-svg/NetViz.git
cd NetViz
python -m venv env
env\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Prerequisites

- **Python 3.10+**
- **Wireshark / TShark** installed and available on your system `PATH` (used for live packet capture).
