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
│   │       │   ├── opportunities.py    # Listings, apply, applicants, shortlist/decline
│   │       │   ├── community.py        # Athlete posts/media, feeds, likes, comments, follows, activity
│   │       │   ├── studio.py           # Batting video analysis, MediaPipe pose, ML metrics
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
│   │   ├── opportunity.py              # Opportunity, Application
│   │   ├── post.py                     # Posts, likes, comments, follows, activity
│   │   └── analysis.py                 # VideoAnalysis records
│   ├── schemas/                        # Pydantic request/response schemas
│   │   ├── user.py, token.py, athlete.py, opportunity.py, post.py, analysis.py
│   ├── services/
│   │   ├── vision_pipeline.py          # OpenCV + MediaPipe pose landmark extraction
│   │   ├── ml_service.py               # Scikit-learn outlier detection & consistency scoring
│   │   └── cloudinary_service.py       # Cloudinary upload / deletion service
│   └── main.py                         # FastAPI app factory, CORS, lifespan seeder
├── alembic/
│   ├── env.py                          # Alembic migration environment
│   └── versions/
│       ├── 0001_initial_schema.py      # Initial schema migration
│       └── 0002_athlete_network.py     # Comments, follows, activity tables
├── tests/                              # Pytest test suite
│   ├── conftest.py                     # TestClient, SQLite memory DB fixtures
│   ├── test_auth.py                    # JWT authentication tests
│   ├── test_athletes.py                # Athlete listing, search, filtering tests
│   ├── test_opportunities.py           # Opportunities & applications tests
│   ├── test_community.py               # Feed, posts, comments, follows and activity tests
│   ├── test_studio_and_ai.py           # Computer vision & posture calculation tests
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
- `api` on `http://localhost:8000`
- `web` on `http://localhost:3000`
- `postgres` on `5432`

---

## 🧪 Running Pytest Tests

Execute the complete test suite:
```bash
pytest -v
```

All tests execute against an isolated in-memory SQLite database, requiring zero external service dependencies.

---

## 🧠 AI / Computer Vision & ML Pipeline

In `app/services/vision_pipeline.py` & `app/services/ml_service.py`:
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
