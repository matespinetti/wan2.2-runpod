# 🎉 Wan 2.2 T2V Deployment - Network Volume Edition

## What Changed?

Your deployment package has been **optimized to use RunPod Network Volumes** instead of baking the model into the Docker image. This is a much better approach!

## 🚀 Benefits of Network Volume Approach

### Before (Baked into Docker Image):
- ❌ Docker build: 30-60 minutes
- ❌ Docker image size: ~55GB
- ❌ Docker push: 20-30 minutes
- ❌ Hard to update model
- ✅ Fast cold start: ~30 seconds

### After (Network Volume):
- ✅ Docker build: 5-10 minutes
- ✅ Docker image size: ~5GB
- ✅ Docker push: 5-10 minutes
- ✅ Easy model updates
- ✅ Fast cold start: ~10-15 seconds
- ✅ Model shared across all workers
- ✅ One-time model download

**Overall**: Much faster development cycle and better resource utilization!

## 📁 Updated Files

All files have been updated for network volume support:

### Modified Files:
1. **`rp_handler.py`** 
   - Now loads model from `/runpod-volume/models/Wan2.2-T2V-A14B-Diffusers`
   - Includes error checking if model not found
   
2. **`Dockerfile`**
   - Removed model download step
   - Much smaller and faster to build
   
3. **`DEPLOYMENT_GUIDE.md`**
   - Updated with network volume setup steps
   - New troubleshooting section for volume issues
   
4. **`README.md`**
   - Architecture section explaining network volume approach
   - Updated deployment steps
   
5. **`QUICKSTART.md`**
   - Added Step 0: Network volume setup
   - Updated all instructions
   
6. **`build.sh`**
   - Updated messaging about build time

### New Files:
1. **`NETWORK_VOLUME_SETUP.md`** ⭐ **START HERE**
   - Complete guide to setting up network volume
   - Step-by-step instructions with code
   - Troubleshooting section
   - One-time setup (30-60 minutes)

## 🎯 Deployment Workflow (Updated)

### Phase 1: One-Time Network Volume Setup (30-60 minutes)

**Follow NETWORK_VOLUME_SETUP.md:**

```bash
# 1. Create 100GB network volume in RunPod console
#    - Name: wan2-models
#    - Region: Choose your preferred region

# 2. Create temporary GPU pod
#    - Any cheap GPU (RTX 3090, A4000, etc.)
#    - Attach the network volume

# 3. Download model to volume (in pod terminal):
cd /workspace/models
python3 << 'EOF'
from diffusers import WanPipeline, AutoencoderKLWan
import torch

save_path = "/workspace/models/Wan2.2-T2V-A14B-Diffusers"

vae = AutoencoderKLWan.from_pretrained(
    "Wan-AI/Wan2.2-T2V-A14B-Diffusers",
    subfolder="vae",
    torch_dtype=torch.float32,
    cache_dir="/tmp/cache"
)

pipe = WanPipeline.from_pretrained(
    "Wan-AI/Wan2.2-T2V-A14B-Diffusers",
    vae=vae,
    torch_dtype=torch.bfloat16,
    cache_dir="/tmp/cache"
)

pipe.save_pretrained(save_path)
print(f"✅ Model saved to {save_path}")
EOF

# 4. Verify: ls -lh /workspace/models/Wan2.2-T2V-A14B-Diffusers

# 5. Terminate the pod (volume persists!)
```

**This is done ONCE. The volume is reusable forever.**

### Phase 2: Build & Deploy (10-20 minutes)

```bash
# 1. Build Docker image (5-10 min)
chmod +x build.sh
./build.sh

# 2. Deploy on RunPod
# - Import Docker image
# - Select A100 80GB GPU
# - **ATTACH NETWORK VOLUME** at /runpod-volume
# - Set execution timeout to 600 seconds
# - Deploy!
```

### Phase 3: Test & Deliver

```bash
# Test the endpoint
curl -X POST https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/run \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "input": {
      "prompt": "A golden retriever playing in a sunny garden",
      "resolution": "720p"
    }
  }'

# Share CLIENT_SUMMARY.md with client
```

## 🔧 Key Configuration Details

### Network Volume Settings:
- **Name**: `wan2-models` (or your choice)
- **Size**: 100GB minimum
- **Region**: Same as serverless endpoint
- **Mount Path in Serverless**: `/runpod-volume` (MUST be exact)
- **Model Location on Volume**: `/workspace/models/Wan2.2-T2V-A14B-Diffusers`
- **Model Location in Container**: `/runpod-volume/models/Wan2.2-T2V-A14B-Diffusers`

### Handler Configuration:
```python
# Handler looks for model at:
MODEL_PATH = "/runpod-volume/models/Wan2.2-T2V-A14B-Diffusers"
```

### Docker Image:
- **Size**: ~5GB (was ~55GB)
- **Build Time**: 5-10 minutes (was 30-60 minutes)
- **Contains**: Runtime environment only, no model

## 💰 Cost Comparison

### Network Volume Costs:
- **Storage**: $0.10/GB/month
- **100GB Volume**: $10/month
- **Transfer**: FREE (same region)

### One-Time Setup:
- **Temporary Pod**: ~$0.50-1.00 for download time

### Ongoing Serverless Costs (same as before):
- **Per 720p video**: ~$0.22
- **Per 480p video**: ~$0.12

**Total Additional Cost**: ~$10/month for storage (well worth it!)

## 📋 Updated Timeline

### Week 1 (3-4 days):
1. **Day 1 AM**: Network volume setup (1 hour)
   - Create volume
   - Spin up temp pod
   - Start model download
   
2. **Day 1 PM**: Complete setup
   - Verify model downloaded
   - Test model loads correctly
   - Terminate temp pod
   
3. **Day 2**: Build & Deploy
   - Build Docker image (10 min)
   - Push to registry (10 min)
   - Deploy to RunPod
   - Initial testing
   
4. **Day 3-4**: Optimization & Testing
   - Test different resolutions
   - Optimize parameters
   - Load testing

### Week 2 (2-3 days):
1. **Day 5-6**: Integration
   - Create client examples
   - Write API documentation
   - Test client integration
   
2. **Day 7**: Delivery
   - Final testing
   - Prepare CLIENT_SUMMARY.md
   - Handoff to client

**Total**: Still 1.5-2 weeks, but with faster iteration cycles!

## 🎓 How It Works

### Architecture:

```
┌─────────────────────────────────────────┐
│         RunPod Serverless Worker        │
│  ┌───────────────────────────────────┐  │
│  │     Docker Container (~5GB)       │  │
│  │  - Python + CUDA + Dependencies   │  │
│  │  - Handler code                   │  │
│  │  - NO MODEL                       │  │
│  └───────────────────────────────────┘  │
│              │                           │
│              │ Mounts at /runpod-volume │
│              ↓                           │
│  ┌───────────────────────────────────┐  │
│  │   Network Volume (100GB)          │  │
│  │  /runpod-volume/models/           │  │
│  │    └── Wan2.2-T2V-A14B-Diffusers/ │  │
│  │         (~50GB)                   │  │
│  └───────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

**On Worker Startup:**
1. Container starts (lightweight, fast)
2. Network volume auto-mounted to `/runpod-volume`
3. Handler reads model from volume (high-speed connection)
4. Model loads into GPU memory
5. Ready to serve requests (~10-15 seconds total)

### Advantages:
- ✅ Multiple workers share same model (no duplication)
- ✅ Model updates don't require image rebuild
- ✅ Faster deployment cycles
- ✅ Better resource utilization

## ⚠️ Critical Reminders

1. **Network Volume Setup is REQUIRED**
   - You MUST complete NETWORK_VOLUME_SETUP.md first
   - Without it, workers will fail with "model not found"

2. **Mount Path Must Be Exact**
   - Use `/runpod-volume` exactly
   - Handler is configured for this path

3. **Same Region**
   - Volume and endpoint must be in same region
   - Otherwise loading will be slow

4. **Verify Before Deploying**
   - Test model exists on volume
   - Check file permissions (755)
   - Verify model size (~50GB)

## 🆘 Troubleshooting Quick Reference

### "Model not found" error:
```bash
# Check in RunPod console:
# 1. Is volume attached to endpoint?
# 2. Is mount path exactly "/runpod-volume"?
# 3. Verify model exists on volume (spin up temp pod)
```

### Slow model loading:
```bash
# Ensure volume and endpoint in same region
# Check RunPod status page for any issues
```

### Permission errors:
```bash
# In temp pod:
chmod -R 755 /workspace/models/Wan2.2-T2V-A14B-Diffusers
```

## 📚 Documentation Structure

**Start here**: `NETWORK_VOLUME_SETUP.md`
↓
**Then**: `QUICKSTART.md` 
↓
**For details**: `DEPLOYMENT_GUIDE.md`
↓
**For client**: `CLIENT_SUMMARY.md`

## ✅ Pre-Deployment Checklist

- [ ] Read NETWORK_VOLUME_SETUP.md
- [ ] Network volume created (100GB)
- [ ] Model downloaded to volume (~50GB)
- [ ] Model verified at correct path
- [ ] Temporary pod terminated
- [ ] Docker installed locally
- [ ] Docker Hub account ready
- [ ] RunPod account with billing
- [ ] Region selected (same for volume & endpoint)

## 🎉 You're All Set!

The deployment package is now optimized for RunPod network volumes. This approach is:
- ✅ Faster to develop
- ✅ Easier to maintain
- ✅ More cost-effective
- ✅ Industry best practice

**Next step**: Start with `NETWORK_VOLUME_SETUP.md`!

---

**Questions?** All files are in `/tmp/wan2.2-runpod/`
