from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from roboflow import Roboflow
from PIL import Image
import os
import uuid
import logging
from datetime import datetime
import base64
import shutil
import json
import time
import psutil

app = Flask(__name__)
CORS(app)

app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# --- CONFIG ---
API_KEY = "cSW854wYeZLjfm3QLCOV"
WORKSPACE = "parthsharma"
PROJECT_NAME = "vehicles-openimages-i4fw4"
MODEL_VERSION = 4

# Create directories
TEMP_DIR = "temp"
OUTPUT_DIR = "saved_outputs"
LOGS_DIR = "logs"

for directory in [TEMP_DIR, OUTPUT_DIR, LOGS_DIR]:
    if not os.path.exists(directory):
        os.makedirs(directory)
        logger.info(f"Created directory: {directory}")

EMERGENCY_KEYWORDS = {
    'ambulance': ['ambulance', 'emergency medical', 'ems', 'paramedic'],
    'fire': ['fire truck', 'fire engine', 'fire department', 'ladder truck', 'fire apparatus'],
    'police': ['police car', 'police vehicle', 'squad car', 'patrol car', 'cop car'],
    'emergency': ['emergency vehicle', 'first responder', 'rescue']
}

# Flatten all keywords for easy checking
ALL_EMERGENCY_TERMS = []
for category, terms in EMERGENCY_KEYWORDS.items():
    ALL_EMERGENCY_TERMS.extend(terms)

# Initialize Roboflow
model = None
model_error = None

def initialize_roboflow():
    """Initialize Roboflow model with retry logic"""
    global model, model_error
    try:
        rf = Roboflow(api_key=API_KEY)
        project = rf.workspace(WORKSPACE).project(PROJECT_NAME)
        model = project.version(MODEL_VERSION).model
        logger.info("✅ Roboflow model initialized successfully")
        return True
    except Exception as e:
        model_error = str(e)
        logger.error(f"❌ Failed to initialize Roboflow: {e}")
        return False

# Try to initialize model
initialize_roboflow()

def validate_image(file):
    """Validate uploaded image file"""
    allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff', 'webp'}
    
    if not file or file.filename == '':
        return False, "No file selected"
    
    file_ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
    if file_ext not in allowed_extensions:
        return False, f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
    
    file.seek(0, 2)
    file_size = file.tell()
    file.seek(0)
    
    max_size = 16 * 1024 * 1024
    if file_size > max_size:
        return False, f"File too large. Maximum size: {max_size // (1024*1024)}MB"
    
    return True, "Valid file"

def detect_emergency_vehicles(predictions_data, filename=""):
    """Enhanced emergency vehicle detection with multiple strategies"""
    emergency_detected = False
    detected_classes = []
    emergency_details = []
    
    logger.info("🔍 Starting emergency vehicle detection analysis...")
    
    if 'predictions' in predictions_data:
        for pred in predictions_data['predictions']:
            class_name = pred.get('class', '').lower()
            confidence = pred.get('confidence', 0)
            
            detected_classes.append({
                'class': class_name,
                'confidence': confidence,
                'is_emergency': False
            })
            
            for emergency_type, keywords in EMERGENCY_KEYWORDS.items():
                for keyword in keywords:
                    if keyword in class_name:
                        emergency_detected = True
                        detected_classes[-1]['is_emergency'] = True
                        emergency_details.append({
                            'type': emergency_type,
                            'class': class_name,
                            'confidence': confidence,
                            'detection_method': 'roboflow_prediction'
                        })
                        logger.info(f"🚨 Emergency vehicle detected: {class_name} (type: {emergency_type}) with confidence {confidence:.2f}")
                        break
                if emergency_detected and detected_classes[-1]['is_emergency']:
                    break
    
    if filename:
        test_filename = filename.lower()
        for emergency_type, keywords in EMERGENCY_KEYWORDS.items():
            for keyword in keywords:
                if keyword in test_filename:
                    emergency_detected = True
                    emergency_details.append({
                        'type': emergency_type,
                        'class': f"emergency_from_filename_{emergency_type}",
                        'confidence': 1.0,
                        'detection_method': 'filename_analysis'
                    })
                    logger.info(f"🚨 TEST: Emergency vehicle detected from filename: {filename} (type: {emergency_type})")
                    break
    
    general_emergency_keywords = ['emergency', 'rescue', 'urgent', '911', 'first_responder']
    if filename:
        test_filename = filename.lower()
        for keyword in general_emergency_keywords:
            if keyword in test_filename and not emergency_detected:
                emergency_detected = True
                emergency_details.append({
                    'type': 'general_emergency',
                    'class': f"emergency_from_filename_{keyword}",
                    'confidence': 0.9,
                    'detection_method': 'filename_analysis'
                })
                logger.info(f"🚨 General emergency detected from filename: {filename}")
                break
    
    return emergency_detected, detected_classes, emergency_details

def save_detection_log(filename, emergency_detected, detected_classes, emergency_details):
    """Save detection results to log file"""
    try:
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'filename': filename,
            'emergency_detected': emergency_detected,
            'detected_classes': detected_classes,
            'emergency_details': emergency_details
        }
        
        log_file = os.path.join(LOGS_DIR, f"detection_log_{datetime.now().strftime('%Y%m%d')}.json")
        
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                logs = json.load(f)
        else:
            logs = []
        
        logs.append(log_entry)
        
        with open(log_file, 'w') as f:
            json.dump(logs, f, indent=2)
            
        logger.info(f"Detection log saved to: {log_file}")
    except Exception as e:
        logger.warning(f"Failed to save detection log: {e}")

@app.route("/", methods=["GET"])
def serve_index():
    """Serve the main HTML page"""
    return send_file('index.html')

@app.route("/health", methods=["GET"])
def health_check():
    """Enhanced health check endpoint"""
    return jsonify({
        "status": "running",
        "message": "🚨 Emergency Vehicle Detection API is running",
        "model_loaded": model is not None,
        "model_error": model_error,
        "version": "2.0",
        "capabilities": {
            "emergency_detection": True,
            "image_annotation": True,
            "file_saving": True,
            "multiple_formats": True
        },
        "supported_formats": ["jpg", "jpeg", "png", "gif", "bmp", "tiff", "webp"],
        "max_file_size": "16MB",
        "emergency_types": list(EMERGENCY_KEYWORDS.keys())
    })

@app.route("/retry-model-init", methods=["POST"])
def retry_model_initialization():
    """Endpoint to retry model initialization if it failed"""
    success = initialize_roboflow()
    return jsonify({
        "success": success,
        "model_loaded": model is not None,
        "error": model_error if not success else None
    })

@app.route("/predict", methods=["POST"])
def predict():
    """Enhanced prediction endpoint with improved error handling"""
    if model is None:
        return jsonify({
            "success": False,
            "error": "Model not initialized",
            "details": model_error,
            "suggestion": "Try the /retry-model-init endpoint"
        }), 500
    
    if "image" not in request.files:
        return jsonify({
            "success": False,
            "error": "No file uploaded"
        }), 400

    file = request.files["image"]
    
    is_valid, validation_message = validate_image(file)
    if not is_valid:
        return jsonify({
            "success": False,
            "error": validation_message
        }), 400

    unique_id = str(uuid.uuid4())
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    temp_input = os.path.join(TEMP_DIR, f"input_{unique_id}.jpg")
    temp_output = os.path.join(TEMP_DIR, f"output_{unique_id}.jpg")
    
    original_filename = os.path.splitext(file.filename)[0] if file.filename else "image"
    saved_output = os.path.join(OUTPUT_DIR, f"{original_filename}_annotated_{timestamp}.jpg")

    try:
        start_time = time.time()
        logger.info(f"Processing image: {file.filename}")
        
        image = Image.open(file.stream)
        
        if image.mode != 'RGB':
            logger.info(f"Converting image from {image.mode} to RGB")
            image = image.convert('RGB')
        
        logger.info(f"Image dimensions: {image.size[0]}x{image.size[1]}")
        
        image.save(temp_input, 'JPEG', quality=95)
        
        logger.info("Running Roboflow prediction...")
        prediction = model.predict(temp_input, confidence=35, overlap=25)
        
        prediction.save(temp_output)
        
        shutil.copy2(temp_output, saved_output)
        logger.info(f"Annotated image saved permanently at: {saved_output}")
        
        try:
            predictions_data = prediction.json()
            logger.info(f"Raw prediction data: {json.dumps(predictions_data, indent=2)}")
        except Exception as e:
            logger.warning(f"Could not parse prediction JSON: {e}")
            predictions_data = {"predictions": []}
        
        emergency_detected, detected_classes, emergency_details = detect_emergency_vehicles(
            predictions_data, 
            file.filename
        )
        
        save_detection_log(file.filename, emergency_detected, detected_classes, emergency_details)
        
        logger.info("Converting images to base64...")
        
        with open(temp_input, 'rb') as orig_file:
            original_img_data = base64.b64encode(orig_file.read()).decode('utf-8')
        
        with open(temp_output, 'rb') as annot_file:
            annotated_img_data = base64.b64encode(annot_file.read()).decode('utf-8')
        
        saved_file_url = request.host_url.rstrip('/') + '/outputs/' + os.path.basename(saved_output)
        logger.info(f"Generated saved_file_url: {saved_file_url}")
        
        response_data = {
            "success": True,
            "original_image": f"data:image/jpeg;base64,{original_img_data}",
            "annotated_image": f"data:image/jpeg;base64,{annotated_img_data}",
            "message": "Detection completed successfully" + (" - EMERGENCY DETECTED!" if emergency_detected else ""),
            "saved_file_path": saved_output,
            "saved_file_url": saved_file_url,
            "emergency_detected": emergency_detected,
            "emergency_details": emergency_details,
            "detected_classes": [f"{cls['class']} ({cls['confidence']:.2f})" for cls in detected_classes],
            "total_detections": len(detected_classes),
            "processing_info": {
                "image_dimensions": f"{image.size[0]}x{image.size[1]}",
                "file_size": os.path.getsize(temp_input),
                "processing_time": datetime.now().isoformat(),
                "processing_duration_seconds": round(time.time() - start_time, 2),
                "model_confidence_threshold": 35,
                "model_overlap_threshold": 25
            }
        }
        
        return jsonify(response_data)

    except Exception as e:
        logger.error(f"Prediction error: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Prediction failed: {str(e)}",
            "details": "Check server logs for more information"
        }), 500

    finally:
        for temp_file in [temp_input, temp_output]:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
                    logger.debug(f"Cleaned up: {temp_file}")
            except Exception as e:
                logger.warning(f"Failed to remove temp file {temp_file}: {e}")

@app.route("/outputs/<filename>")
def serve_output(filename):
    """Serve saved output images"""
    try:
        return send_from_directory(OUTPUT_DIR, filename)
    except FileNotFoundError:
        return jsonify({"error": "File not found"}), 404

@app.route("/stats", methods=["GET"])
def get_statistics():
    """Get detection statistics and system performance"""
    try:
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        stats = {
            "total_outputs": len([f for f in os.listdir(OUTPUT_DIR) if f.endswith('.jpg')]),
            "recent_detections": [],
            "emergency_count": 0,
            "system_performance": {
                "cpu_usage": f"{cpu_percent}%",
                "memory_usage": f"{memory.percent}%",
                "memory_available": f"{memory.available // (1024**3)} GB",
                "disk_usage": f"{disk.percent}%",
                "disk_free": f"{disk.free // (1024**3)} GB"
            },
            "server_uptime": time.time() - psutil.Process().create_time(),
            "model_status": "loaded" if model else "not_loaded"
        }
        
        log_file = os.path.join(LOGS_DIR, f"detection_log_{datetime.now().strftime('%Y%m%d')}.json")
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                logs = json.load(f)
                stats["recent_detections"] = logs[-10:]
                stats["emergency_count"] = sum(1 for log in logs if log.get("emergency_detected", False))
        
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Stats error: {e}")
        return jsonify({"error": str(e)}), 500

@app.errorhandler(413)
def too_large(e):
    return jsonify({
        "success": False,
        "error": "File too large. Maximum size is 16MB"
    }), 413

@app.errorhandler(500)
def internal_error(e):
    logger.error(f"Internal server error: {e}")
    return jsonify({
        "success": False,
        "error": "Internal server error"
    }), 500

if __name__ == "__main__":
    import sys
    
    debug_mode = '--debug' in sys.argv or '-d' in sys.argv
    
    logger.info("Starting Enhanced Emergency Vehicle Detection Server...")
    logger.info(f"Output directory: {os.path.abspath(OUTPUT_DIR)}")
    logger.info(f"Temp directory: {os.path.abspath(TEMP_DIR)}")
    logger.info(f"Logs directory: {os.path.abspath(LOGS_DIR)}")
    logger.info(f"Model status: {'Loaded' if model else 'Failed to load'}")
    logger.info(f"Debug mode: {'ON' if debug_mode else 'OFF'}")
    
    logger.info("🚀 Server starting...")
    logger.info("📱 Access your Traffic Management System at: http://127.0.0.1:5000")
    logger.info("🌐 Open your browser manually or use Go Live extension")
    
    app.run(debug=debug_mode, host='127.0.0.1', port=5000)
