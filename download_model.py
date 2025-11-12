#!/usr/bin/env python3
"""
Helper script to download Wan 2.2 T2V model to RunPod network volume
Run this script in a RunPod pod with the network volume attached

Usage:
    python3 download_model.py
"""

import os
import sys
from pathlib import Path

def main():
    print("=" * 70)
    print("Wan 2.2 T2V Model Downloader for RunPod Network Volume")
    print("=" * 70)
    print()
    
    # Check if we're in the right location
    expected_path = Path("/workspace/models")
    
    if not expected_path.exists():
        print("⚠️  Warning: /workspace/models does not exist")
        print("Creating directory...")
        expected_path.mkdir(parents=True, exist_ok=True)
    
    os.chdir(expected_path)
    print(f"✅ Working directory: {os.getcwd()}")
    print()
    
    # Check for required packages
    print("Checking for required packages...")
    try:
        import torch
        import diffusers
        import transformers
        print("✅ All required packages found")
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("\nPlease install required packages:")
        print("pip install torch diffusers transformers accelerate safetensors")
        sys.exit(1)
    
    print()
    print("-" * 70)
    print("Starting model download...")
    print("This will take 20-40 minutes (~50GB download)")
    print("-" * 70)
    print()
    
    save_path = expected_path / "Wan2.2-T2V-A14B-Diffusers"
    
    if save_path.exists():
        print(f"⚠️  Model directory already exists at: {save_path}")
        response = input("Delete and re-download? (y/n): ")
        if response.lower() != 'y':
            print("Exiting...")
            sys.exit(0)
        else:
            import shutil
            print("Removing existing model...")
            shutil.rmtree(save_path)
    
    try:
        from diffusers import WanPipeline, AutoencoderKLWan
        
        print("\n[1/2] Downloading VAE...")
        print("-" * 70)
        vae = AutoencoderKLWan.from_pretrained(
            "Wan-AI/Wan2.2-T2V-A14B-Diffusers",
            subfolder="vae",
            torch_dtype=torch.float32,
            cache_dir="/tmp/cache"
        )
        print("✅ VAE downloaded")
        
        print("\n[2/2] Downloading full pipeline...")
        print("-" * 70)
        pipe = WanPipeline.from_pretrained(
            "Wan-AI/Wan2.2-T2V-A14B-Diffusers",
            vae=vae,
            torch_dtype=torch.bfloat16,
            cache_dir="/tmp/cache"
        )
        print("✅ Pipeline downloaded")
        
        print(f"\nSaving model to {save_path}...")
        pipe.save_pretrained(str(save_path))
        
        print()
        print("=" * 70)
        print("✅ Model downloaded and saved successfully!")
        print("=" * 70)
        print()
        print(f"Location: {save_path}")
        print()
        
        # Verify
        print("Verifying installation...")
        if not save_path.exists():
            print("❌ Error: Model directory not found after save!")
            sys.exit(1)
        
        # Check for essential files
        essential_files = [
            "model_index.json",
            "scheduler",
            "text_encoder",
            "transformer",
            "vae"
        ]
        
        missing_files = []
        for file in essential_files:
            file_path = save_path / file
            if not file_path.exists():
                missing_files.append(file)
        
        if missing_files:
            print(f"⚠️  Warning: Missing files/directories: {', '.join(missing_files)}")
        else:
            print("✅ All essential files present")
        
        # Check size
        import subprocess
        result = subprocess.run(
            ["du", "-sh", str(save_path)],
            capture_output=True,
            text=True
        )
        size = result.stdout.split()[0]
        print(f"✅ Model size: {size}")
        
        print()
        print("=" * 70)
        print("Next steps:")
        print("=" * 70)
        print("1. Terminate this temporary pod")
        print("2. Keep the network volume (it persists)")
        print("3. Deploy your serverless endpoint with volume attached")
        print("4. Mount volume at: /runpod-volume")
        print()
        print("The model will be accessible at:")
        print(f"  /runpod-volume/models/Wan2.2-T2V-A14B-Diffusers")
        print()
        
    except Exception as e:
        print()
        print("=" * 70)
        print("❌ Error during download:")
        print("=" * 70)
        print(str(e))
        print()
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
