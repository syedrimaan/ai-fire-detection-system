<div align="center">

# 🔥 AI-Based Fire Detection & Emergency Alert System

**Real-time fire and smoke detection from CCTV / webcam video, with instant WhatsApp emergency alerts.**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![React](https://img.shields.io/badge/React-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)

🏆 **Research paper accepted at ICECONF 2026**

</div>

---

## 📌 Overview

This system detects **fire and smoke in real time** from CCTV or webcam video using image processing and machine learning, with a confidence check to reduce false alarms. When fire is detected, it sends **instant WhatsApp emergency alerts** (via Green API), logs the incident, and shows it on a monitoring dashboard.

## ✨ Features

- 🎥 Real-time fire detection from webcam / CCTV video using OpenCV (HSV colour thresholding, morphological filtering, contour bounding boxes)
- 🧠 Confidence-based verification to reduce false alarms
- 📱 Instant WhatsApp emergency alerts to multiple numbers via Green API, with alert cooldown to avoid spam
- 🖥️ Flask backend API for alert triggering and health checks
- 📊 React + Vite + Tailwind CSS monitoring dashboard with charts
- 🗂️ Incident logging for later review

## 🛠️ Tech Stack

| Layer | Technologies |
|---|---|
| **Detection** | Python, OpenCV, NumPy |
| **Backend** | Flask, Gunicorn, Requests |
| **Alerts** | Green API (WhatsApp) |
| **Frontend** | React, Vite, Tailwind CSS, Chart.js, Lucide Icons |

## 📁 Project Structure

```
ai-fire-detection-system/
├── opencv_fire_detector.py   # Real-time webcam fire detector (OpenCV)
├── green_api_notifier.py     # WhatsApp alert sender (Green API)
├── app.py                    # Flask API server
├── index.html                # Frontend entry
├── package.json              # Frontend dependencies
├── requirements.txt          # Python dependencies
└── vite.config.js            # Vite configuration
```

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/syedrimaan/ai-fire-detection-system.git
cd ai-fire-detection-system
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure WhatsApp alerts (optional)

Set your Green API credentials as environment variables — never commit real tokens to GitHub:

```bash
export GREEN_API_ID_INSTANCE="your_id_instance"
export GREEN_API_TOKEN_INSTANCE="your_api_token"
export GREEN_API_RECIPIENT_PHONES="+91XXXXXXXXXX"
```

See `.env.example` for the full list.

### 4. Run the fire detector

```bash
python opencv_fire_detector.py
```

Press `q` in the video window to exit.

### 5. Run the backend API

```bash
python app.py
```

### 6. Run the frontend dashboard

```bash
npm install
npm run dev
```

## 🔌 API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Server status and Green API configuration |
| `/health` | GET | Health check |
| `/api/send-whatsapp-alert` | POST | Trigger a WhatsApp fire alert |

## 👨‍💻 Author

**Syed Rimaan A** — B.E. Computer Science & Design Engineering, Rajalakshmi Engineering College (2027)

- GitHub: [@syedrimaan](https://github.com/syedrimaan)
- Portfolio: [syedrimaan.github.io](https://syedrimaan.github.io)
- Email: syedrimaan@gmail.com

---

<div align="center">

⭐ If you found this project useful, consider giving it a star!

</div>
