FROM python:3.12-slim

RUN pip install --no-cache-dir numpy opencv-python-headless scipy

WORKDIR /workspace
COPY assets/input.mp4 /workspace/input.mp4

CMD ["sleep", "infinity"]
