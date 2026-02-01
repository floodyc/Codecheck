# CodeCheck Deployment Guide

This guide covers deploying CodeCheck to production using Vercel (frontend) and Render (backend).

## Architecture Overview

```
┌─────────────────┐         ┌─────────────────┐
│                 │         │                 │
│  Vercel         │  API    │  Render         │
│  (Frontend)     │────────▶│  (Backend)      │
│  Next.js        │         │  FastAPI        │
│                 │         │                 │
└─────────────────┘         └─────────────────┘
```

## Prerequisites

- GitHub account with this repository
- [Vercel account](https://vercel.com) (free tier available)
- [Render account](https://render.com) (free tier available)

---

## Step 1: Deploy Backend to Render

### Option A: Using Render Blueprint (Recommended)

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click **New** → **Blueprint**
3. Connect your GitHub repository
4. Render will automatically detect `render.yaml`
5. Click **Apply** to deploy

### Option B: Manual Setup

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click **New** → **Web Service**
3. Connect your GitHub repository
4. Configure the service:

   | Setting | Value |
   |---------|-------|
   | **Name** | `codecheck-api` |
   | **Runtime** | Python 3 |
   | **Build Command** | `pip install -r backend/requirements.txt` |
   | **Start Command** | `cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT` |

5. Add environment variables:
   - `PYTHON_VERSION`: `3.11`
   - `DEBUG`: `false`

6. Click **Create Web Service**

### Verify Backend Deployment

After deployment, your backend URL will be something like:
```
https://codecheck-api.onrender.com
```

Test it by visiting:
- Health check: `https://codecheck-api.onrender.com/health`
- API docs: `https://codecheck-api.onrender.com/docs`

**Save this URL** - you'll need it for the frontend deployment.

---

## Step 2: Deploy Frontend to Vercel

### Option A: Using Vercel Dashboard

1. Go to [Vercel Dashboard](https://vercel.com/dashboard)
2. Click **Add New** → **Project**
3. Import your GitHub repository
4. Configure the project:

   | Setting | Value |
   |---------|-------|
   | **Framework Preset** | Next.js |
   | **Root Directory** | `.` (default) |
   | **Build Command** | `npm run build` |
   | **Output Directory** | `.next` |

5. Add environment variable:
   - Click **Environment Variables**
   - Add `NEXT_PUBLIC_API_URL` = `https://your-render-url.onrender.com`

   **Important**: Replace with your actual Render backend URL from Step 1

6. Click **Deploy**

### Option B: Using Vercel CLI

```bash
# Install Vercel CLI
npm i -g vercel

# Login to Vercel
vercel login

# Deploy (from project root)
vercel

# For production deployment
vercel --prod
```

When prompted for environment variables, add:
```
NEXT_PUBLIC_API_URL=https://your-render-url.onrender.com
```

### Using Vercel Environment Secrets (Recommended for Production)

1. In Vercel Dashboard, go to your project → **Settings** → **Environment Variables**
2. Create a secret:
   - Name: `codecheck_api_url`
   - Value: Your Render backend URL
   - Environment: Production, Preview, Development
3. The `vercel.json` is already configured to use `@codecheck_api_url`

---

## Step 3: Verify Deployment

### Test the Full Stack

1. Open your Vercel frontend URL
2. Fill in building details
3. Submit for compliance check
4. Verify results are returned from the backend

### Common Issues

#### CORS Errors
The backend is configured to allow requests from any origin. If you see CORS errors:
- Verify the backend is running
- Check the `NEXT_PUBLIC_API_URL` is correct
- Ensure no trailing slash in the URL

#### API Connection Errors
- Verify your Render backend is active (free tier may sleep after inactivity)
- Check the health endpoint: `https://your-api.onrender.com/health`
- Review Render logs for errors

#### Build Failures
- Check Node.js version (requires 18+)
- Check Python version (requires 3.11+)
- Review build logs in Vercel/Render dashboards

---

## Environment Variables Reference

### Frontend (Vercel)

| Variable | Required | Description |
|----------|----------|-------------|
| `NEXT_PUBLIC_API_URL` | Yes | Backend API URL (e.g., `https://codecheck-api.onrender.com`) |

### Backend (Render)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DEBUG` | No | `false` | Enable debug mode |
| `HOST` | No | `0.0.0.0` | Server host |
| `PORT` | No | `8000` | Server port (Render sets this automatically) |
| `PYTHON_VERSION` | Yes | - | Python version (`3.11`) |

---

## Updating Deployments

Both Vercel and Render support automatic deployments:

- **Vercel**: Auto-deploys on push to `main` branch
- **Render**: Auto-deploys on push to `main` branch (if enabled)

To trigger manual redeployment:
- **Vercel**: Dashboard → Deployments → Redeploy
- **Render**: Dashboard → Manual Deploy

---

## Cost Considerations

### Free Tier Limits

**Vercel Free:**
- 100GB bandwidth/month
- Serverless function execution limits
- Good for small to medium traffic

**Render Free:**
- Services spin down after 15 mins of inactivity
- 750 hours/month of runtime
- Good for development and low-traffic production

### Scaling Up

For production workloads:
- **Vercel Pro**: $20/month - More bandwidth, no cold starts
- **Render Starter**: $7/month - Always-on, more resources
