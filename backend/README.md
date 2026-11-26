# ORVYN — Backend API

Production-ready backend stack for **ORVYN** — the cricket intelligence network.

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.11+ & FastAPI |
| **Database** | PostgreSQL 16 (with SQLite automatic local fallback) |
| **ORM** | SQLAlchemy 2.0 |
| **Authentication** | JWT (`PyJWT` + `passlib[bcrypt]`) |
| **Migrations** | Alembic |
| **Computer Vision / AI** | OpenCV + MediaPipe Pose Estimation |
| **Machine Learning** | Scikit-learn (IsolationForest, KMeans, StandardScaler) |
| **Media Storage** | Cloudinary (with local storage fallback) |
| **Testing** | Pytest + HTTPX + pytest-asyncio |

---

## 📁 Project Structure

```
backend/
├── app/
│   ├── api/
│   │   ├── deps.py                     # Auth & DB dependencies
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── auth.py             # Register, login, JWT token, me
│   │       │   ├── athletes.py         # Discover, filter, search, profile, career, achievements
│   │       │   ├── athlete_logs.py     # Private training and match records, activity summary
│   │       │   ├── opportunities.py    # Listings, apply, applicants, shortlist/decline
│   │       │   ├── community.py        # Athlete posts/media, feeds, likes, comments, follows, activity
│   │       │   ├── studio.py           # Private batting video upload and analysis API
│   │       │   └── media.py            # Cloudinary media uploads
│   │       └── router.py               # Aggregated API router
│   ├── core/
│   │   ├── config.py                   # Pydantic BaseSettings (.env loading)
│   │   ├── database.py                 # SQLAlchemy engine & sessionmaker
│   │   └── security.py                 # Bcrypt hashing & JWT encode/decode
│   ├── db/
│   │   ├── base.py                     # Declarative base & model exports for Alembic
│   │   └── init_db.py                  # Initial seed data for athletes, opportunities, posts
│   ├── models/                         # SQLAlchemy ORM models
│   │   ├── user.py                     # User table
│   │   ├── athlete.py                  # AthleteProfile, CareerEntry, Achievement
│   │   ├── athlete_log.py              # TrainingSession and MatchRecord
│   │   ├── opportunity.py              # Opportunity, Application
│   │   ├── post.py                     # Posts, likes, comments, follows, activity
│   │   └── analysis.py                 # VideoAnalysis records
│   ├── schemas/                        # Pydantic request/response schemas
│   │   ├── user.py, token.py, athlete.py, athlete_log.py, opportunity.py, post.py, analysis.py
│   ├── services/
│   │   ├── performance_pipeline.py     # OpenCV + MediaPipe sampling, pose and movement metrics
│   │   ├── vision_pipeline.py          # Legacy cricket-analysis utilities
│   │   ├── ml_service.py               # Scikit-learn outlier detection & consistency scoring
│   │   └── cloudinary_service.py       # Cloudinary upload / deletion service
│   └── main.py                         # FastAPI app factory, CORS, lifespan seeder
├── alembic/
│   ├── env.py                          # Alembic migration environment
│   └── versions/
│       ├── 0001_initial_schema.py      # Initial schema migration
│       ├── 0002_athlete_network.py     # Comments, follows, activity tables
│       ├── 0003_performance_studio.py  # Private video analysis tables
│       ├── 0004_athlete_activity_and_matches.py
│       └── 0005_athlete_opportunity_preference.py
├── tests/                              # Pytest test suite
│   ├── conftest.py                     # TestClient, SQLite memory DB fixtures
│   ├── test_auth.py                    # JWT authentication tests
│   ├── test_athletes.py                # Athlete listing, search, filtering tests
│   ├── test_athlete_logs.py            # Private activity, match timeline, recap tests
│   ├── test_opportunities.py           # Opportunities & applications tests
│   ├── test_community.py               # Feed, posts, comments, follows and activity tests
│   ├── test_studio_and_ai.py           # Video processing and posture calculation tests
│   ├── test_ml.py                      # Scikit-learn outlier & clustering tests
│   └── test_media.py                   # Cloudinary & fallback storage tests
├── Dockerfile
├── requirements.txt
├── alembic.ini
├── .env.example
├── .env
└── main.py
```

---

### Athlete Network API

The community API is under `/api/v1/community`. Athletes can create posts and upload match photos or training clips after signing in. The feed supports a public `GET /posts` timeline and an authenticated `GET /feed` timeline containing the current athlete's posts and followed athletes' posts. Authenticated endpoints support likes, comments, follow/unfollow, followed-athlete lists, and activity history. Media uploads accept JPG, JPEG, PNG, WebP, MP4, and MOV up to 25 MB.

### Athlete activity and discovery

Athlete-only endpoints under `/api/v1/athlete-logs` record private training sessions, over-by-over innings, and activity summaries. The summary and season recap use these entered records and completed video analyses; they do not fill gaps from career aggregates. An athlete can separately opt in to sharing a match date with evaluator accounts. Opportunity-seeking status is off by default and must be enabled by the athlete.

The athlete directory excludes private profiles. Public profiles and profiles marked `scouts_only` are available according to account role. Regional discovery uses state-level centers derived from profile location text; it does not collect or display precise coordinates.

### Performance Studio

Authenticated athlete accounts can upload private batting footage to `/api/v1/studio/videos`, request analysis, view saved reports and annotated sample frames, compare completed reports with the same camera angle, and delete their uploads. Videos are streamed to private local storage (never the public `/media` mount), validated and sampled with OpenCV, then analyzed with MediaPipe Pose Landmarker. The model is downloaded from Google's MediaPipe model storage on first analysis and verified against a pinned SHA-256 digest; the backend needs outbound network access then, or the model can be pre-installed at `PERFORMANCE_MODEL_PATH`. The detector checks for up to two people and rejects sampled footage containing more than one athlete. Reports include actual detected landmarks and 2D movement measurements; missing or low-confidence landmarks are marked unavailable rather than replaced with estimates.

Set `PERFORMANCE_VIDEO_DIR`, `PERFORMANCE_MAX_VIDEO_BYTES`, `PERFORMANCE_MAX_VIDEO_SECONDS`, `PERFORMANCE_SAMPLE_INTERVAL_SECONDS`, `PERFORMANCE_MAX_SAMPLED_FRAMES`, and `PERFORMANCE_MIN_LANDMARK_VISIBILITY` in the backend environment as needed. In Docker Compose, private videos persist in `backend/private_videos`. Run `alembic upgrade head` from `backend/` to create the Performance Studio and athlete activity tables.

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10+ installed
- PostgreSQL (or run via Docker Compose)

### 2. Environment Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

pip install -r requirements.txt
```

Copy the environment variables:
```bash
cp .env.example .env
```

### 3. Database Migrations

Run database migrations via Alembic:
```bash
alembic upgrade head
```

*(Note: On first startup, the app automatically initializes and seeds the database with full mock data for athletes, listings, and posts matching the Next.js frontend!)*

### 4. Running the Development Server

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The interactive API documentation is accessible at:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

---

## 🐳 Running with Docker Compose

From the root directory:
```bash
docker compose up --build
```
This launches:
- `api` on `http://localhost:8080` (container port 8000)
- `web` on `http://localhost:3000`
- `postgres` on `localhost:5433` (container port 5432)

Docker Compose v2.24 or newer is required. `backend/.env` is optional for local startup; copy `backend/.env.example` to that path to configure Cloudinary or override backend defaults. The Compose database URL is set to the Postgres service automatically.

---

## 🧪 Running Pytest Tests

Execute the complete test suite:
```bash
pytest -v
```

All tests execute against an isolated in-memory SQLite database, requiring zero external service dependencies.

---

## 🧠 AI / Computer Vision & ML Pipeline

Performance Studio is implemented in `app/services/performance_pipeline.py`:
1. OpenCV reads video metadata and samples frames at a configurable interval.
2. MediaPipe Pose detects body landmarks and records confidence, selected annotated frames, and movement metrics in the database.
3. Reports disclose image-plane measurement limitations and mark metrics unavailable when required landmarks are missing or low confidence.

Legacy cricket-analysis utilities in `app/services/vision_pipeline.py` and `app/services/ml_service.py`:
1. **Pose Landmark Extraction**:
   - MediaPipe Pose extracts 33 body landmarks per video frame.
   - Calculates **Knee Angle** at stance via 3-point vector dot product (`hip-knee-ankle`).
   - Calculates **Torso Lean** from vertical at front-foot landing.
   - Calculates **Head Stability** (% displacement relative to player height).
   - Calculates **Front-Foot Travel** distance.
2. **Scikit-learn Outlier Detection**:
   - Fits `IsolationForest` across multi-delivery feature vectors `[head, front_foot, knee_angle, torso_lean]`.
   - Combines with Orvyn protocol `> 1.5 SD` outlier boundary.
   - Computes delivery clusters using `KMeans` and derives an aggregate **Technique Consistency Score** (0-100).
