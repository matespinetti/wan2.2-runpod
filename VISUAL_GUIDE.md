# 📊 Visual Deployment Workflow

## Complete Deployment Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    PHASE 1: NETWORK VOLUME SETUP                    │
│                         (One-time, 30-60 min)                        │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
        ┌──────────────────────────────────────────────┐
        │  1. Create 100GB Network Volume in RunPod    │
        │     Name: wan2-models                        │
        │     Region: Choose preferred region          │
        └──────────────────────────────────────────────┘
                                  │
                                  ▼
        ┌──────────────────────────────────────────────┐
        │  2. Spin Up Temporary GPU Pod                │
        │     GPU: Any cheap GPU (RTX 3090, A4000)     │
        │     Attach network volume to /workspace      │
        └──────────────────────────────────────────────┘
                                  │
                                  ▼
        ┌──────────────────────────────────────────────┐
        │  3. Download Model (in pod terminal)         │
        │     cd /workspace/models                     │
        │     python3 download_model.py                │
        │     (20-40 minutes, ~50GB)                   │
        └──────────────────────────────────────────────┘
                                  │
                                  ▼
        ┌──────────────────────────────────────────────┐
        │  4. Verify Model                             │
        │     ls -lh Wan2.2-T2V-A14B-Diffusers/        │
        │     du -sh Wan2.2-T2V-A14B-Diffusers/        │
        │     Should show ~50GB                        │
        └──────────────────────────────────────────────┘
                                  │
                                  ▼
        ┌──────────────────────────────────────────────┐
        │  5. Terminate Temporary Pod                  │
        │     ✅ Volume persists!                      │
        │     ✅ Model ready for use!                  │
        └──────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                  PHASE 2: BUILD & DEPLOY SERVERLESS                 │
│                           (10-20 min)                               │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
        ┌──────────────────────────────────────────────┐
        │  1. Build Docker Image (Local Machine)       │
        │     chmod +x build.sh                        │
        │     ./build.sh                               │
        │     (5-10 minutes, ~5GB image)               │
        └──────────────────────────────────────────────┘
                                  │
                                  ▼
        ┌──────────────────────────────────────────────┐
        │  2. Push to Docker Hub                       │
        │     docker push username/wan2.2-t2v:latest   │
        │     (5-10 minutes)                           │
        └──────────────────────────────────────────────┘
                                  │
                                  ▼
        ┌──────────────────────────────────────────────┐
        │  3. Create Serverless Endpoint               │
        │     • Import Docker image                    │
        │     • Select A100 80GB GPU                   │
        │     • Attach network volume → /runpod-volume │
        │     • Set timeout: 600 seconds               │
        └──────────────────────────────────────────────┘
                                  │
                                  ▼
        ┌──────────────────────────────────────────────┐
        │  4. Deploy & Test                            │
        │     • Wait 2-3 min for deployment            │
        │     • Send test request                      │
        │     • Verify video generation                │
        └──────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      PHASE 3: PRODUCTION USE                        │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
        ┌──────────────────────────────────────────────┐
        │  Runtime Architecture                        │
        │                                              │
        │  ┌────────────────────────────────────────┐ │
        │  │   Serverless Worker (A100 80GB)        │ │
        │  │                                        │ │
        │  │  Docker Container (~5GB)               │ │
        │  │  ├── Python + CUDA                     │ │
        │  │  ├── Handler Code                      │ │
        │  │  └── Dependencies                      │ │
        │  │          │                             │ │
        │  │          │ mounts                      │ │
        │  │          ▼                             │ │
        │  │  Network Volume (100GB)                │ │
        │  │  /runpod-volume/models/                │ │
        │  │    └── Wan2.2-T2V-A14B-Diffusers/      │ │
        │  │         (~50GB, shared)                │ │
        │  └────────────────────────────────────────┘ │
        └──────────────────────────────────────────────┘
                                  │
                                  ▼
        ┌──────────────────────────────────────────────┐
        │  Request Flow:                               │
        │  1. Request arrives → Worker spawns          │
        │  2. Container loads (~2-3 sec)               │
        │  3. Volume mounts (~1-2 sec)                 │
        │  4. Model loads from volume (~10 sec)        │
        │  5. Ready to generate! (~15 sec total)       │
        │  6. Generate video (5-8 min)                 │
        │  7. Return result                            │
        └──────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                           KEY BENEFITS                              │
└─────────────────────────────────────────────────────────────────────┘

✅ One-time model download (not per worker)
✅ Fast Docker builds (5-10 min vs 60 min)
✅ Small Docker images (5GB vs 55GB)
✅ Easy model updates (no rebuild needed)
✅ Multiple workers share same model
✅ Cost-effective ($10/month for volume)
✅ Fast cold starts (~15 seconds)

┌─────────────────────────────────────────────────────────────────────┐
│                        FILE REFERENCE GUIDE                         │
└─────────────────────────────────────────────────────────────────────┘

📘 START HERE:
   └── NETWORK_VOLUME_SUMMARY.md  ← Overview of changes
   └── NETWORK_VOLUME_SETUP.md    ← Step-by-step volume setup

🚀 DEPLOYMENT:
   └── QUICKSTART.md               ← Quick reference
   └── DEPLOYMENT_GUIDE.md         ← Detailed guide with troubleshooting
   └── build.sh                    ← Automated build script
   └── download_model.py           ← Helper script for model download

📋 CLIENT-FACING:
   └── CLIENT_SUMMARY.md           ← Non-technical summary for client

🔧 TECHNICAL FILES:
   └── rp_handler.py               ← Serverless handler (loads from volume)
   └── Dockerfile                  ← Container definition (no model)
   └── requirements.txt            ← Python dependencies
   └── test_input.json             ← Sample test data
   └── test_local.py               ← Local testing script
   └── README.md                   ← Full technical documentation

┌─────────────────────────────────────────────────────────────────────┐
│                         TIME ESTIMATES                              │
└─────────────────────────────────────────────────────────────────────┘

Network Volume Setup (ONE TIME):
├── Create volume: 2 minutes
├── Spin up temp pod: 2 minutes
├── Download model: 20-40 minutes ⏰
├── Verify: 2 minutes
└── Terminate pod: 1 minute
    TOTAL: ~30-60 minutes

Build & Deploy (REPEATABLE):
├── Build Docker image: 5-10 minutes
├── Push to registry: 5-10 minutes
├── Deploy endpoint: 2-3 minutes
└── Test: 10 minutes
    TOTAL: ~25-35 minutes

Per Video Generation:
├── Cold start: ~15 seconds
├── 720p generation: 5-8 minutes
└── 480p generation: 3-5 minutes

┌─────────────────────────────────────────────────────────────────────┐
│                          COST BREAKDOWN                             │
└─────────────────────────────────────────────────────────────────────┘

ONE-TIME COSTS:
└── Temp pod for model download: ~$0.50-1.00

MONTHLY RECURRING:
└── Network volume (100GB): $10.00/month

PER VIDEO (ON-DEMAND):
├── 720p video: ~$0.22 (7 min @ $1.89/hr A100 80GB)
└── 480p video: ~$0.12 (4 min @ $1.89/hr A100 80GB)

💡 Only charged for actual generation time!
💡 Idle timeout prevents charges when not in use

┌─────────────────────────────────────────────────────────────────────┐
│                       TROUBLESHOOTING MAP                           │
└─────────────────────────────────────────────────────────────────────┘

❌ "Model not found" error
   ├─→ Check: Volume attached to endpoint?
   ├─→ Check: Mount path is /runpod-volume?
   ├─→ Verify: Model exists on volume
   └─→ Fix: Attach volume or fix mount path

❌ Permission errors
   ├─→ In temp pod: chmod -R 755 /workspace/models/
   └─→ Restart endpoint

❌ Slow model loading
   ├─→ Check: Volume and endpoint in same region?
   └─→ Fix: Recreate endpoint in correct region

❌ Build takes too long
   └─→ Normal: Should be 5-10 min (was 60 min!)

❌ No GPU available
   ├─→ Try: Different regions
   └─→ Try: Different time (avoid peak hours)

❌ OOM errors
   ├─→ Check: Using A100 80GB or H100?
   ├─→ Try: 480p instead of 720p
   └─→ Fix: Select correct GPU

┌─────────────────────────────────────────────────────────────────────┐
│                    🎉 YOU'RE READY TO DEPLOY! 🎉                   │
└─────────────────────────────────────────────────────────────────────┘

Next step: Open NETWORK_VOLUME_SETUP.md and start Phase 1!
