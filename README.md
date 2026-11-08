# ORVYN

### Talent. Evidence. Opportunity.

**ORVYN** is an AI-powered athlete intelligence and networking platform designed to connect sporting identity, performance insights, talent discovery, and career opportunities.

Starting with cricket, ORVYN aims to give emerging athletes a professional digital presence, help scouts discover talent, and make performance evidence more accessible. The platform is designed to expand into other sports, including football.

---

## Overview

Athletes often lack a centralized platform to showcase their sporting journey, document achievements, demonstrate performance, and connect with relevant opportunities.

ORVYN addresses this gap through four interconnected pillars:

- **Athlete Identity:** Professional sporting profiles featuring personal information, career history, statistics, achievements, and media.
- **Athlete Network:** A community where athletes can share updates, connect, and showcase their progress.
- **Performance Intelligence:** AI-assisted video analysis and computer-vision-based performance insights.
- **Talent Discovery:** Search and discovery tools that help scouts, coaches, and organizations find athletes.
- **Opportunities:** A platform for discovering trials, recruitment, sponsorships, and other sporting opportunities.

## Core Features

| Module | Description |
|---|---|
| Authentication | Secure registration and login |
| Athlete Profiles | Sport-specific profiles and achievements |
| Social Network | Athlete-owned match and training posts with photo/video media, all/following feeds, likes, comments, follows, and an activity timeline |
| Performance Studio | Video-based performance analysis |
| Athlete Discovery | Search and filter athletes |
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

### Prerequisites

- Python 3.10+
- PostgreSQL
- Git

### 1. Clone the repository

```bash
git clone [<repository-url>](https://github.com/unnkarm/orvynX.git)
cd ORVYN/backend
```

### 2. Create a virtual environment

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

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the backend directory.

```env
DATABASE_URL=postgresql://username:password@localhost:5432/orvyn
SECRET_KEY=your_secret_key
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
```

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

Access the API documentation at:

```text
http://127.0.0.1:8000/docs
```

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
