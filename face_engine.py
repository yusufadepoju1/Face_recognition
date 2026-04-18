import cv2
import os
import requests
import numpy as np
from datetime import datetime, timedelta
from database import get_session, User, AttendanceLog

class FaceEngine:
    def __init__(self, dataset_path='dataset', models_path='models'):
        self.dataset_path = dataset_path
        self.models_path = models_path
        
        if not os.path.exists(self.dataset_path):
            os.makedirs(self.dataset_path)
        if not os.path.exists(self.models_path):
            os.makedirs(self.models_path)
            
        # Model URLs (OpenCV Zoo)
        self.detector_url = "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"
        self.recognizer_url = "https://github.com/opencv/opencv_zoo/raw/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx"
        
        self.detector_path = os.path.join(self.models_path, "face_detection_yunet.onnx")
        self.recognizer_path = os.path.join(self.models_path, "face_recognition_sface.onnx")
        
        # Ensure models are downloaded
        self._ensure_models()
        
        # Initialize OpenCV Face Detector and Recognizer
        # We'll initialize detector with a score_threshold of 0.8 for better detection range
        self.detector = cv2.FaceDetectorYN.create(
            model=self.detector_path,
            config="",
            input_size=(320, 320),
            score_threshold=0.8,
            nms_threshold=0.3,
            top_k=5000
        )
        self.recognizer = cv2.FaceRecognizerSF.create(self.recognizer_path, "")
        
        self.known_face_encodings = []
        self.known_face_names = []
        self.load_known_faces()
        
        self.cooldown_minutes = 5
        # SFace Match thresholds: Cosine: 0.363, L2: 1.128
        self.cosine_threshold = 0.363

    def _ensure_models(self):
        for path, url in [(self.detector_path, self.detector_url), (self.recognizer_path, self.recognizer_url)]:
            if not os.path.exists(path):
                print(f"[ENGINE] Downloading model from {url}...")
                response = requests.get(url)
                with open(path, 'wb') as f:
                    f.write(response.content)
                print(f"[ENGINE] Model saved to {path}")

    def load_known_faces(self):
        self.known_face_encodings = []
        self.known_face_names = []
        session = get_session()
        
        print("[ENGINE] Loading known faces from dataset...")
        for filename in os.listdir(self.dataset_path):
            if filename.endswith(('.jpg', '.jpeg', '.png')):
                name = os.path.splitext(filename)[0]
                filepath = os.path.join(self.dataset_path, filename)
                
                img = cv2.imread(filepath)
                if img is None: 
                    print(f"[ENGINE] Warning: Could not read image {filename}")
                    continue
                
                # Detect face in the image to get landmarks
                self.detector.setInputSize((img.shape[1], img.shape[0]))
                _, faces = self.detector.detect(img)
                
                if faces is not None:
                    print(f"[ENGINE] Found face in {filename}, generating embedding...")
                    # Align and extract feature
                    face_feature = self.recognizer.feature(self.recognizer.alignCrop(img, faces[0]))
                    self.known_face_encodings.append(face_feature)
                    self.known_face_names.append(name)
                    
                    # Ensure user exists in database
                    user = session.query(User).filter_by(name=name).first()
                    if not user:
                        new_user = User(name=name)
                        session.add(new_user)
                        session.commit()
                        
        session.close()
        print(f"Loaded {len(self.known_face_names)} faces.")

    def reload_faces(self):
        self.load_known_faces()

    def mark_attendance(self, names):
        session = get_session()
        now = datetime.utcnow()
        
        for name in names:
            if name == "Unknown":
                continue
                
            user = session.query(User).filter_by(name=name).first()
            if not user:
                user = User(name=name)
                session.add(user)
                session.commit()
            
            # Check cooldown
            last_log = session.query(AttendanceLog).filter_by(user_id=user.id).order_by(AttendanceLog.timestamp.desc()).first()
            
            if last_log:
                time_diff = now - last_log.timestamp
                if time_diff < timedelta(minutes=self.cooldown_minutes):
                    continue 
                    
            new_log = AttendanceLog(user_id=user.id, timestamp=now)
            session.add(new_log)
            session.commit()
            print(f"Marked attendance for {name}")
            
        session.close()

    def process_frame(self, frame):
        h, w, _ = frame.shape
        self.detector.setInputSize((w, h))
        _, faces = self.detector.detect(frame)

        face_names = []
        if faces is not None:
            for face in faces:
                # Align and extract feature
                aligned_face = self.recognizer.alignCrop(frame, face)
                feature = self.recognizer.feature(aligned_face)
                
                name = "Unknown"
                max_score = -1
                best_match_idx = -1
                
                for i, known_feature in enumerate(self.known_face_encodings):
                    # SFace.match returns cosine similarity score (bigger is better)
                    score = self.recognizer.match(feature, known_feature, cv2.FaceRecognizerSF_FR_COSINE)
                    if score > max_score:
                        max_score = score
                        best_match_idx = i
                
                if max_score > self.cosine_threshold:
                    name = self.known_face_names[best_match_idx]
                
                face_names.append(name)
                
                # Debug logging
                if name != "Unknown":
                    print(f"[ENGINE] Detected {name} with score {max_score:.4f}")
                else:
                    if max_score > 0:
                        print(f"[ENGINE] Unknown face detected, best match: {max_score:.4f}")
                
                # Draw results
                coords = face[:4].astype(np.int32)
                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                cv2.rectangle(frame, (coords[0], coords[1]), (coords[0]+coords[2], coords[1]+coords[3]), color, 2)
                
                # Enhanced label with score
                label = f"{name} ({max_score:.2f})"
                cv2.rectangle(frame, (coords[0], coords[1] - 25), (coords[0] + coords[2], coords[1]), color, -1)
                cv2.putText(frame, label, (coords[0] + 5, coords[1] - 7), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        if face_names:
            self.mark_attendance(face_names)

        return frame
