# Use NVIDIA CUDA base image with Python 3.11
FROM nvidia/cuda:12.1.0-cudnn8-devel-ubuntu22.04

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# Install Python and dependencies
RUN apt-get update && apt-get install -y \
    python3.11 \
    python3-pip \
    git \
    wget \
    ffmpeg \
    libsm6 \
    libxext6 \
    libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip
RUN python3.11 -m pip install --upgrade pip

# Set working directory
WORKDIR /app

# Install PyTorch with CUDA support (torch >= 2.4.0 required)
RUN pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Install diffusers from main branch (required for Wan 2.2)
RUN pip install git+https://github.com/huggingface/diffusers

# Install other required packages
RUN pip install \
    transformers \
    accelerate \
    safetensors \
    sentencepiece \
    protobuf \
    runpod

# Copy handler file
COPY rp_handler.py /app/
ENV HF_HOME="/runpod-volume/"
ENV TRANSFORMERS_CACHE="/runpod-volume/"

# Set the entrypoint
CMD ["python3.11", "-u", "rp_handler.py"]
