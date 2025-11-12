# 📚 Wan 2.2 T2V Deployment Package - Index

Welcome! This package contains everything you need to deploy Wan 2.2 text-to-video model on RunPod Serverless using network volumes.

## 🎯 Where to Start?

### If you're new here:
1. **Read**: `NETWORK_VOLUME_SUMMARY.md` - Understand the architecture
2. **Follow**: `NETWORK_VOLUME_SETUP.md` - Set up network volume (ONE TIME)
3. **Deploy**: `QUICKSTART.md` - Quick deployment guide

### If you want details:
- **Read**: `DEPLOYMENT_GUIDE.md` - Comprehensive guide with troubleshooting

### If you want visuals:
- **Read**: `VISUAL_GUIDE.md` - Flowcharts and diagrams

### If you're sharing with client:
- **Share**: `CLIENT_SUMMARY.md` - Non-technical summary

## 📁 File Directory

### 📘 Documentation (Read These)
| File | Purpose | When to Use |
|------|---------|-------------|
| `NETWORK_VOLUME_SUMMARY.md` | Overview of network volume approach | Start here - understand changes |
| `NETWORK_VOLUME_SETUP.md` | Step-by-step volume setup | **REQUIRED FIRST STEP** |
| `QUICKSTART.md` | Quick reference guide | Fast deployment |
| `DEPLOYMENT_GUIDE.md` | Complete deployment guide | Detailed instructions + troubleshooting |
| `VISUAL_GUIDE.md` | Visual flowcharts | Visual learners |
| `README.md` | Technical documentation | API reference |
| `CLIENT_SUMMARY.md` | Client-facing summary | Share with client |

### 🔧 Code Files (Use These)
| File | Purpose | When to Use |
|------|---------|-------------|
| `rp_handler.py` | Serverless handler | Main logic (loads from volume) |
| `Dockerfile` | Container definition | Defines runtime environment |
| `requirements.txt` | Python dependencies | Package management |
| `download_model.py` | Model download helper | Run in temp pod to download model |
| `test_input.json` | Sample test data | Testing |
| `test_local.py` | Local testing script | Test before deploy |

### 🚀 Helper Scripts (Run These)
| File | Purpose | Command |
|------|---------|---------|
| `build.sh` | Automated build & push | `chmod +x build.sh && ./build.sh` |
| `download_model.py` | Download model to volume | `python3 download_model.py` |

## 🗺️ Deployment Journey

```
┌─────────────────────────────────────┐
│ Phase 1: Network Volume Setup      │
│ (ONE TIME - 30-60 minutes)          │
│ Guide: NETWORK_VOLUME_SETUP.md     │
└─────────────────────────────────────┘
            ↓
┌─────────────────────────────────────┐
│ Phase 2: Build & Deploy             │
│ (10-20 minutes)                     │
│ Guide: QUICKSTART.md                │
└─────────────────────────────────────┘
            ↓
┌─────────────────────────────────────┐
│ Phase 3: Test & Deliver             │
│ (10-15 minutes)                     │
│ Guide: DEPLOYMENT_GUIDE.md          │
└─────────────────────────────────────┘
```

## 🎓 Key Concepts

### Network Volume Approach
- ✅ Model stored on persistent network storage
- ✅ Shared across all workers
- ✅ Fast loading (high-speed connection)
- ✅ Easy updates (no Docker rebuild)

### Architecture
```
Worker Container (~5GB)
    ↓ mounts
Network Volume (/runpod-volume)
    ↓ contains
Model (~50GB at /runpod-volume/models/)
```

## ⚡ Quick Commands

### Build Docker Image
```bash
chmod +x build.sh
./build.sh
```

### Download Model (in RunPod temp pod)
```bash
cd /workspace/models
python3 download_model.py
```

### Test Locally (optional, requires GPU)
```bash
python test_local.py
```

## 💡 Important Paths

| Location | Path | Description |
|----------|------|-------------|
| On Network Volume | `/workspace/models/Wan2.2-T2V-A14B-Diffusers` | Where model is stored |
| In Serverless Worker | `/runpod-volume/models/Wan2.2-T2V-A14B-Diffusers` | Where handler loads from |
| Mount Point | `/runpod-volume` | Where volume is mounted |

**Critical**: These paths must match exactly!

## 🆘 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| "Model not found" | Check volume attached at `/runpod-volume` |
| Slow model loading | Ensure volume and endpoint in same region |
| Build takes long | Should be 5-10 min (not 60 min anymore!) |
| Permission errors | Run `chmod -R 755` on model directory |

**Detailed troubleshooting**: See `DEPLOYMENT_GUIDE.md`

## 📊 Time & Cost Estimates

### Time Investment
- Network volume setup: 30-60 min (ONE TIME)
- Docker build: 5-10 min (REPEATABLE)
- Deploy endpoint: 2-3 min
- Test: 10 min
- **Total first deployment**: ~1 hour
- **Subsequent deployments**: ~20 min

### Costs
- Network volume: $10/month (100GB)
- Per 720p video: ~$0.22
- Per 480p video: ~$0.12
- Temp pod for setup: ~$1 (one-time)

## ✅ Pre-Deployment Checklist

Before you start, make sure you have:
- [ ] RunPod account with billing
- [ ] Docker installed locally
- [ ] Docker Hub account
- [ ] 10GB+ free disk space
- [ ] Read NETWORK_VOLUME_SUMMARY.md
- [ ] Ready to spend 30-60 min on volume setup

## 🎯 Success Criteria

You'll know you're successful when:
- [ ] Network volume has model (~50GB)
- [ ] Docker image built (~5GB)
- [ ] Endpoint deployed with volume attached
- [ ] Test request returns video
- [ ] Client receives documentation

## 📞 Need Help?

1. **Check documentation** - Most answers are in these files
2. **Common issues** - See DEPLOYMENT_GUIDE.md troubleshooting
3. **RunPod docs** - https://docs.runpod.io/
4. **Wan 2.2 GitHub** - https://github.com/Wan-Video/Wan2.2

## 🎉 Ready to Start?

**Your next step**: Open `NETWORK_VOLUME_SETUP.md` and begin Phase 1!

---

**All files are in**: `/tmp/wan2.2-runpod/`

**Package created**: November 11, 2025

**Optimized for**: RunPod Network Volumes
