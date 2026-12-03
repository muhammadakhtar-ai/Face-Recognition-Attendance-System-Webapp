# Visora — AI Face Attendance Platform

![Visora Banner](banner.png)

**Visora** is an AI-powered attendance platform that marks attendance by recognising faces — no cards, no registers, no manual entry. Students register once with a short photo set, the system trains a face model, and daily attendance is then captured live from a webcam in seconds.

> **Live Demo**
> - Frontend: https://face-recognition-attendance-system-ten-mocha.vercel.app
> - Backend API: https://attendx-backend-bj81.onrender.com/health

![Python](https://img.shields.io/badge/Python-3.10-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![Next.js](https://img.shields.io/badge/Next.js-14-black)
![MongoDB](https://img.shields.io/badge/Database-MongoDB-brightgreen)
![Docker](https://img.shields.io/badge/Deploy-Docker-blue)

## Features

- **Student Registration** — enrol students with roll numbers and a 10-photo face dataset captured from the webcam
- **Face Model Training** — one-click training builds a recognition model from the registered datasets
- **Live Recognition** — real-time webcam attendance with duplicate protection (one mark per student per day)
- **Attendance Records** — daily reports, full history, and per-student views
- **Exports** — Excel and PDF reports, including a monthly register
- **Analytics** — attendance insights and trends dashboard
- **System Logs** — every key action is logged for audit
- **Responsive UI** — works on desktop and mobile, with a drawer navigation on small screens

## Tech Stack

| Layer | Technology |
| --- | --- |
| Frontend | Next.js 14 (App Router), React 18, Tailwind CSS |
| Backend | FastAPI, PyMongo, face_recognition (dlib), OpenCV |
| Database | MongoDB (local MongoDB or MongoDB Atlas) |
| Deployment | Docker on Render (backend), Vercel (frontend) |

## Architecture

```
Browser (HTTPS, webcam)
   → Vercel — Next.js frontend
      → /api/proxy (adds the secret API key server-side)
         → Render — FastAPI backend (Docker)
            → MongoDB Atlas (students, attendance, model versions, logs)
            → Face datasets + trained model on disk storage
```

## Getting Started (Local)

**Backend**
```bash
cd backend
pip install -r requirements.txt
# create .env from .env.example (local MongoDB works with the defaults)
uvicorn main:app --reload --port 8000
```

**Frontend**
```bash
cd frontend
npm install
npm run dev
# open http://localhost:3000
```

## Deployment

Production deployment (MongoDB Atlas + Render + Vercel) is documented step by step in [DEPLOYMENT.md](DEPLOYMENT.md).

## About This Build

Visora is a personal build maintained by **Muhammad Akhtar** for learning, demonstration and portfolio purposes. The system was originally developed during my internship at **Adeeb Technology Lab**, and this repository is my independently rebranded edition of that work.

## License

See [LICENSE](LICENSE).
