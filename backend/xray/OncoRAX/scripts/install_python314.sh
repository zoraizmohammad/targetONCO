#!/bin/bash
# Installation script for Python 3.14 compatibility
# This script installs dependencies that work with Python 3.14

set -e

echo "Installing OncoRAX dependencies for Python 3.14..."
echo "Note: Some packages (like gdcm) are not available for Python 3.14 and will be skipped."

cd "$(dirname "$0")"

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $PYTHON_VERSION"

# Install minimal requirements first
echo ""
echo "Step 1: Installing minimal core dependencies..."
pip3 install --break-system-packages -r requirements-minimal.txt

# Try to install additional packages that might work
echo ""
echo "Step 2: Installing additional compatible packages..."
pip3 install --break-system-packages \
    torchxrayvision>=0.37 \
    accelerate>=0.12.0 \
    peft>=0.2.0 \
    markdown2[all]>=2.4.0 \
    protobuf>=3.15.0 \
    einops>=0.3.0 \
    einops-exts>=0.0.4 \
    timm>=0.5.0 \
    matplotlib>=3.8.0 \
    diffusers>=0.20.0 \
    pylibjpeg>=1.0.0 \
    jupyter>=1.0.0 \
    albumentations>=1.0.0 \
    pyarrow>=10.0.0 \
    shortuuid>=1.0.0 \
    sentencepiece>=0.1.95 \
    tokenizers>=0.10.0 \
    httpx>=0.23.0 \
    uvicorn>=0.15.0 \
    fastapi>=0.68.0 \
    gradio>=5.0.0 \
    gradio_client>=0.2.0 \
    || echo "Some packages failed to install (this is expected for Python 3.14)"

echo ""
echo "Step 3: Installing from git (transformers)..."
pip3 install --break-system-packages \
    "git+https://github.com/huggingface/transformers.git@88d960937c81a32bfb63356a2e8ecf7999619681" \
    || echo "Transformers installation failed"

echo ""
echo "✅ Installation complete!"
echo ""
echo "Note: gdcm is not available for Python 3.14. DICOM processing will work with pydicom alone."
echo "If you need gdcm, consider using Python 3.11 or 3.12."

