# 🚦 Traffic Management System - Emergency Vehicle Detection

An AI-powered traffic management system that automatically detects emergency vehicles and controls traffic lights in real-time.

## 🌟 Features

- **🚨 Emergency Vehicle Detection**: Automatically detects ambulances, fire trucks, and police cars
- **🚦 Traffic Light Control**: Changes traffic lights based on emergency detection
- **📊 Real-time Analytics**: Performance monitoring and detection statistics
- **🖼️ Image Annotation**: Visual bounding boxes around detected vehicles
- **📱 Web Interface**: Modern, responsive web interface with debug mode
- **⚡ High Performance**: Fast processing with Roboflow AI model

## 🚀 Quick Start

### Option 1: Using Batch File (Recommended)
1. Double-click `start_server.bat`
2. Wait for "Server is running" message
3. Open your browser to `http://127.0.0.1:5000`

### Option 2: Manual Start
1. Open Command Prompt/PowerShell in the project folder
2. Run: `python app.py`
3. Open your browser to `http://127.0.0.1:5000`

## 📋 Requirements

- Python 3.8+
- Required packages (install with `pip install -r requirements.txt`):
  - Flask
  - Flask-CORS
  - Roboflow
  - Pillow (PIL)
  - psutil

## 🎯 How to Use

1. **Start the Server**: Run `start_server.bat` or `python app.py`
2. **Open Web Interface**: Navigate to `http://127.0.0.1:5000`
3. **Upload Image**: Click "Choose Image File" and select a vehicle image
4. **Analyze**: Click "🔍 Analyze Traffic" button
5. **View Results**: 
   - See original and annotated images
   - Check traffic light status (Red/Yellow/Green)
   - View detection details and performance stats

## 🔧 Debug Mode

Add `?debug=1` to the URL to enable debug mode:
- `http://127.0.0.1:5000/?debug=1`
- Shows real-time processing information
- Displays debug panel with detailed logs

## 📊 API Endpoints

- `GET /` - Main web interface
- `GET /health` - Server health check
- `POST /predict` - Upload image for analysis
- `GET /stats` - System statistics and performance
- `GET /outputs/<filename>` - Download saved images

## 🚨 Emergency Detection

The system detects these emergency vehicles:
- **Ambulance**: Medical emergency vehicles
- **Fire Truck**: Fire department vehicles
- **Police Car**: Law enforcement vehicles
- **Emergency**: General emergency vehicles

## 📁 Project Structure

```
traffic-management/
├── app.py                 # Main Flask application
├── index.html            # Web interface
├── start_server.bat      # Easy startup script
├── requirements.txt      # Python dependencies
├── saved_outputs/       # Annotated images
├── logs/                # Detection logs
└── temp/                # Temporary files
```

## ⚙️ Configuration

### Model Settings
- **Confidence Threshold**: 35% (adjustable in code)
- **Overlap Threshold**: 25% (adjustable in code)
- **Max File Size**: 16MB

### Emergency Keywords
The system uses keyword matching for enhanced detection:
- Ambulance: ambulance, emergency medical, ems, paramedic
- Fire: fire truck, fire engine, fire department, ladder truck
- Police: police car, police vehicle, squad car, patrol car

## 🔍 Troubleshooting

### Server Won't Start
- Check if Python is installed: `python --version`
- Install dependencies: `pip install -r requirements.txt`
- Check if port 5000 is available

### No Detections
- Try images with clear vehicle visibility
- Check if emergency vehicles are in the image
- Verify model is loaded (check server logs)

### Web Interface Issues
- Clear browser cache
- Check browser console for errors (F12)
- Try debug mode: `?debug=1`

## 📈 Performance Monitoring

The system tracks:
- Processing time per image
- CPU and memory usage
- Detection accuracy
- Emergency vehicle counts
- System uptime

## 🛠️ Development

### Adding New Emergency Types
1. Edit `EMERGENCY_KEYWORDS` in `app.py`
2. Add new vehicle types and keywords
3. Restart the server

### Customizing Detection Thresholds
1. Modify confidence and overlap thresholds in `app.py`
2. Adjust in the `model.predict()` call

## 📝 Logs

- **Detection Logs**: `logs/detection_log_YYYYMMDD.json`
- **Server Logs**: Console output with timestamps
- **Debug Logs**: Available in debug mode

## 🤝 Support

For issues or questions:
1. Check the debug panel (debug mode)
2. Review server logs
3. Check browser console for errors

## 📄 License

This project is for educational and demonstration purposes.

---

**🚦 Happy Traffic Management!** 🚦
