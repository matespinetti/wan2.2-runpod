"""
RunPod Handler for Wan 2.2 Text-to-Video Generation
Assumes model is pre-downloaded in /workspace/models
"""

import runpod
import torch
import base64
import os
from diffusers import DiffusionPipeline
from diffusers.utils import export_to_video

# Set cache to network volume
os.environ['HF_HOME'] = '/runpod-volume/'
os.environ['TRANSFORMERS_CACHE'] = '/runpod-volume/'

# Global model variable
pipe = None
device = "cuda" if torch.cuda.is_available() else "cpu"

# Default negative prompt
DEFAULT_NEGATIVE_PROMPT = "色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走"

def load_model():
    """Load Wan 2.2 model from network volume"""
    global pipe
    
    if pipe is not None:
        print("✅ Model already loaded")
        return pipe
    
    print("=" * 60)
    print("🔄 Loading Wan 2.2 T2V from network volume...")
    print("=" * 60)
    
    try:
        # Load from pre-downloaded model in network volume
        pipe = DiffusionPipeline.from_pretrained(
            "Wan-AI/Wan2.2-T2V-A14B-Diffusers",
            torch_dtype=torch.bfloat16,
            device_map="cuda",
            local_files_only=True  # Important: use cached files only
        )
        
        print("✅ Model loaded successfully!")
        return pipe
        
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        # Try without local_files_only as fallback
        print("⚠️  Trying to download model (this will be slow)...")
        pipe = DiffusionPipeline.from_pretrained(
            "Wan-AI/Wan2.2-T2V-A14B-Diffusers",
            torch_dtype=torch.bfloat16,
            device_map="cuda"
        )
        return pipe


def handler(job):
    """
    Handler function for video generation
    
    Input:
    {
        "input": {
            "prompt": "Your prompt here",
            "negative_prompt": "Optional",
            "resolution": "720p",  # "480p" or "720p"
            "num_inference_steps": 40,
            "guidance_scale": 4.0,
            "num_frames": 81,
            "fps": 16,
            "seed": null
        }
    }
    """
    try:
        global pipe
        if pipe is None:
            pipe = load_model()
        
        job_input = job["input"]
        prompt = job_input.get("prompt")
        
        if not prompt:
            return {"error": "No prompt provided"}
        
        # Get parameters
        negative_prompt = job_input.get("negative_prompt", DEFAULT_NEGATIVE_PROMPT)
        resolution = job_input.get("resolution", "720p")
        num_inference_steps = job_input.get("num_inference_steps", 40)
        guidance_scale = job_input.get("guidance_scale", 4.0)
        num_frames = job_input.get("num_frames", 81)
        fps = job_input.get("fps", 16)
        seed = job_input.get("seed")
        
        # Set resolution
        if resolution == "720p":
            width, height = 1280, 720
        elif resolution == "480p":
            width, height = 854, 480
        else:
            return {"error": f"Invalid resolution: {resolution}"}
        
        # Set seed
        if seed:
            torch.manual_seed(seed)
            torch.cuda.manual_seed(seed)
        
        print(f"🎬 Generating: {prompt[:50]}...")
        print(f"📐 {width}x{height}, {num_inference_steps} steps")
        
        # Generate video
        output = pipe(
            prompt=prompt,
            negative_prompt=negative_prompt,
            height=height,
            width=width,
            num_frames=num_frames,
            guidance_scale=guidance_scale,
            num_inference_steps=num_inference_steps
        ).frames[0]
        
        # Export to video
        temp_path = "/tmp/video.mp4"
        export_to_video(output, temp_path, fps=fps)
        
        # Read and encode
        with open(temp_path, "rb") as f:
            video_data = f.read()
        
        video_base64 = base64.b64encode(video_data).decode('utf-8')
        os.remove(temp_path)
        
        print(f"✅ Video generated! Duration: {num_frames/fps:.1f}s")
        
        return {
            "video_base64": video_base64,
            "metadata": {
                "resolution": f"{width}x{height}",
                "duration": num_frames / fps,
                "fps": fps,
                "prompt": prompt
            }
        }
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


if __name__ == "__main__":
    print("🚀 Wan 2.2 T2V Worker Starting...")
    runpod.serverless.start({"handler": handler})