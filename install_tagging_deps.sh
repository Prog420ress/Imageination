#!/bin/bash
# Installation script for image tagging pipeline

echo "=== Image Tagging Pipeline Installation ==="
echo ""
echo "Installing Python dependencies..."
echo "This may take a few minutes..."
echo ""

# Create virtual environment (optional but recommended)
# python3 -m venv tagging_env
# source tagging_env/bin/activate  # On Windows: tagging_env\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install pillow numpy opencv-python onnx onnxruntime tqdm
pip install huggingface-hub transformers torch torchvision

echo ""
echo "Downloading wd14-tagger model (this is ~1.5GB, will take a few minutes)..."
python3 << 'PYTHON'
import os
from huggingface_hub import snapshot_download

# Download wd14-tagger model
print("Downloading wd14-tagger-v3 model...")
model_path = snapshot_download(
    repo_id="SmilingWolf/wd-v1_4-convnext-tagger-v2",
    local_dir="./models/wd14-tagger"
)
print(f"✅ Model downloaded to: {model_path}")

PYTHON

echo ""
echo "✅ Installation complete!"
echo ""
echo "Models are stored in: ./models/wd14-tagger"
echo "Ready to use the tagging scripts!"
