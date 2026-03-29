# TrendAI — AI SaaS Platform for Social Media Trend Intelligence

> **Stack:** Next.js · FastAPI · LangGraph · Ollama (Mistral 7B Q4) · PostgreSQL + pgvector · Redis · ARQ · Docker

---

## Table of contents

1. [Project structure](#project-structure)
2. [Prerequisites](#prerequisites)
3. [Local setup (your PC)](#local-setup-your-pc)
4. [How secrets are protected](#how-secrets-are-protected)
5. [Deploy to a real web server (production)](#deploy-to-a-real-web-server-production)
6. [Useful commands](#useful-commands)
7. [Architecture overview](#architecture-overview)

---

## Project structure

```
ai-trend-saas/
├── .env.example          ← template — copy to .env and fill in
├── .gitignore            ← .env is always ignored
├── docker-compose.yml    ← all services
├── nginx/nginx.conf      ← reverse proxy + SSL (production)
├── scripts/setup.sh      ← one-command first-time setup
│
├── backend/              ← FastAPI + LangGraph + agents
│   ├── main.py
│   ├── config/settings.py
│   ├── api/              ← HTTP routes + JWT auth
│   ├── agents/           ← 6 AI agents
│   ├── graph/workflow.py ← LangGraph pipeline
│   ├── database/         ← SQLAlchemy models + schemas
│   ├── services/         ← Ollama + embedding services
│   ├── workers/          ← ARQ background jobs
│   └── README.md
│
└── frontend/             ← Next.js + Tailwind + React Query
    └── src/
        ├── app/          ← 5 pages: dashboard, trends, ideas, planner, analytics
        ├── components/   ← TrendCard, IdeaCard, HookList, PlannerView, AnalyticsChart
        └── lib/          ← axios API client + Zustand store
```

---

## Prerequisites

Install these on your PC before anything else:

| Tool | Version | Download |
|---|---|---|
| Docker Desktop | Latest | https://www.docker.com/products/docker-desktop |
| NVIDIA Container Toolkit | Latest | https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html |
| Git | Any | https://git-scm.com |

> Your RTX 4050 6GB requires the NVIDIA Container Toolkit so Docker can pass the GPU to the Ollama container.
> Without it, Ollama runs on CPU and inference will be very slow (~2 tokens/sec instead of ~15).

### Install NVIDIA Container Toolkit (Windows WSL2 or Linux)

**Linux:**
```bash
distribution=$(. /etc/os-release; echo $ID$VERSION_ID)
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/$distribution/libnvidia-container.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
sudo apt update && sudo apt install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

**Windows (WSL2):**
Follow: https://docs.nvidia.com/cuda/wsl-user-guide/index.html  
Then install the toolkit inside WSL2 using the Linux steps above.

---

## Local setup (your PC)

### Step 1 — Clone the repo
```bash
git clone <your-repo-url> ai-trend-saas
cd ai-trend-saas
```

### Step 2 — Create your .env file
```bash
cp .env.example .env
```

Open `.env` in any text editor and fill in **every value**:

```env
POSTGRES_PASSWORD=pick_a_strong_password
JWT_SECRET=pick_a_random_32+_char_string

# Get from https://www.reddit.com/prefs/apps  (create a "script" app)
REDDIT_CLIENT_ID=xxxxxxxxxxxx
REDDIT_CLIENT_SECRET=xxxxxxxxxxxxxxxxxxxx

# Get from https://console.cloud.google.com → APIs → YouTube Data API v3
YOUTUBE_API_KEY=AIzaxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

> **Never commit .env to Git.** It is already in .gitignore.

### Step 3 — Run setup
```bash
bash scripts/setup.sh
```

This script:
- Starts Postgres, Redis, Ollama
- Pulls `mistral:7b-instruct-q4_K_M` into Ollama (~4GB download, one time only)
- Starts all remaining containers
- Creates all database tables automatically on first backend startup

### Step 4 — Open the app
| Service | URL |
|---|---|
| Frontend dashboard | http://localhost:3000 |
| API (Swagger docs) | http://localhost:8000/docs |
| Ollama API | http://localhost:11434 |

### Step 5 — Register and run your first pipeline
1. Open http://localhost:3000
2. Click **Create account**, enter email + password
3. On the dashboard, click **Run pipeline**
4. Wait ~2–5 minutes (Ollama processes sequentially on your GPU)
5. Refresh — trends, ideas, hooks, and your weekly plan will populate

---

## How secrets are protected

### During development
- `.env` is **never committed** — it is in `.gitignore`
- All secrets are read via `pydantic-settings` from environment variables — never hardcoded anywhere in source code
- The backend's `settings.py` will raise an error at startup if required env vars are missing

### In Docker
- `docker-compose.yml` uses `env_file: .env` — Docker reads your `.env` at runtime and injects variables as container environment variables
- Secrets are never written into Docker images (check: `docker image inspect trendai_backend` — you will not find your password)
- The frontend only receives `NEXT_PUBLIC_API_URL` which is intentionally public (it is the URL of your API, not a secret)

### In Git / version control
```
# These are in .gitignore and will NEVER be committed:
.env
.env.local
.env.production
postgres_data/
redis_data/
ollama_data/
```

Before pushing to GitHub, always verify:
```bash
git status   # .env should NOT appear here
```

---

## Deploy to a real web server (production)

### Option A — VPS / cloud server (recommended for full control)

Best cheap options for this stack (needs GPU or beefy CPU):
- **Hetzner GPU server** (CCX13 + NVIDIA) — ~€70/mo
- **DigitalOcean Droplet** (CPU only, Ollama will be slow) — ~$24/mo  
- **Oracle Cloud Free Tier** (ARM, limited) — free

#### Step 1 — Provision a server
Minimum specs: 4 CPU cores, 8GB RAM, 40GB SSD, Ubuntu 22.04 LTS.  
For GPU: NVIDIA T4 or better.

#### Step 2 — SSH into your server
```bash
ssh root@YOUR_SERVER_IP
```

#### Step 3 — Install Docker + NVIDIA toolkit (same as Prerequisites above)

#### Step 4 — Clone your repo onto the server
```bash
git clone <your-repo-url> ai-trend-saas
cd ai-trend-saas
```

> **Do NOT push .env to git.** Instead, copy it manually:
```bash
# From your local machine:
scp .env root@YOUR_SERVER_IP:/root/ai-trend-saas/.env
```

#### Step 5 — Set your domain in nginx.conf
Edit `nginx/nginx.conf` and replace `yourdomain.com` with your actual domain:
```nginx
server_name yourdomain.com www.yourdomain.com;
```

Also update `NEXT_PUBLIC_API_URL` in `.env`:
```env
NEXT_PUBLIC_API_URL=https://yourdomain.com
```

And tighten CORS in `backend/main.py`:
```python
origins = ["https://yourdomain.com", "https://www.yourdomain.com"]
```

#### Step 6 — Get SSL certificate (free via Let's Encrypt)
```bash
# On the server, install certbot
sudo apt install certbot -y

# Get certificate (stop nginx first if running)
sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# Certificates will be at:
# /etc/letsencrypt/live/yourdomain.com/fullchain.pem
# /etc/letsencrypt/live/yourdomain.com/privkey.pem
```

Update `docker-compose.yml` nginx volumes to point to the real cert paths:
```yaml
nginx:
  volumes:
    - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
    - /etc/letsencrypt/live/yourdomain.com:/etc/nginx/certs:ro
```

#### Step 7 — Start in production mode
```bash
bash scripts/setup.sh

# Start nginx (production profile)
docker compose --profile production up -d nginx
```

#### Step 8 — Set up auto-renewal for SSL
```bash
# Add to crontab
(crontab -l; echo "0 3 * * * certbot renew --quiet && docker compose restart nginx") | crontab -
```

Your app is now live at https://yourdomain.com

---

### Option B — Railway / Render / Fly.io (easier, no GPU)

These platforms don't support GPU for Ollama, so inference runs on CPU (slower but works for testing).

#### Railway (simplest)

1. Push your code to GitHub (**without .env**)
2. Go to https://railway.app → New Project → Deploy from GitHub
3. Add each service separately (they support multiple services per project)
4. Set all environment variables in the Railway dashboard under **Variables**
5. For the Ollama container, use the `ollama/ollama` image and set env vars manually
6. Set `NEXT_PUBLIC_API_URL` to your Railway backend URL

#### Render

1. Create a Web Service for the backend (`backend/` directory, build command: `pip install -r requirements.txt`, start command: `uvicorn main:app --host 0.0.0.0 --port 8000`)
2. Create a Static Site or Web Service for the frontend
3. Add a PostgreSQL database from the Render dashboard (it gives you a `DATABASE_URL`)
4. Add a Redis instance from the Render dashboard
5. Set all env vars in the Environment tab — never in code

---

## Useful commands

```bash
# View logs for all services
docker compose logs -f

# View logs for a specific service
docker compose logs -f backend
docker compose logs -f worker

# Stop everything
docker compose down

# Stop and wipe all data (destructive!)
docker compose down -v

# Rebuild after code changes
docker compose up -d --build backend frontend

# Open a shell in the backend container
docker compose exec backend bash

# Manually trigger the pipeline via API
curl -X POST http://localhost:8000/api/pipeline/run \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# Check Ollama model is loaded
curl http://localhost:11434/api/tags

# Check GPU usage
nvidia-smi
```

---

## Architecture overview

```
Browser
  │
  ▼
Next.js (port 3000)
  │   React Query fetches
  ▼
FastAPI (port 8000)
  │
  ├── Auth (JWT)
  ├── CRUD routes → PostgreSQL + pgvector
  ├── POST /pipeline/run → enqueues ARQ job
  │
ARQ Worker (Redis-backed)
  │
  └── LangGraph Pipeline
        ├── TrendAgent    (Reddit API, YouTube API, pytrends)
        ├── SummarizerAgent ──┐
        ├── IdeaAgent         ├── Ollama: mistral:7b-instruct-q4_K_M
        ├── HookAgent         │   RTX 4050 6GB GPU
        └── PlannerAgent  ────┘
              │
              └── Saves to PostgreSQL

AnalyticsAgent (triggered on POST /analytics)
  └── Ollama → recommendations → PostgreSQL
```

---

## Troubleshooting

**Ollama not using GPU:**
```bash
docker compose logs ollama | grep -i gpu
# Should say: "GPU detected" or "CUDA"
# If not, reinstall nvidia-container-toolkit and restart Docker
```

**Backend fails to start (DB connection error):**
```bash
# Make sure postgres is healthy first
docker compose ps
# Check POSTGRES_HOST=postgres in .env (not localhost)
```

**Pipeline returns no trends (Reddit/YouTube errors):**
```bash
# Check your API credentials in .env
docker compose logs worker | grep -i error
# Reddit: make sure app type is "script" not "web app"
# YouTube: enable "YouTube Data API v3" in Google Cloud Console
```

**Out of memory on GPU:**
```bash
# Reduce model memory fraction in .env
OLLAMA_GPU_MEMORY_FRACTION=0.80
docker compose restart ollama
```
