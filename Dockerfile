# Nova AI Companion — containerized (MLOps polish)
# Note: Nova is a PyQt5 desktop GUI app. For headless/server runs you may
# need X11 forwarding or a virtual display (e.g. xvfb).

FROM python:3.11-slim

# GUI + audio deps for PyQt5 / PyAudio / edge-tts
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libxkbcommon-x11-0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 \
    libxcb-randr0 libxcb-render-util0 libxcb-shape0 libxcb-xinerama0 \
    libxcb-xfixes0 libxcb-cursor0 portaudio19-dev xvfb \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run under a virtual display so the GUI app can start headlessly
CMD ["xvfb-run", "-a", "python", "main.py"]
