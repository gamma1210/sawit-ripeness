# Palm Fruit Ripeness Detector

A simple web application that detects the ripeness of palm fruits from uploaded images using color analysis.

## Features

- 🌴 Upload images of palm fruits (drag & drop or click to upload)
- 🎯 Automatic ripeness classification (Unripe, Semi-ripe, Ripe)
- 📊 Detailed analysis including color values and brightness
- 💯 Confidence scores for each detection
- 🎨 Modern, responsive UI

## Installation

1. Clone or navigate to the project directory:
```bash
cd anna
```

2. Create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

1. Start the Flask server:
```bash
python app.py
```

2. Open your browser and navigate to:
```
http://127.0.0.1:5002
```
or
```
http://localhost:5002
```
(If `localhost` doesn't work, use `127.0.0.1` instead)

**Note:** The default port is 5002 instead of 5000 because macOS AirPlay Receiver often uses port 5000.

## How It Works

The application uses color analysis to determine palm fruit ripeness:

- **Unripe**: High green component (green/yellow fruits)
- **Semi-ripe**: High red/orange component with good brightness (yellow/orange fruits)
- **Ripe**: Low brightness or brown tones (brown/black fruits)

The algorithm analyzes the average color values and brightness of the uploaded image to classify the ripeness level.

## API Endpoints

- `GET /` - Serves the main web interface
- `POST /api/detect` - Accepts an image file and returns ripeness analysis
- `GET /api/health` - Health check endpoint

## Example API Usage

```bash
curl -X POST http://localhost:5002/api/detect \
  -F "image=@path/to/your/image.jpg"
```

## Project Structure

```
anna/
├── app.py              # Flask backend (for local development)
├── api/
│   └── index.py       # Serverless function (for Vercel)
├── static/
│   ├── index.html     # Frontend HTML
│   ├── styles.css     # Frontend styles
│   └── script.js      # Frontend JavaScript
├── vercel.json        # Vercel configuration
├── requirements.txt   # Python dependencies
├── .vercelignore     # Files to ignore on Vercel
└── README.md         # This file
```

## Free Deployment - Railway (Recommended)

### Quick Start

1. **Push code to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
   git push -u origin main
   ```

2. **Deploy on Railway**:
   - Go to [railway.app](https://railway.app) and sign up (free $5/month credit)
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Railway auto-detects Python and deploys automatically!

3. **Your app will be live** at `your-app.railway.app`

### Why Railway?

- ✅ **Free $5/month credit** (usually enough for small apps)
- ✅ **Supports large files** (109MB model is fine)
- ✅ **No sleep/wake issues** - app stays running
- ✅ **Easy GitHub integration** - automatic deployments
- ✅ **Auto-detects Python** - no configuration needed

### Detailed Steps

See `RAILWAY_DEPLOYMENT.md` for complete step-by-step instructions.

### Important Notes

- **Model File**: Make sure `models/weights/YOLOv5-CBAM-TR-BiFPN.pt` is committed to GitHub (109MB upload may take time)
- **Port**: The app automatically uses the `PORT` environment variable ✅
- **Dependencies**: Railway installs from `requirements.txt` automatically ✅

## Technologies Used

- **Backend**: Flask (Python) for local dev, Serverless functions for Vercel
- **Frontend**: HTML, CSS, JavaScript
- **Image Processing**: Pillow (PIL), NumPy

## License

This project is open source and available for use.

