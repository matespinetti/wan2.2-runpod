# Wan 2.2 T2V - Complete Deployment Guide

## 📋 Pre-Deployment Checklist

Before you begin, ensure you have:

- [ ] Docker installed and running on your machine
- [ ] Docker Hub account (or access to another container registry)
- [ ] RunPod account with billing set up
- [ ] Network volume created with Wan 2.2 model pre-installed (see NETWORK_VOLUME_SETUP.md)
- [ ] At least 10GB of free disk space (for Docker build - much smaller now!)
- [ ] Stable internet connection

## 🚀 Quick Start

**IMPORTANT**: Before building, you must set up a network volume with the model pre-installed. See **NETWORK_VOLUME_SETUP.md** for detailed instructions.

Once your network volume is ready:

```bash
# 1. Make build script executable
chmod +x build.sh

# 2. Run the build script (much faster now - only 5-10 minutes!)
./build.sh

# 3. Follow the on-screen prompts
```

## 📝 Detailed Step-by-Step Guide

### Step 1: Prepare Your Environment

```bash
# Clone or download this repository
cd wan2.2-runpod

# Verify Docker is running
docker info

# Log in to Docker Hub
docker login
```

### Step 2: Build the Docker Image

**IMPORTANT**: Make sure you've completed the network volume setup first (see NETWORK_VOLUME_SETUP.md)

**Option A: Using the automated script**
```bash
chmod +x build.sh
./build.sh
```

**Option B: Manual build**
```bash
# Replace 'yourusername' with your Docker Hub username
docker build -t yourusername/wan2.2-t2v:latest .
```

⚡ **MUCH FASTER NOW**: This build will only take 5-10 minutes because the model is NOT included in the Docker image. Instead, it will be loaded from the network volume at runtime.

**What's happening during the build:**
1. Installing CUDA and Python dependencies (3-5 min)
2. Installing PyTorch and ML libraries (2-5 min)
3. Finalizing the image (1-2 min)

**No more 50GB model download during build!** 🎉

### Step 3: Push to Docker Registry

```bash
docker push yourusername/wan2.2-t2v:latest
```

This will take another 10-20 minutes depending on your upload speed.

### Step 4: Deploy on RunPod

1. **Go to RunPod Console**
   - Navigate to: https://www.runpod.io/console/serverless
   - Click **"New Endpoint"**

2. **Import Docker Image**
   - Click **"Import from Docker Registry"**
   - Enter: `docker.io/yourusername/wan2.2-t2v:latest`
   - Click **"Next"**

3. **Configure Endpoint**
   
   **Basic Settings:**
   - **Endpoint Name**: `wan2-text-to-video` (or your choice)
   - **Endpoint Type**: `Queue` ✅ (IMPORTANT)
   
   **GPU Configuration:**
   - ✅ Check **A100 80GB** (recommended)
   - ✅ Or check **H100** (faster but more expensive)
   - ❌ Do NOT select smaller GPUs - they will run out of memory
   
   **Worker Configuration:**
   - **Max Workers**: `1-2` (start conservative)
   - **Idle Timeout**: `300` seconds (5 minutes)
   - **Execution Timeout**: `600` seconds (10 minutes)
   - **GPU IDs**: Leave default
   
   **⚠️ CRITICAL: Network Volume Configuration:**
   - Scroll to **"Storage"** section
   - Click **"+ Add Network Volume"**
   - **Select Volume**: Choose your `wan2-models` volume (from NETWORK_VOLUME_SETUP.md)
   - **Mount Path**: `/runpod-volume` ✅ (MUST be exactly this)
   - Click **"Add"**
   - Verify the volume shows as attached
   
   **Container Configuration:**
   - **Container Disk**: `20 GB` (default is fine)
   - **Environment Variables**: None needed
   
   **Scaling:**
   - **Auto-scaling**: Enable ✅
   - **Min Workers**: `0` (no minimum)
   - **Max Workers**: `3-5` (adjust based on expected load)

4. **Deploy**
   - Review settings
   - **VERIFY** network volume is attached to `/runpod-volume`
   - Click **"Deploy Endpoint"**
   - Wait 2-3 minutes for initial deployment

5. **Get Your Credentials**
   - Once deployed, click on your endpoint
   - Note down:
     - **Endpoint ID** (e.g., `abc123def456`)
     - **API Key** (click "Show" next to API Key)

### Step 5: Test Your Deployment

#### Using the RunPod Console

1. In your endpoint details page, click the **"Requests"** tab
2. Click **"Run"**
3. Enter test input:
```json
{
  "input": {
    "prompt": "A golden retriever puppy playing in a sunny garden",
    "resolution": "720p"
  }
}
```
4. Click **"Submit"**
5. Monitor the job status - it will show:
   - `IN_QUEUE` → `IN_PROGRESS` → `COMPLETED`
6. When complete, you'll see the response with `video_base64` data

#### Using cURL

```bash
curl -X POST https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/run \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "input": {
      "prompt": "A majestic eagle soaring through snowy mountains at dawn",
      "resolution": "720p"
    }
  }'
```

Response will include a `job_id`. Check status:

```bash
curl https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/status/JOB_ID \
  -H "Authorization: Bearer YOUR_API_KEY"
```

#### Using Python

```python
import runpod
import base64
import time

# Set your API key
runpod.api_key = "YOUR_API_KEY"

# Connect to endpoint
endpoint = runpod.Endpoint("YOUR_ENDPOINT_ID")

# Submit job
print("Submitting video generation request...")
job = endpoint.run({
    "prompt": "A serene sunset over a calm ocean with sailboats",
    "resolution": "720p"
})

# Wait for completion
print("Waiting for generation to complete (this takes 5-8 minutes)...")
status = job.status()

while status not in ["COMPLETED", "FAILED"]:
    time.sleep(30)  # Check every 30 seconds
    status = job.status()
    print(f"Status: {status}")

# Get result
if status == "COMPLETED":
    result = job.output()
    
    # Save video
    if "video_base64" in result:
        video_data = base64.b64decode(result["video_base64"])
        with open("output.mp4", "wb") as f:
            f.write(video_data)
        print(f"✅ Video saved to output.mp4")
        print(f"Duration: {result['metadata']['duration']}s")
    else:
        print(f"❌ Error: {result}")
else:
    print(f"❌ Job failed: {job.output()}")
```

### Step 6: Monitor Performance

In the RunPod console, monitor:
- **Request Count**: Total requests processed
- **Success Rate**: Should be >95%
- **Average Execution Time**: Should be 5-8 minutes for 720p
- **GPU Utilization**: Should spike to ~90-100% during generation
- **Cost**: Track your spending per video

## 🔧 Troubleshooting

### Network Volume Issues

**Problem**: "Model not found at /runpod-volume/..."
- **Cause**: Network volume not attached or wrong mount path
- **Solution**: 
  1. Verify volume is attached in endpoint settings
  2. Ensure mount path is exactly `/runpod-volume`
  3. Check model exists on volume (see NETWORK_VOLUME_SETUP.md)
  4. Restart the endpoint

**Problem**: "Permission denied" when loading model
- **Cause**: File permissions on network volume
- **Solution**: 
  ```bash
  # In a temporary pod with volume attached:
  chmod -R 755 /workspace/models/Wan2.2-T2V-A14B-Diffusers
  ```

**Problem**: Model loading is slow from network volume
- **Cause**: Volume and endpoint in different regions
- **Solution**: Ensure volume and endpoint are in the same region

### Build Issues

**Problem**: Docker build fails with "disk space" error
```bash
# Solution: Clean up Docker
docker system prune -a
```

**Problem**: Build takes longer than expected
- **Solution**: Normal if first build. Subsequent builds use cache and are faster.

### Deployment Issues

**Problem**: "No available workers" error
- **Cause**: No A100/H100 GPUs available in your region
- **Solution**: 
  1. Try different regions in RunPod
  2. Increase max workers to get in queue
  3. Wait for GPU availability (peak hours have less availability)

**Problem**: Worker keeps timing out
- **Cause**: Execution timeout too short
- **Solution**: Increase execution timeout to 600+ seconds

**Problem**: OOM (Out of Memory) errors
- **Cause**: Wrong GPU selected or concurrent requests
- **Solution**: 
  1. Ensure A100 80GB or H100 selected
  2. Reduce max concurrent workers to 1
  3. Try 480p instead of 720p

### Generation Issues

**Problem**: Videos are low quality or artifacts
- **Cause**: Prompt quality or inference steps
- **Solution**: 
  1. Use more descriptive prompts
  2. Increase `num_inference_steps` to 50
  3. Adjust guidance scales

**Problem**: Generation takes >10 minutes
- **Cause**: GPU throttling or network issues
- **Solution**: 
  1. Check RunPod status page for issues
  2. Try different GPU types
  3. Use 480p for faster results

## 💰 Cost Optimization

### Current Costs (approximate)
- **A100 80GB**: ~$1.89/hour
- **Per 720p video** (7 min): ~$0.22
- **Per 480p video** (4 min): ~$0.12

### Optimization Strategies

1. **Use Idle Timeout**
   - Set to 5 minutes
   - Workers shut down when not in use
   - Saves ~70% on idle costs

2. **Batch Requests**
   - Generate multiple videos in sequence
   - Reduces cold start overhead
   - Better GPU utilization

3. **Use 480p for Previews**
   - Generate 480p first for review
   - Only generate 720p for final version
   - Saves ~45% on generation costs

4. **Monitor Usage**
   - Set up billing alerts in RunPod
   - Track cost per video
   - Adjust worker count based on demand

## 📚 API Reference

### Request Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `prompt` | string | ✅ Yes | - | Text description of video |
| `negative_prompt` | string | No | Chinese default | Things to avoid |
| `resolution` | string | No | "720p" | "480p" or "720p" |
| `num_inference_steps` | integer | No | 40 | Denoising steps (30-50) |
| `guidance_scale` | float | No | 4.0 | Primary guidance (3.0-5.0) |
| `guidance_scale_2` | float | No | 3.0 | Secondary guidance (2.0-4.0) |
| `num_frames` | integer | No | 81 | Frames to generate |
| `fps` | integer | No | 16 | Output frame rate |
| `seed` | integer | No | null | Random seed for reproducibility |

### Response Format

```json
{
  "video_base64": "base64_encoded_video_data",
  "metadata": {
    "resolution": "1280x720",
    "duration": 5.0625,
    "fps": 16,
    "num_frames": 81,
    "prompt": "Your original prompt"
  }
}
```

### Error Responses

```json
{
  "error": "Error message describing what went wrong"
}
```

## 🎯 Best Practices

### Prompt Engineering

**Good prompts:**
- "A cinematic shot of a red Ferrari driving through Tokyo streets at night, neon lights reflecting off the wet pavement"
- "Slow motion footage of a hummingbird feeding from a vibrant red flower in golden hour lighting"
- "Aerial drone shot rising over a misty mountain valley at sunrise"

**Poor prompts:**
- "car" (too vague)
- "make video" (no description)
- "really cool awesome thing" (not specific)

### Production Deployment

1. **Set up monitoring**
   - Track success/failure rates
   - Monitor average generation time
   - Set up alerts for errors

2. **Implement retry logic**
   - Retry failed requests with exponential backoff
   - Handle timeout errors gracefully
   - Queue requests during high load

3. **Cache results**
   - Store generated videos
   - Reuse for identical prompts
   - Reduces costs significantly

4. **Rate limiting**
   - Implement user quotas
   - Prevent abuse
   - Control costs

## 📞 Support

If you run into issues:

1. Check RunPod status: https://status.runpod.io/
2. Review RunPod docs: https://docs.runpod.io/
3. Check Wan 2.2 GitHub: https://github.com/Wan-Video/Wan2.2
4. RunPod Discord: https://discord.gg/runpod

## ✅ Deployment Checklist

- [ ] Network volume created and model pre-installed (see NETWORK_VOLUME_SETUP.md)
- [ ] Model verified at `/workspace/models/Wan2.2-T2V-A14B-Diffusers` on volume
- [ ] Docker image built successfully (5-10 minutes)
- [ ] Image pushed to Docker registry
- [ ] RunPod endpoint created
- [ ] Network volume attached to endpoint at `/runpod-volume`
- [ ] A100/H100 GPUs selected
- [ ] Execution timeout set to 600+ seconds
- [ ] Idle timeout configured
- [ ] Test request successful
- [ ] API credentials secured
- [ ] Monitoring set up
- [ ] Client documentation provided

## 🎉 You're Done!

Your Wan 2.2 text-to-video service is now live and ready for production use!

**Next steps:**
1. Share API credentials with your team
2. Integrate into your application
3. Monitor usage and costs
4. Scale workers based on demand

Happy video generating! 🚀
