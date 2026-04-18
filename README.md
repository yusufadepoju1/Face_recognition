# Face Attendance System 🚀

A modern, real-time Face Recognition Attendance System built with **Python**, **Flask**, and **OpenCV**. This system uses state-of-the-art face detection and recognition models (YuNet and SFace) to provide a seamless and professional attendance tracking experience.

![Project Preview](https://img.shields.io/badge/Maintained%3F-yes-green.svg)
![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.3-lightgrey.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.9.0-orange.svg)

## ✨ Features

- 🖼️ **Real-time Recognition**: High-performance face detection using YuNet and recognition with SFace.
- 🏢 **Glassmorphism UI**: A premium, modern web dashboard for monitoring and management.
- 📝 **Automated Logging**: Automatic attendance recording into a SQLite database with a smart 5-minute cooldown period.
- 👤 **Easy Registration**: Register new personnel by simply uploading their photo.
- 📸 **Batch Processing**: Upload group photos to mark attendance for multiple people at once.
- 📦 **Zero-Config Models**: Detection and recognition models are automatically downloaded from OpenCV Zoo on the first run.

## 🛠️ Technology Stack

- **Backend**: Python, Flask
- **Computer Vision**: OpenCV (YuNet + SFace)
- **Database**: SQLAlchemy (SQLite)
- **Frontend**: HTML5, Vanilla CSS (Glassmorphism), JavaScript (Fetch API)

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- A webcam (for real-time tracking)

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd "Face Attendance System"
   ```

2. **Create a virtual environment** (Recommended):
   ```bash
   python -m venv venv
   # Windows:
   .\venv\Scripts\activate
   # Linux/macOS:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

1. **Start the Flask server**:
   ```bash
   python app.py
   ```
2. **Open your browser** and navigate to:
   ```
   http://127.0.0.1:5000
   ```

## 📖 How to Use

1. **Register Users**: Go to the "Register" section, enter a name, and upload a clear portrait photo. The system will extract face features and store them in the `dataset/` directory.
2. **Monitor Attendance**: The main dashboard shows the live camera feed. When a registered face is detected, it will be highlighted with a green box and their name.
3. **View Logs**: Check the "Recent Activity" table at the bottom of the dashboard to see real-time attendance timestamps.
4. **Batch Attendance**: Use the "Register" (or separate Batch/Upload) feature to upload a file with multiple faces to process them instantly.

## 📁 Project Structure

```text
Face Attendance System/
├── app.py              # Main Flask application & routes
├── database.py         # SQLAlchemy models and DB initialization
├── face_engine.py      # Core Face Recognition logic (YuNet/SFace)
├── requirements.txt    # Project dependencies
├── attendance.db       # SQLite database (auto-generated)
├── dataset/            # Registered face images
├── models/             # Pre-trained ONNX models (auto-downloaded)
├── templates/          # HTML templates
└── static/             # CSS, JS, and Images
```

## 🧠 Technical Details

- **Face Detection**: Uses [YuNet](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet), a fast and accurate CNN-based face detector.
- **Face Recognition**: Uses [SFace](https://github.com/opencv/opencv_zoo/tree/main/models/face_recognition_sface), a high-performance face recognition model.
- **Matching Algorithm**: Uses **Cosine Similarity** to compare face embeddings. A threshold of `0.363` is used for matching.
- **Cooldown Logic**: Prevents duplicate logs by ensuring at least 5 minutes pass between two attendance records for the same person.

---
*Created with ❤️ by Antigravity AI*
