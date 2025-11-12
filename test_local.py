#!/usr/bin/env python3
"""
Local test script for Wan 2.2 T2V handler
Run this to test your handler before deploying to RunPod
"""

import json
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

def test_handler():
    """Test the handler locally"""
    print("=" * 60)
    print("Testing Wan 2.2 T2V Handler Locally")
    print("=" * 60)
    print()
    
    # Import handler
    print("Importing handler...")
    try:
        from rp_handler import handler
    except ImportError as e:
        print(f"❌ Failed to import handler: {e}")
        print("\nMake sure you have installed all dependencies:")
        print("pip install -r requirements.txt")
        print("pip install git+https://github.com/huggingface/diffusers")
        return
    
    print("✅ Handler imported successfully")
    print()
    
    # Load test input
    print("Loading test input...")
    try:
        with open("test_input.json", "r") as f:
            test_job = json.load(f)
    except FileNotFoundError:
        print("❌ test_input.json not found")
        return
    
    print("✅ Test input loaded")
    print(f"   Prompt: {test_job['input']['prompt'][:50]}...")
    print(f"   Resolution: {test_job['input']['resolution']}")
    print()
    
    # Run handler
    print("Running handler... (this will take several minutes)")
    print("-" * 60)
    
    try:
        result = handler(test_job)
    except Exception as e:
        print(f"\n❌ Handler failed with error: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("-" * 60)
    print()
    
    # Check result
    if "error" in result:
        print(f"❌ Handler returned error: {result['error']}")
        return
    
    if "video_base64" not in result:
        print("❌ No video_base64 in result")
        print(f"Result: {result}")
        return
    
    print("✅ Handler completed successfully!")
    print()
    print("Result metadata:")
    if "metadata" in result:
        for key, value in result["metadata"].items():
            print(f"   {key}: {value}")
    
    print()
    print(f"Video size: {len(result['video_base64'])} characters (base64)")
    
    # Save video
    import base64
    output_path = "test_output.mp4"
    
    print(f"\nSaving video to {output_path}...")
    try:
        video_data = base64.b64decode(result["video_base64"])
        with open(output_path, "wb") as f:
            f.write(video_data)
        print(f"✅ Video saved successfully! ({len(video_data)} bytes)")
        print(f"\nOpen {output_path} to view the generated video.")
    except Exception as e:
        print(f"❌ Failed to save video: {e}")
    
    print()
    print("=" * 60)
    print("Test completed!")
    print("=" * 60)


if __name__ == "__main__":
    test_handler()
