# Deployment Guide

## Free Hosting Options

### Option 1: Railway (Recommended - Easiest)

1. **Sign up** at [railway.app](https://railway.app) (free $5/month credit)

2. **Install Railway CLI** (optional but helpful):
   ```bash
   npm i -g @railway/cli
   ```

3. **Deploy**:
   ```bash
   railway login
   railway init
   railway up
   ```

   Or use the web interface:
   - Go to railway.app
   - Click "New Project"
   - Connect your GitHub repository
   - Railway will auto-detect Python and deploy

4. **Set environment variables** (if needed):
   - Railway will automatically detect requirements.txt

### Option 2: Render

1. **Sign up** at [render.com](https://render.com)

2. **Create a new Web Service**:
   - Connect your GitHub repository
   - Select "Python 3" environment
   - Build command: `pip install -r requirements.txt`
   - Start command: `python app.py`

3. **Note**: Free tier apps sleep after 15 minutes of inactivity

### Option 3: Fly.io

1. **Sign up** at [fly.io](https://fly.io)

2. **Install Fly CLI**:
   ```bash
   curl -L https://fly.io/install.sh | sh
   ```

3. **Deploy**:
   ```bash
   fly launch
   ```

### Option 4: PythonAnywhere

1. **Sign up** at [pythonanywhere.com](https://www.pythonanywhere.com)

2. **Upload your files** via their web interface

3. **Note**: Free tier has limited disk space (512MB) - may not fit the 109MB model file

## Important Notes

- **Model File**: Make sure the model file (`YOLOv5-CBAM-TR-BiFPN.pt`) is included in your repository or uploaded separately
- **Environment**: All platforms support Python 3.9+
- **Dependencies**: `requirements.txt` will be automatically installed
- **Port**: Platforms will provide a `PORT` environment variable - update `app.py` to use it if needed

## Updating app.py for Production

For platforms that provide a PORT environment variable, update the last line of `app.py`:

```python
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
```

