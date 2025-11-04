from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import numpy as np
from PIL import Image
import io
import base64
import torch
import sys
import logging
import threading
from io import StringIO
from contextlib import redirect_stdout, redirect_stderr

# Add yolov5 path to sys.path first
YOLOV5_DIR = os.path.join(os.path.dirname(__file__), 'models', 'yolov5')
sys.path.insert(0, YOLOV5_DIR)

# Patch torch.load to handle PyTorch 2.6+ weights_only requirement
# This must be done after adding yolov5 to path but before importing from it
# YOLOv5 model weights require weights_only=False
_original_torch_load = torch.load
def _patched_torch_load(*args, **kwargs):
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return _original_torch_load(*args, **kwargs)
torch.load = _patched_torch_load

# Also patch it in the torch module to ensure it's used everywhere
import torch.serialization
_original_torch_serialization_load = torch.serialization.load
def _patched_torch_serialization_load(*args, **kwargs):
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return _original_torch_serialization_load(*args, **kwargs)
torch.serialization.load = _patched_torch_serialization_load

app = Flask(__name__, static_folder='static')
CORS(app)

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# Create uploads directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Model path
MODEL_PATH = os.path.join('models', 'weights', 'YOLOv5-CBAM-TR-BiFPN.pt')
YOLOV5_PATH = os.path.join('models', 'yolov5')

# Global model variable and loading state
model = None
model_loading = False
model_loaded = False
model_logs = []
model_loading_lock = threading.Lock()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def add_log(message):
    """Add a log message to the model logs"""
    global model_logs
    with model_loading_lock:
        model_logs.append(message)
        # Keep only last 100 log messages
        if len(model_logs) > 100:
            model_logs = model_logs[-100:]

def load_model():
    """Load YOLOv5 model for palm fruit ripeness detection"""
    global model, model_loading, model_loaded
    if model is None and not model_loading:
        with model_loading_lock:
            if model_loading:
                return None
            model_loading = True
            model_logs.clear()
        
        try:
            add_log("Starting model loading...")
            
            # Check if model file exists and is valid (not a Git LFS pointer)
            if not os.path.exists(MODEL_PATH):
                add_log(f"ERROR: Model file not found at {MODEL_PATH}")
                model = None
                model_loaded = False
                return None
            
            # Check if file is a Git LFS pointer (too small)
            file_size = os.path.getsize(MODEL_PATH)
            add_log(f"Model file size: {file_size / (1024*1024):.2f} MB")
            
            if file_size < 1024:  # Less than 1KB is likely a pointer file
                add_log("ERROR: Model file appears to be a Git LFS pointer file")
                model = None
                model_loaded = False
                return None
            
            # Capture stdout and stderr for logging
            stdout_capture = StringIO()
            stderr_capture = StringIO()
            
            add_log("Loading YOLOv5 model...")
            with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                # Load model directly using attempt_load (more efficient, doesn't need full hub interface)
                from models.experimental import attempt_load
                from models.common import AutoShape
                from utils.torch_utils import select_device
                
                device = select_device('')
                model = attempt_load(MODEL_PATH, device=device)
                model.eval()  # Set to evaluation mode
                
                # Wrap model with AutoShape to handle numpy/PIL inputs
                # This allows the model to accept numpy arrays, PIL Images, etc.
                model = AutoShape(model)
            
            # Capture logs from stdout and stderr
            stdout_output = stdout_capture.getvalue()
            stderr_output = stderr_capture.getvalue()
            
            if stdout_output:
                for line in stdout_output.strip().split('\n'):
                    if line.strip():
                        add_log(line.strip())
            
            if stderr_output:
                for line in stderr_output.strip().split('\n'):
                    if line.strip():
                        add_log(f"WARN: {line.strip()}")
            
            add_log(f"Model loaded successfully from {MODEL_PATH}")
            model_loaded = True
            
        except Exception as e:
            add_log(f"ERROR: Failed to load model: {str(e)}")
            model = None
            model_loaded = False
        finally:
            with model_loading_lock:
                model_loading = False
    
    return model

def analyze_ripeness(image):
    """
    Analyze palm fruit ripeness using YOLOv5 model.
    Returns: ripeness level (unripe, semi-ripe, ripe) and confidence score
    """
    # Convert PIL Image to numpy array
    if isinstance(image, Image.Image):
        img_array = np.array(image)
    else:
        img_array = image
    
    # Ensure RGB format
    if len(img_array.shape) == 3 and img_array.shape[2] == 4:
        img_array = img_array[:, :, :3]  # Remove alpha channel
    
    # Load model
    model = load_model()
    if model is None:
        raise RuntimeError("YOLOv5 model could not be loaded. Please ensure the model file is available.")
    
    # Run inference
    results = model(img_array)
    
    # Parse results
    detections = results.xyxy[0].cpu().numpy()  # Get bounding boxes
    confidences = results.xyxy[0][:, 4].cpu().numpy() if len(detections) > 0 else []
    class_ids = results.xyxy[0][:, 5].cpu().numpy().astype(int) if len(detections) > 0 else []
    
    # Get class names from model
    class_names = model.names if hasattr(model, 'names') else {}
    
    # Count detections by class
    ripeness_counts = {}
    
    for i, class_id in enumerate(class_ids):
        class_name = class_names.get(int(class_id), f"class_{int(class_id)}")
        confidence = float(confidences[i])
        
        # Normalize class names to our expected format
        class_name_lower = class_name.lower()
        if 'unripe' in class_name_lower or class_id == 0:
            ripeness_key = 'unripe'
        elif 'semi' in class_name_lower or 'semi-ripe' in class_name_lower or class_id == 1:
            ripeness_key = 'semi-ripe'
        elif 'ripe' in class_name_lower or class_id == 2:
            ripeness_key = 'ripe'
        else:
            ripeness_key = class_name
        
        if ripeness_key not in ripeness_counts:
            ripeness_counts[ripeness_key] = {'count': 0, 'confidence': 0}
        
        ripeness_counts[ripeness_key]['count'] += 1
        ripeness_counts[ripeness_key]['confidence'] += confidence
    
    # Determine overall ripeness
    if len(ripeness_counts) == 0:
        raise ValueError("No palm fruits detected in the image. Please upload an image containing palm fruits.")
    
    # Get the most common ripeness class
    most_common = max(ripeness_counts.items(), key=lambda x: x[1]['count'])
    ripeness = most_common[0]
    avg_confidence = most_common[1]['confidence'] / most_common[1]['count'] if most_common[1]['count'] > 0 else 0.5
    
    # Map to expected format
    if 'unripe' in ripeness.lower():
        ripeness = 'unripe'
    elif 'semi' in ripeness.lower():
        ripeness = 'semi-ripe'
    else:
        ripeness = 'ripe'
    
    # Get image dimensions for bounding box normalization
    img_height, img_width = img_array.shape[:2] if len(img_array.shape) >= 2 else (image.height, image.width)
    
    # Extract bounding boxes with class information
    bounding_boxes = []
    for i, detection in enumerate(detections):
        x1, y1, x2, y2 = float(detection[0]), float(detection[1]), float(detection[2]), float(detection[3])
        conf = float(confidences[i])
        class_id = int(class_ids[i])
        class_name = class_names.get(class_id, f"class_{class_id}")
        
        # Normalize class name
        class_name_lower = class_name.lower()
        if 'unripe' in class_name_lower or class_id == 0:
            ripeness_label = 'unripe'
        elif 'semi' in class_name_lower or 'semi-ripe' in class_name_lower or class_id == 1:
            ripeness_label = 'semi-ripe'
        elif 'ripe' in class_name_lower or class_id == 2:
            ripeness_label = 'ripe'
        else:
            ripeness_label = class_name
        
        bounding_boxes.append({
            "x1": round(x1, 2),
            "y1": round(y1, 2),
            "x2": round(x2, 2),
            "y2": round(y2, 2),
            "confidence": round(conf, 2),
            "class": ripeness_label,
            "width": round(x2 - x1, 2),
            "height": round(y2 - y1, 2)
        })
    
    return {
        "ripeness": ripeness,
        "confidence": round(float(avg_confidence), 2),
        "detections_count": len(detections),
        "bounding_boxes": bounding_boxes,
        "image_dimensions": {
            "width": int(img_width),
            "height": int(img_height)
        }
    }


@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/detect', methods=['POST'])
def detect_ripeness():
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Please upload an image (png, jpg, jpeg, gif, webp)'}), 400
        
        # Read image
        image_data = file.read()
        image = Image.open(io.BytesIO(image_data))
        
        # Analyze ripeness
        result = analyze_ripeness(image)
        
        return jsonify({
            'success': True,
            'result': result
        })
    
    except Exception as e:
        return jsonify({'error': f'Error processing image: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'})

@app.route('/api/model-status', methods=['GET'])
def model_status():
    """Get model loading status and logs"""
    global model, model_loading, model_loaded, model_logs
    with model_loading_lock:
        return jsonify({
            'loaded': model_loaded,
            'loading': model_loading,
            'ready': model is not None,
            'logs': model_logs.copy()
        })

if __name__ == '__main__':
    try:
        # Start model loading in background thread
        def load_model_background():
            load_model()
        
        model_thread = threading.Thread(target=load_model_background, daemon=True)
        model_thread.start()
        
        # Get port from environment variable (for production) or default to 5002
        # Note: Port 5000 is often used by macOS AirPlay Receiver
        port = int(os.environ.get('PORT', 5002))
        host = os.environ.get('HOST', '127.0.0.1')
        debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
        
        print(f"Starting Flask app on {host}:{port}")
        try:
            app.run(host=host, port=port, debug=debug, use_reloader=False)
        except OSError as port_error:
            if "Address already in use" in str(port_error) or "address already in use" in str(port_error):
                print(f"\n⚠️  Port {port} is already in use!")
                print(f"On macOS, port 5000 is often used by AirPlay Receiver.")
                print(f"\nSolutions:")
                print(f"  1. Use a different port: PORT=5002 python app.py")
                print(f"  2. Disable AirPlay Receiver: System Settings → General → AirDrop & Handoff → AirPlay Receiver")
                raise
    except OSError as e:
        if "Address already in use" in str(e) or "address already in use" in str(e):
            print(f"ERROR: Port {port} is already in use. Please kill the process using it or use a different port.")
            print(f"To find and kill the process: lsof -ti:{port} | xargs kill -9")
            print(f"Or set a different port: PORT=5002 python app.py")
        else:
            print(f"ERROR: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Failed to start app: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

