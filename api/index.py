from http.server import BaseHTTPRequestHandler
import json
import base64
import io
from PIL import Image
import numpy as np
import cgi
import tempfile
import os

def analyze_ripeness(image):
    """
    Analyze palm fruit ripeness based on color analysis.
    Returns: ripeness level (unripe, semi-ripe, ripe) and confidence score
    """
    # Convert to RGB if needed
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Convert to numpy array
    img_array = np.array(image)
    
    # Calculate average color
    avg_color = np.mean(img_array.reshape(-1, 3), axis=0)
    r, g, b = avg_color
    
    # Calculate color ratios
    total = r + g + b + 0.01  # Avoid division by zero
    r_ratio = r / total
    g_ratio = g / total
    b_ratio = b / total
    
    # Calculate brightness
    brightness = np.mean(img_array)
    
    # Ripeness classification based on color characteristics
    # Green/yellow = unripe, Yellow/orange = semi-ripe, Brown/black = ripe
    if g_ratio > 0.35 or (g_ratio > r_ratio and brightness > 100):
        # High green component = unripe
        ripeness = "unripe"
        confidence = min(0.95, 0.6 + (g_ratio - 0.3) * 0.5)
        color_indicator = "green/yellow"
    elif r_ratio > 0.4 and brightness > 80:
        # High red/orange component with good brightness = semi-ripe
        ripeness = "semi-ripe"
        confidence = min(0.95, 0.65 + (r_ratio - 0.35) * 0.3)
        color_indicator = "yellow/orange"
    elif brightness < 100 or (r_ratio > 0.35 and g_ratio < 0.3):
        # Low brightness or brown tones = ripe
        ripeness = "ripe"
        confidence = min(0.95, 0.7 + (0.5 - brightness/200))
        color_indicator = "brown/black"
    else:
        # Default classification
        if brightness > 120:
            ripeness = "semi-ripe"
            confidence = 0.6
            color_indicator = "yellow/orange"
        else:
            ripeness = "ripe"
            confidence = 0.65
            color_indicator = "brown/black"
    
    return {
        "ripeness": ripeness,
        "confidence": round(confidence, 2),
        "color_indicator": color_indicator,
        "color_values": {
            "red": round(float(r), 1),
            "green": round(float(g), 1),
            "blue": round(float(b), 1)
        },
        "brightness": round(float(brightness), 1)
    }

class handler(BaseHTTPRequestHandler):
    def _send_cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
    
    def do_OPTIONS(self):
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()
    
    def do_GET(self):
        path = self.path.split('?')[0]  # Remove query params
        if path == '/api/health' or path.endswith('/health'):
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self._send_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'healthy'}).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        path = self.path.split('?')[0]  # Remove query params
        if path == '/api/detect' or path.endswith('/detect'):
            try:
                content_type = self.headers.get('Content-Type', '')
                
                # Parse multipart/form-data
                if 'multipart/form-data' in content_type:
                    # Get boundary
                    boundary = content_type.split('boundary=')[-1].encode()
                    
                    # Read all data
                    content_length = int(self.headers.get('Content-Length', 0))
                    post_data = self.rfile.read(content_length)
                    
                    # Find image in multipart data
                    image_data = None
                    parts = post_data.split(b'--' + boundary)
                    
                    for part in parts:
                        if b'name="image"' in part or b'filename=' in part:
                            # Find the image data section
                            header_end = part.find(b'\r\n\r\n')
                            if header_end != -1:
                                image_data = part[header_end + 4:]
                                # Remove trailing boundary markers
                                image_data = image_data.rstrip(b'\r\n--')
                                if image_data:
                                    break
                    
                    if not image_data:
                        self.send_response(400)
                        self.send_header('Content-Type', 'application/json')
                        self._send_cors_headers()
                        self.end_headers()
                        self.wfile.write(json.dumps({'error': 'No image file provided'}).encode())
                        return
                    
                    # Process image
                    image = Image.open(io.BytesIO(image_data))
                    result = analyze_ripeness(image)
                    
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self._send_cors_headers()
                    self.end_headers()
                    self.wfile.write(json.dumps({
                        'success': True,
                        'result': result
                    }).encode())
                else:
                    self.send_response(400)
                    self.send_header('Content-Type', 'application/json')
                    self._send_cors_headers()
                    self.end_headers()
                    self.wfile.write(json.dumps({'error': 'Content-Type must be multipart/form-data'}).encode())
                
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(json.dumps({'error': f'Error processing image: {str(e)}'}).encode())
        else:
            self.send_response(404)
            self.end_headers()

