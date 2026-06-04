# 🌱 IoT Sensor Monitoring Dashboard

A modern full-stack app that ingests readings from IoT sensors, stores their
history, streams them to a live dashboard in real time and raises alerts when a
value goes out of its safe range. It runs end-to-end on your machine — a built-in
device **simulator** stands in for real hardware, so there's nothing to wire up.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-5-646CFF?logo=vite&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

> Built while studying Internet of Things as part of my Computer Science degree
> at Deakin University, to bring together device data, a Python backend, a
> real-time API and a typed React front end in one project.

## ✨ Features

- ⚡ **Real-time dashboard** — new readings appear instantly over WebSocket.
- 📈 **Live history chart** of every sensor (Recharts).
- 🟢 **Per-sensor stat cards** (latest, min, max, average, alert count).
- 🚨 **Threshold alerts** — readings outside a sensor's safe range are flagged.
- 🗄️ **SQLite storage** so history survives restarts (no external DB).
- 🤖 **Device simulator** for temperature / humidity / soil-moisture data.
- ✅ **Tested** (pytest) and **CI** on every push (GitHub Actions).
- 🐳 **Dockerised** backend and frontend with `docker compose`.

## 🧱 Architecture

```
 device / simulator ──POST /api/readings──▶  FastAPI  ──▶  SQLite (history)
                                               │
                                               ├── GET /api/stats, /api/alerts
                                               └── WebSocket /ws ──▶  React dashboard
                                                                      (cards · chart · live feed)
```

| Layer    | Tech                                            |
| -------- | ----------------------------------------------- |
| Backend  | Python, FastAPI, WebSockets, SQLite, pytest     |
| Frontend | React, TypeScript, Vite, Recharts               |
| DevOps   | GitHub Actions CI, Docker, docker-compose       |

## 🚀 Quick start

### Option A — run locally (two terminals)

**Backend**
```bash
cd backend
python -m venv .venv && .venv\Scripts\activate   # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload                    # http://127.0.0.1:8000  (docs at /docs)
```

**Frontend**
```bash
cd frontend
npm install
npm run dev                                       # http://localhost:5173
```

Then start some traffic:
```bash
cd backend
python -m app.simulator --devices 3 --interval 2
```

Open <http://localhost:5173> and watch the cards, chart and feed update live.

### Option B — Docker
```bash
docker compose up --build
# backend: http://localhost:8000 · frontend: http://localhost:4173
```

## 🔌 API

| Method | Path            | Description                                       |
| ------ | --------------- | ------------------------------------------------- |
| GET    | `/health`       | Service status + total readings                   |
| POST   | `/api/readings` | Record a reading                                  |
| GET    | `/api/readings` | Recent readings (`?limit=`, `?sensor=`)           |
| GET    | `/api/alerts`   | Recent out-of-range readings                      |
| GET    | `/api/stats`    | Aggregated stats per sensor                       |
| WS     | `/ws`           | Live stream of new readings                       |

## ✅ Tests

```bash
cd backend
pytest
```

## 🗺️ Roadmap

- [ ] Per-device threshold configuration (currently global defaults)
- [ ] Persist alert acknowledgements
- [ ] MQTT ingestion so real ESP32 / Arduino devices can publish directly
- [ ] Deploy to a free cloud tier with the included Docker setup

## 📄 License

MIT — see [LICENSE](LICENSE).
