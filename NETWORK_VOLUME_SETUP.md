# Network Volume Setup Guide for Wan 2.2 T2V

This guide explains how to pre-install the Wan 2.2 model on a RunPod network volume for fast serverless deployment.

## Why Network Volumes?

✅ **Advantages:**
- Model downloaded once, used by all workers
- Much smaller Docker image (~5GB vs ~55GB)
- Faster Docker builds (5 minutes vs 60 minutes)
- Faster worker cold starts (model already on disk)
- Easy model updates without rebuilding Docker image
- Direct high-speed connection to storage

❌ **Without Network Volume:**
- Model baked into Docker image (huge, slow builds)
- Or downloaded on every worker spawn (slow cold starts)

## Prerequisites

- RunPod account with billing enabled
- Access to create network volumes
- Access to create GPU pods

## Step-by-Step Setup

### Step 1: Create a Network Volume

1. **Go to RunPod Storage**
   - Navigate to: https://www.runpod.io/console/user/storage
   - Click **"+ Network Volume"**

2. **Configure Volume**
   - **Name**: `wan2-models` (or your choice)
   - **Size**: `100 GB` (model is ~50GB, leave room for other models)
   - **Region**: Choose your preferred region (same as where you'll deploy)
   - Click **"Create"**

3. **Note the Volume ID**
   - After creation, note the volume ID (e.g., `abc123def456`)
   - You'll need this when deploying your serverless endpoint

### Step 2: Create a Temporary GPU Pod

1. **Go to RunPod Pods**
   - Navigate to: https://www.runpod.io/console/pods
   - Click **"+ GPU Pod"**

2. **Select Template**
   - Choose **"RunPod Pytorch"** or **"RunPod Tensorflow"** template
   - Any template with Python 3.10+ and CUDA support works

3. **Configure Pod**
   - **GPU**: Any cheap GPU is fine (e.g., RTX 3090, A4000)
   - **Volume**: Select your network volume `wan2-models`
   - **Volume Mount Path**: `/workspace` (default)
   - Click **"Deploy"**

4. **Wait for Pod to Start**
   - This takes 1-2 minutes
   - Status will change to "Running"

### Step 3: Connect to the Pod

1. **Click "Connect"** on your pod
2. **Select "Start Web Terminal"** or **"Connect via SSH"**
3. You should now have a terminal connected to the pod

### Step 4: Download the Model

In the pod terminal, run these commands:

```bash
# Navigate to the network volume
cd /workspace

# Install required packages
pip install transformers diffusers accelerate safetensors huggingface_hub

# Create models directory
mkdir -p models
cd models

# Download the Wan 2.2 T2V model
# This will take 20-40 minutes depending on connection speed
python3 << 'EOF'
from diffusers import WanPipeline, AutoencoderKLWan
import torch

print("Downloading Wan 2.2 T2V model...")
print("This will take 20-40 minutes (~50GB download)")

# Download to network volume
save_path = "/workspace/models/Wan2.2-T2V-A14B-Diffusers"

# Download VAE
print("\n[1/2] Downloading VAE...")
vae = AutoencoderKLWan.from_pretrained(
    "Wan-AI/Wan2.2-T2V-A14B-Diffusers",
    subfolder="vae",
    torch_dtype=torch.float32,
    cache_dir="/tmp/cache"
)

# Download full pipeline
print("\n[2/2] Downloading full pipeline...")
pipe = WanPipeline.from_pretrained(
    "Wan-AI/Wan2.2-T2V-A14B-Diffusers",
    vae=vae,
    torch_dtype=torch.bfloat16,
    cache_dir="/tmp/cache"
)

# Save to network volume
print(f"\nSaving model to {save_path}...")
pipe.save_pretrained(save_path)

print("\n✅ Model downloaded and saved successfully!")
print(f"Location: {save_path}")
EOF
```

### Step 5: Verify the Installation

```bash
# Check that the model exists
ls -lh /workspace/models/Wan2.2-T2V-A14B-Diffusers

# You should see files like:
# - model_index.json
# - scheduler/
# - text_encoder/
# - transformer/
# - vae/
# etc.

# Check total size
du -sh /workspace/models/Wan2.2-T2V-A14B-Diffusers
# Should show ~50GB
```

### Step 6: Terminate the Temporary Pod

1. **IMPORTANT**: Do NOT delete the network volume
2. Go back to RunPod Pods console
3. **Terminate** (not delete) the temporary pod
4. The network volume persists independently

## Step 7: Update Your Serverless Configuration

When deploying your serverless endpoint:

1. In the RunPod serverless endpoint configuration:
   - Under **"Storage"** section
   - Click **"+ Add Network Volume"**
   - Select your volume: `wan2-models`
   - Set mount path: `/runpod-volume`
   - Click **"Add"**

2. The volume will be automatically mounted at `/runpod-volume`

3. Your handler expects the model at:
   ```
   /runpod-volume/models/Wan2.2-T2V-A14B-Diffusers
   ```

## Alternative: Using Hugging Face CLI

If you prefer using the Hugging Face CLI:

```bash
# Install huggingface-cli
pip install "huggingface_hub[cli]"

# Download the model
cd /workspace/models
huggingface-cli download Wan-AI/Wan2.2-T2V-A14B-Diffusers \
    --local-dir ./Wan2.2-T2V-A14B-Diffusers \
    --local-dir-use-symlinks False

# This downloads the model in diffusers format ready to use
```

## Troubleshooting

### Issue: "No space left on device"
**Solution**: Increase network volume size to 100GB or more

### Issue: Download is very slow
**Solution**: 
- Normal for ~50GB download
- Use `screen` or `tmux` to keep download running if SSH disconnects:
```bash
screen -S download
# Run download commands
# Detach with: Ctrl+A then D
# Reattach with: screen -r download
```

### Issue: Model not found in serverless worker
**Solution**: 
- Verify network volume is attached to serverless endpoint
- Check mount path is `/runpod-volume`
- Verify model path is `/runpod-volume/models/Wan2.2-T2V-A14B-Diffusers`

### Issue: Permission errors
**Solution**:
```bash
# Make sure files are readable
chmod -R 755 /workspace/models/Wan2.2-T2V-A14B-Diffusers
```

## Network Volume Costs

- **Storage**: ~$0.10/GB/month
- **For 100GB volume**: ~$10/month
- **No transfer costs** between volume and serverless workers in same region

This is much cheaper than repeatedly downloading the model or baking it into Docker images!

## Updating the Model

To update the model in the future:

1. Spin up another temporary pod with the volume attached
2. Delete the old model: `rm -rf /workspace/models/Wan2.2-T2V-A14B-Diffusers`
3. Download the new version (follow Step 4 above)
4. Terminate the pod
5. Your serverless workers automatically use the new version on next cold start

## Best Practices

1. **Use same region** for volume and serverless endpoint (fastest access)
2. **One volume per model family** (easier management)
3. **Keep volume organized**:
   ```
   /workspace/
   └── models/
       ├── Wan2.2-T2V-A14B-Diffusers/
       ├── Wan2.2-I2V-A14B-Diffusers/  (if you add I2V later)
       └── other-models/
   ```
4. **Regular backups** if you customize models

## Summary Checklist

- [ ] Network volume created (100GB+)
- [ ] Temporary GPU pod created with volume attached
- [ ] Model downloaded to `/workspace/models/Wan2.2-T2V-A14B-Diffusers`
- [ ] Model verified (~50GB)
- [ ] Temporary pod terminated
- [ ] Network volume ID noted for serverless deployment
- [ ] Handler updated to use `/runpod-volume` path (already done in our files)

## Next Steps

After completing this setup:
1. Build your Docker image (now much faster!)
2. Deploy serverless endpoint with network volume attached
3. Test the endpoint

Your workers will now load the model from the network volume in seconds instead of downloading or containing it! 🚀

## Volume Management

### View Volume Contents
Anytime you want to see what's on your volume:
```bash
# Spin up cheap pod with volume attached
# Mount to /workspace
# Access via terminal
ls -lah /workspace/models/
```

### Delete Model (to save space)
```bash
# Only if you're sure you don't need it
rm -rf /workspace/models/Wan2.2-T2V-A14B-Diffusers
```

### Add More Models
```bash
# Download additional models to the same volume
cd /workspace/models
# Download other models here
```

---

**Questions?** Check the main DEPLOYMENT_GUIDE.md for more details on deploying the serverless endpoint.
