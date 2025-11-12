# 🚀 Quick Start - Deploy in 5 Steps

## Prerequisites
- Docker installed and running
- Docker Hub account
- RunPod account
- **Network volume with model pre-installed** (see NETWORK_VOLUME_SETUP.md)

## 5-Minute Deployment

### 0️⃣ Set Up Network Volume (One-Time, Do First!)
**See NETWORK_VOLUME_SETUP.md for complete instructions**

Quick summary:
1. Create 100GB network volume in RunPod
2. Spin up temporary GPU pod with volume attached
3. Download model to `/workspace/models/Wan2.2-T2V-A14B-Diffusers`
4. Terminate pod (volume persists)

This takes 30-60 minutes but only needs to be done once!

### 1️⃣ Build & Push (5-10 minutes - much faster now!)
```bash
chmod +x build.sh
./build.sh
```
Follow the prompts. The script will:
- Build the Docker image (no model download needed!)
- Push to Docker Hub

### 2️⃣ Deploy to RunPod (2 minutes)
1. Go to: https://www.runpod.io/console/serverless
2. Click **"New Endpoint"** → **"Import from Docker Registry"**
3. Enter: `docker.io/yourusername/wan2.2-t2v:latest`
4. Select **A100 80GB** GPU
5. Set **Execution Timeout** to **600 seconds**
6. **⚠️ CRITICAL**: Under "Storage", click **"+ Add Network Volume"**
   - Select your volume
   - Mount path: `/runpod-volume`
7. Click **"Deploy"**

### 3️⃣ Get API Credentials (30 seconds)
- Copy your **Endpoint ID**
- Copy your **API Key**

### 4️⃣ Test It (7 minutes)
```bash
curl -X POST https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/run \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "input": {
      "prompt": "A golden retriever playing in a garden",
      "resolution": "720p"
    }
  }'
```

### 5️⃣ Get Your Video
Use the returned `job_id` to check status:
```bash
curl https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/status/JOB_ID \
  -H "Authorization: Bearer YOUR_API_KEY"
```

## What You Get
- ✅ Text-to-video API endpoint
- ✅ 480p and 720p video generation
- ✅ 5-second video clips
- ✅ ~5-8 minute generation time
- ✅ ~$0.20-0.30 per video

## File Structure
```
wan2.2-runpod/
├── DEPLOYMENT_GUIDE.md    ← 📘 Detailed step-by-step guide
├── CLIENT_SUMMARY.md       ← 📋 Client-facing summary
├── README.md               ← 📖 Full documentation
├── build.sh                ← 🔨 Automated build script
├── rp_handler.py           ← 🎯 Main handler code
├── Dockerfile              ← 🐳 Container definition
├── requirements.txt        ← 📦 Python dependencies
├── test_input.json         ← 🧪 Test data
├── test_local.py           ← 🔍 Local testing script
└── .gitignore              ← 🚫 Git ignore rules
```

## Need Help?
- 📘 Read **DEPLOYMENT_GUIDE.md** for detailed instructions
- 📋 Share **CLIENT_SUMMARY.md** with your client
- 📖 Check **README.md** for API reference

## Important Settings
| Setting | Value | Why |
|---------|-------|-----|
| Network Volume | Attached at /runpod-volume | Model stored here |
| GPU | A100 80GB or H100 | Model needs 70-80GB VRAM |
| Execution Timeout | 600+ seconds | Videos take 5-8 minutes |
| Idle Timeout | 300 seconds | Save costs when idle |
| Max Workers | 1-2 | Start conservative |

## Cost Estimate
- **Per 720p video**: ~$0.22 (7 min @ $1.89/hr)
- **Per 480p video**: ~$0.12 (4 min @ $1.89/hr)

## Common Issues

**Model not found error?**
- Network volume not attached or wrong mount path
- Check volume is attached at exactly `/runpod-volume`
- Verify model exists on volume (see NETWORK_VOLUME_SETUP.md)

**Build takes too long?**
- Should only take 5-10 minutes now
- If longer, check internet connection

**No GPU available?**
- Try different regions or wait for availability

**OOM error?**
- Make sure you selected A100 80GB or H100

## Next Steps
0. **Complete network volume setup first!** (NETWORK_VOLUME_SETUP.md)
1. Build and deploy (steps above)
2. Test with sample requests
3. Integrate into your application
4. Share CLIENT_SUMMARY.md with your client

---

**Ready to deploy? Start with NETWORK_VOLUME_SETUP.md** 🚀
