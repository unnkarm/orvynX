# ORVYN

### Talent. Evidence. Opportunity.

**ORVYN** is a cricket talent discovery and performance-evidence platform. It helps emerging cricketers build structured, evidence-backed profiles and helps scouts, coaches, and academies discover players beyond their existing networks.

ORVYN focuses on cricket: making talent easier to evaluate and harder to overlook.

---
## Deployed links

Frontend - https://orvyn-x.vercel.app     
Backend - https://orvynx-backend.onrender.com

---

## Overview

Athletes often lack a centralized platform to showcase their sporting journey, document achievements, demonstrate performance, and connect with relevant opportunities.

ORVYN addresses this gap through connected product workflows:

- **Athlete Identity:** Professional sporting profiles featuring personal information, career history, statistics, achievements, and media.
- **Athlete Network:** A community where athletes can share updates, connect, and showcase their progress.
- **Performance Intelligence:** AI-assisted video analysis and computer-vision-based performance insights.
- **Talent Discovery:** Search and discovery tools that help scouts, coaches, and organizations find athletes.
- **Opportunities:** A platform for discovering trials, recruitment, sponsorships, and other sporting opportunities.

## Core Features

| Module | Description |
|---|---|
| Authentication | Secure registration and login |
| Athlete Profiles | Cricket identity, career history, sourced statistics, achievements, and public evidence |
| Social Network | Athlete-owned match and training posts with photo/video media, all/following feeds, likes, comments, follows, and an activity timeline |
| Performance Studio | Private video analysis, annotated samples, and side-by-side comparisons of compatible reports |
| Activity & Season Recap | Private training log, consistency heatmap, recorded innings timeline, and recap from logged evidence |
| Athlete Discovery | Search, shortlist, and explore coarse state-level athlete distribution with explicit visibility filters |
| Shareable Dossier | Public athlete profile with copy-link and print-to-PDF support |
| Opportunities | Explore trials, sponsorships, and recruitment |

## Technology Stack

**Backend**
- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- JWT Authentication

**AI / Machine Learning**
- OpenCV
- MediaPipe
- NumPy
- Pandas
- Scikit-learn

**Media Storage**
- Cloudinary

**Testing**
- Pytest

## Backend Architecture

```text
backend/
├── app/
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   ├── auth/
│   ├── users/
│   ├── athletes/
│   ├── social/
│   ├── performance/
│   ├── discovery/
│   ├── opportunities/
│   ├── database.py
│   └── main.py
├── ml/
│   ├── pose_estimation.py
│   └── analysis.py
├── tests/
├── alembic/
├── requirements.txt
└── README.md
```

## AI & Performance Intelligence

ORVYN integrates computer vision and machine learning to explore meaningful performance insights from athlete videos.

The initial development direction includes:

1. Video preprocessing and frame extraction using OpenCV.
2. Human pose estimation using MediaPipe.
3. Body landmark and movement feature extraction.
4. Movement analysis and visualization.
5. Performance reports with interpretable indicators.

The goal is to develop evidence-based tools that complement coaching and athlete development, rather than replace expert evaluation.

## Getting Started

### Run the full application with Docker Compose (recommended)

Prerequisites: Docker Desktop with Docker Compose v2.24 or newer.

From the repository root, start the frontend, API, and PostgreSQL database:

```bash
docker compose up --build
```

Open the app at `http://localhost:3000`. The API documentation is at `http://localhost:8080/docs`. The API initializes its schema and local demo records on first startup. Press `Ctrl+C` to stop the services; the PostgreSQL data volume is preserved.

`backend/.env` is optional for local startup. To enable Cloudinary uploads, copy `backend/.env.example` to `backend/.env` and add your Cloudinary credentials. Do not use the development defaults for a public deployment.

### Run the backend manually

Prerequisites: Python 3.10+, PostgreSQL, and Git.

1. Clone the repository:

```bash
git clone https://github.com/unnkarm/orvynX.git
cd orvynX/backend
```

2. Create and activate a virtual environment:

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / macOS**
```bash
source venv/bin/activate
```

3. Install dependencies and configure the backend:

```bash
pip install -r requirements.txt
cp .env.example .env
```

Update `DATABASE_URL` and `SECRET_KEY` in `.env`, then start the backend:

```bash
uvicorn main:app --reload
```

In a second terminal, start the frontend:

```bash
cd web
npm ci
npm run dev
```

For this manual workflow, the frontend defaults to the API at `http://localhost:8000`. Set `NEXT_PUBLIC_API_URL` in `web/.env.local` to override it.

## Development Roadmap

- [x] User authentication and authorization (FastAPI + JWT + Bcrypt)
- [x] Athlete registration and profiles (SQLAlchemy ORM + PostgreSQL)
- [x] Cricket-specific athlete information (Roles, batting/bowling styles, stats)
- [x] Social feed and connections (Community posts, likes, updates)
- [x] Media and achievement uploads (Cloudinary integration + local fallback)
- [x] Athlete discovery and search (Filtering, full-text search, transparent sorting)
- [x] Opportunities module (Trials, academy admissions, sponsorships, applicant shortlisting)
- [x] Video processing pipeline (OpenCV video frame extraction)
- [x] Pose estimation and movement analysis (MediaPipe pose landmarks: stance, head, front-foot, torso lean)
- [x] Performance reports (Scikit-Learn outlier detection, clustering, consistency scoring)
- [ ] Football support

## Project Vision

ORVYN aims to build a connected sporting ecosystem where athletes can establish their identity, demonstrate their abilities, gain visibility, and access opportunities beyond their immediate sporting networks.

**Talent deserves more than visibility. It deserves a pathway.**

---

*ORVYN — Talent. Evidence. Opportunity.*
