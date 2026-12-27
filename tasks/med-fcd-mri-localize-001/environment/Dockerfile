FROM python:3.11-slim

RUN pip install --no-cache-dir numpy pillow opencv-python-headless scipy

WORKDIR /workspace
COPY assets/P1/ /workspace/P1/
COPY assets/P2/ /workspace/P2/
COPY assets/P3/ /workspace/P3/
COPY assets/P4/ /workspace/P4/

CMD ["sleep", "infinity"]
