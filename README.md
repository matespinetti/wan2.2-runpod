# Wan 2.2 Text-to-Video RunPod Serverless Deployment

This repository contains everything needed to deploy Wan 2.2 T2V (A14B model) on RunPod Serverless using network volumes for optimal performance.

## Architecture Overview

This deployment uses **RunPod Network Volumes** to store the model:
- ✅ Model stored once on persistent network storage
- ✅ Fast loading (direct high-speed connection)
- ✅ Small Docker image (~5GB instead of ~55GB)
- ✅ Quick builds (5-10 minutes instead of 60 minutes)
- ✅ Easy model updates without rebuilding Docker image

## Model Overview

- **Model**: Wan2.2-T2V-A14B-Diffusers
- **Architecture**: MoE (Mixture of Experts) with 27B total parameters, 14B active
- **Output**: 5-second videos at 480p or 720p resolution
- **GPU Requirements**: 80GB+ VRAM (A100 80GB or H100 recommended)

## Files

- `rp_handler.py` - RunPod serverless handler (loads from network volume)
- `Dockerfile` - Container configuration (lightweight, no model included)
- `requirements.txt` - Python dependencies
- `test_input.json` - Sample input for testing
- `NETWORK_VOLUME_SETUP.md` - **START HERE**: Guide to set up network volume with model
- `DEPLOYMENT_GUIDE.md` - Complete deployment guide
- `CLIENT_SUMMARY.md` - Client-facing summary
- `QUICKSTART.md` - Quick reference guide

## Deployment Steps

### Prerequisites

**IMPORTANT**: Before building the Docker image, you must set up a network volume with the model pre-installed.

### Step 0: Set Up Network Volume (Required First!)

Follow the complete guide in **`NETWORK_VOLUME_SETUP.md`** to:
1. Create a RunPod network volume (100GB)
2. Spin up a temporary GPU pod
3. Download Wan 2.2 model to the volume (~50GB, 20-40 min)
4. Verify installation
5. Terminate the pod

This is a **one-time setup**. Once done, all your serverless workers will use this volume.

### 1. Build the Docker Image

**After completing network volume setup:**

```bash
docker build -t your-dockerhub-username/wan2.2-t2v:latest .
```

**This now only takes 5-10 minutes!** The model is not included in the image.

### 2. Push to Docker Registry

```bash
docker push your-dockerhub-username/wan2.2-t2v:latest
```

### 3. Deploy on RunPod

1. Go to [RunPod Serverless Console](https://www.runpod.io/console/serverless)
2. Click **"New Endpoint"**
3. Click **"Import from Docker Registry"**
4. Enter your Docker image: `docker.io/your-dockerhub-username/wan2.2-t2v:latest`
5. Configure endpoint settings:
   - **GPU Configuration**: Select **A100 80GB** or **H100** GPUs
   - **Max Workers**: Start with 1-2 (these are expensive GPUs)
   - **Idle Timeout**: Set to 5+ minutes (generation takes time)
   - **Execution Timeout**: Set to 600 seconds (10 minutes) minimum
   - **⚠️ CRITICAL - Storage**: 
     - Click **"+ Add Network Volume"**
     - Select your volume (from NETWORK_VOLUME_SETUP.md)
     - Mount path: **`/runpod-volume`** (must be exact)
6. Click **"Deploy Endpoint"**

## API Usage

### Request Format

```json
{
  "input": {
    "prompt": "Your text prompt describing the video",
    "negative_prompt": "Optional negative prompt (defaults to Chinese version)",
    "resolution": "720p",
    "num_inference_steps": 40,
    "guidance_scale": 4.0,
    "guidance_scale_2": 3.0,
    "num_frames": 81,
    "fps": 16,
    "seed": null
  }
}
```

### Parameters

- **prompt** (required): Text description of the video to generate
- **negative_prompt** (optional): Things to avoid in the video
- **resolution** (optional): "480p" (854x480) or "720p" (1280x720), default: "720p"
- **num_inference_steps** (optional): Number of denoising steps, default: 40
- **guidance_scale** (optional): Guidance scale for generation, default: 4.0
- **guidance_scale_2** (optional): Second guidance scale, default: 3.0
- **num_frames** (optional): Number of frames to generate, default: 81
- **fps** (optional): Frames per second for output video, default: 16
- **seed** (optional): Random seed for reproducibility

### Response Format

```json
{
  "video_base64": "base64 encoded mp4 video data",
  "metadata": {
    "resolution": "1280x720",
    "duration": 5.0625,
    "fps": 16,
    "num_frames": 81,
    "prompt": "Your prompt"
  }
}
```

### Example with cURL

```bash
curl -X POST https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/run \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "input": {
      "prompt": "A majestic eagle soaring through mountain peaks at sunset",
      "resolution": "720p"
    }
  }'
```

### Example with Python

```python
import runpod
import base64

runpod.api_key = "YOUR_API_KEY"

endpoint = runpod.Endpoint("YOUR_ENDPOINT_ID")

run_request = endpoint.run({
    "prompt": "A majestic eagle soaring through mountain peaks at sunset",
    "resolution": "720p"
})

# Wait for completion
result = run_request.output()

# Decode and save video
if "video_base64" in result:
    video_data = base64.b64decode(result["video_base64"])
    with open("output.mp4", "wb") as f:
        f.write(video_data)
    print(f"Video saved! Duration: {result['metadata']['duration']}s")
```

## Performance Expectations

- **Generation Time**: 3-8 minutes per video (depending on GPU and resolution)
- **720p**: ~5-8 minutes on A100 80GB
- **480p**: ~3-5 minutes on A100 80GB
- **Cold Start**: ~30 seconds (model is pre-loaded in Docker image)
- **GPU Memory**: ~70-80GB VRAM used during generation

## Cost Estimation

Based on RunPod pricing for A100 80GB:
- ~$1.89/hour for A100 80GB
- Per video (7 min avg): ~$0.22
- With idle timeout, costs only incurred during generation

## Troubleshooting

### OOM (Out of Memory) Errors
- Ensure you're using A100 80GB or H100 GPUs
- Try reducing resolution to 480p
- Reduce num_inference_steps to 30

### Long Generation Times
- This is normal for text-to-video models
- 720p videos take 5-8 minutes
- Consider using 480p for faster results

### Cold Start Issues
- The model is baked into the Docker image to minimize cold starts
- First request after worker spawn: ~30 seconds
- Subsequent requests: immediate

## Advanced Configuration

### Using Custom Negative Prompts

The default negative prompt is in Chinese (as recommended by Wan team). You can override:

```json
{
  "input": {
    "prompt": "Your prompt",
    "negative_prompt": "blurry, low quality, static, watermark, text"
  }
}
```

### Reproducible Generations

Use the seed parameter for consistent results:

```json
{
  "input": {
    "prompt": "Your prompt",
    "seed": 42
  }
}
```

## Client Deliverable Notes

**Key Points for Client:**
- ✅ Supports both 480p and 720p video generation
- ✅ Generates 5-second videos (customizable)
- ✅ Production-ready API endpoint
- ✅ Base64 encoded output for easy integration
- ⏱️ Generation time: 3-8 minutes per video
- 💰 Cost: ~$0.20-0.30 per video (varies with GPU availability)

## License

This deployment uses the Wan 2.2 model which is licensed under Apache 2.0.
