import os
import cv2
import base64
import numpy as np
from flask import Flask, render_template, Response, jsonify, request
from database import init_db, get_session, User, AttendanceLog
from face_engine import FaceEngine
from datetime import datetime

app = Flask(__name__)

# Initialize database and face engine
init_db()
engine = FaceEngine()

camera = cv2.VideoCapture(0)
if not camera.isOpened():
    print("[SERVER] Error: Could not open webcam.")

def generate_frames():
    while True:
        success, frame = camera.read()
        if not success:
            print("[SERVER] Error: Failed to capture frame from camera.")
            break
        else:
            try:
                # Process frame for face recognition
                annotated_frame = engine.process_frame(frame)
                
                # Encode as JPEG
                ret, buffer = cv2.imencode('.jpg', annotated_frame)
                frame = buffer.tobytes()
                
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
            except Exception as e:
                print(f"[SERVER] Processing error: {e}")
                break

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/logs', methods=['GET'])
def get_logs():
    session = get_session()
    logs = session.query(AttendanceLog).order_by(AttendanceLog.timestamp.desc()).limit(50).all()
    
    result = []
    for log in logs:
        result.append({
            'id': log.id,
            'name': log.user.name,
            'timestamp': log.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        })
    
    session.close()
    return jsonify(result)

@app.route('/api/register', methods=['POST'])
def register_user():
    if 'image' not in request.files or 'name' not in request.form:
        return jsonify({'error': 'Missing image or name'}), 400
        
    file = request.files['image']
    name = request.form['name']
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    filename = f"{name}.jpg"
    filepath = os.path.join(engine.dataset_path, filename)
    file.save(filepath)
    print(f"[SERVER] New image saved for {name} at {filepath}")
    
    # Reload faces to include the new one
    engine.reload_faces()
    print(f"[SERVER] Face database reloaded.")
    
    return jsonify({'success': True, 'message': f'Successfully registered {name}'})

@app.route('/api/batch_upload', methods=['POST'])
def batch_upload():
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
        
    file = request.files['image']
    
    # Read image from file stream directly into numpy array for cv2
    file_bytes = np.frombuffer(file.read(), np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    
    if img is None:
        return jsonify({'error': 'Invalid image format'}), 400
        
    # Process the image with the face engine
    annotated_img = engine.process_frame(img)
    
    # Convert annotated image to base64 to send back to frontend
    _, buffer = cv2.imencode('.jpg', annotated_img)
    base64_image = base64.b64encode(buffer).decode('utf-8')
    
    return jsonify({
        'success': True, 
        'message': 'Batch attendance processed successfully!',
        'annotated_image': f'data:image/jpeg;base64,{base64_image}'
    })

if __name__ == '__main__':
    app.run(debug=True, threaded=True, use_reloader=False)
