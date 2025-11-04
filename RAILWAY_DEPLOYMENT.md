# Railway Deployment Guide - Step by Step

## Prerequisites

1. **GitHub Account** - You'll need to push your code to GitHub first
2. **Railway Account** - Sign up at [railway.app](https://railway.app) (free $5/month credit)

## Step-by-Step Deployment

### Step 1: Prepare Your Code for GitHub

1. **Initialize Git repository** (if not already done):
   ```bash
   cd /Users/gamma/Work/anna
   git init
   ```

2. **Create .gitignore** (already created, but verify it includes):
   - `venv/`
   - `__pycache__/`
   - `uploads/`
   - `.env`

3. **Add all files**:
   ```bash
   git add .
   git commit -m "Initial commit - Palm Fruit Ripeness Detector"
   ```

### Step 2: Push to GitHub

1. **Create a new repository on GitHub**:
   - Go to [github.com](https://github.com)
   - Click "New repository"
   - Name it (e.g., "palm-fruit-ripeness-detector")
   - Don't initialize with README (you already have files)
   - Click "Create repository"

2. **Push your code**:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   git branch -M main
   git push -u origin main
   ```

   **Important**: The model file (109MB) will take a while to upload. Make sure you have a good internet connection.

### Step 3: Deploy on Railway

#### Option A: Using Railway Web Interface (Easiest)

1. **Go to Railway**:
   - Visit [railway.app](https://railway.app)
   - Sign up or log in (you can use GitHub to sign in)

2. **Create New Project**:
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Authorize Railway to access your GitHub if prompted
   - Select your repository (`palm-fruit-ripeness-detector` or whatever you named it)

3. **Railway Auto-Detection**:
   - Railway will automatically detect it's a Python project
   - It will find `requirements.txt` and install dependencies
   - It will run `app.py` automatically

4. **Wait for Deployment**:
   - Railway will build and deploy your app
   - This may take 5-10 minutes (installing dependencies + loading model)
   - Watch the build logs in the Railway dashboard

5. **Get Your URL**:
   - Once deployed, Railway will give you a URL like: `your-app.railway.app`
   - Click on your service → Settings → Generate Domain
   - Your app will be live at that URL!

#### Option B: Using Railway CLI (Advanced)

1. **Install Railway CLI**:
   ```bash
   npm i -g @railway/cli
   ```

2. **Login**:
   ```bash
   railway login
   ```

3. **Initialize and Deploy**:
   ```bash
   cd /Users/gamma/Work/anna
   railway init
   railway up
   ```

### Step 4: Verify Deployment

1. **Visit your Railway URL**:
   - You should see the loading indicator and terminal logs
   - Wait for the model to load (first time may take a few minutes)

2. **Test the app**:
   - Upload an image of a palm fruit
   - Check if detection works

## Important Notes

### Model File Size
- The model file is 109MB, which is fine for Railway
- Upload to GitHub may take time (10-30 minutes depending on connection)
- Railway will handle it automatically

### Environment Variables
Railway automatically sets:
- `PORT` - Your app already uses this ✅
- `HOST` - Set to `0.0.0.0` ✅

### Build Time
- First deployment: ~5-10 minutes (installing dependencies)
- Model loading: ~2-5 minutes (first request or on startup)
- Subsequent deployments: Faster (Railway caches dependencies)

### Free Tier Limits
- **$5/month credit** - Usually enough for a small app
- **No sleep/wake** - App stays running
- **Automatic scaling** - Handles traffic spikes

## Troubleshooting

### If deployment fails:
1. Check build logs in Railway dashboard
2. Verify `requirements.txt` is correct
3. Make sure model file is committed to GitHub
4. Check that `app.py` uses `PORT` environment variable (it does ✅)

### If model doesn't load:
1. Check Railway logs for errors
2. Verify model file path is correct
3. Check that model file size is correct (109MB)

## Monitoring

- View logs: Railway dashboard → Your service → Logs
- View metrics: Railway dashboard → Metrics
- Restart service: Railway dashboard → Restart

## Custom Domain (Optional)

1. Go to Railway dashboard → Your service → Settings
2. Click "Generate Domain" or add custom domain
3. Your app will be accessible at your custom domain

## Success!

Once deployed, your app will be live and accessible to anyone with the URL!

