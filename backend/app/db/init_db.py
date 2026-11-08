import logging
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session
from app.core.database import Base, engine
from app.core.security import get_password_hash
from app.models.athlete import Achievement, AthleteMedia, AthleteProfile, CareerEntry
from app.models.opportunity import Application, Opportunity
from app.models.post import Post
from app.models.scout import ContactRequest, ScoutProfile, ScoutShortlist
from app.models.organization import OrganizationMember, OrganizationProfile
from app.models.user import User

logger = logging.getLogger(__name__)


def _upgrade_schema(db: Session) -> None:
    """Safely apply schema additions to existing SQLite / Postgres tables using the current session."""
    try:
        bind_engine = db.get_bind() or engine
        inspector = inspect(bind_engine)
        tables = inspector.get_table_names()

        if "athletes" in tables:
            existing_cols = {col["name"] for col in inspector.get_columns("athletes")}
            new_cols = [
                ("gender", "VARCHAR(50)"),
                ("date_of_birth", "VARCHAR(50)"),
                ("primary_sport", "VARCHAR(50) DEFAULT 'Cricket'"),
                ("current_team", "VARCHAR(255)"),
                ("visibility", "VARCHAR(50) DEFAULT 'public'"),
                ("show_age", "BOOLEAN DEFAULT 1"),
                ("show_dob", "BOOLEAN DEFAULT 0"),
                ("primary_format", "VARCHAR(50) DEFAULT 'T20'"),
                ("years_of_experience", "INTEGER DEFAULT 0"),
                ("preferred_position", "VARCHAR(100)"),
                ("highest_score", "VARCHAR(50)"),
                ("bowling_avg", "FLOAT DEFAULT 0.0"),
                ("best_bowling", "VARCHAR(50)"),
                ("catches", "INTEGER DEFAULT 0"),
                ("stumpings", "INTEGER DEFAULT 0"),
                ("stats_source", "VARCHAR(255) DEFAULT 'Self-reported'"),
                ("stats_verified", "BOOLEAN DEFAULT 0"),
                ("updated_at", "DATETIME"),
            ]
            for col_name, col_type in new_cols:
                if col_name not in existing_cols:
                    try:
                        db.execute(text(f"ALTER TABLE athletes ADD COLUMN {col_name} {col_type}"))
                        db.commit()
                    except Exception as e:
                        db.rollback()
                        logger.debug(f"Column {col_name} addition skipped: {e}")

        if "achievements" in tables:
            existing_cols = {col["name"] for col in inspector.get_columns("achievements")}
            new_cols = [
                ("description", "TEXT"),
                ("category", "VARCHAR(50) DEFAULT 'Tournament participation'"),
                ("created_at", "DATETIME"),
            ]
            for col_name, col_type in new_cols:
                if col_name not in existing_cols:
                    try:
                        db.execute(text(f"ALTER TABLE achievements ADD COLUMN {col_name} {col_type}"))
                        db.commit()
                    except Exception as e:
                        db.rollback()
                        logger.debug(f"Column {col_name} addition skipped: {e}")

        if "career_entries" in tables:
            existing_cols = {col["name"] for col in inspector.get_columns("career_entries")}
            new_cols = [
                ("role_in_team", "VARCHAR(100)"),
                ("created_at", "DATETIME"),
            ]
            for col_name, col_type in new_cols:
                if col_name not in existing_cols:
                    try:
                        db.execute(text(f"ALTER TABLE career_entries ADD COLUMN {col_name} {col_type}"))
                        db.commit()
                    except Exception as e:
                        db.rollback()
                        logger.debug(f"Column {col_name} addition skipped: {e}")
        if "opportunities" in tables:
            existing_cols = {col["name"] for col in inspector.get_columns("opportunities")}
            new_cols = [
                ("organization_id", "INTEGER"),
                ("created_by_user_id", "INTEGER"),
            ]
            for col_name, col_type in new_cols:
                if col_name not in existing_cols:
                    try:
                        db.execute(text(f"ALTER TABLE opportunities ADD COLUMN {col_name} {col_type}"))
                        db.commit()
                    except Exception as e:
                        db.rollback()
                        logger.debug(f"Column {col_name} addition skipped: {e}")

        if "applications" in tables:
            existing_cols = {col["name"] for col in inspector.get_columns("applications")}
            new_cols = [
                ("athlete_user_id", "INTEGER"),
            ]
            for col_name, col_type in new_cols:
                if col_name not in existing_cols:
                    try:
                        db.execute(text(f"ALTER TABLE applications ADD COLUMN {col_name} {col_type}"))
                        db.commit()
                    except Exception as e:
                        db.rollback()
                        logger.debug(f"Column {col_name} addition skipped: {e}")

        if "movement_metrics" in tables:
            existing_cols = {col["name"] for col in inspector.get_columns("movement_metrics")}
            if "details" not in existing_cols:
                try:
                    db.execute(text("ALTER TABLE movement_metrics ADD COLUMN details JSON DEFAULT '{}'"))
                    db.commit()
                except Exception as e:
                    db.rollback()
                    logger.debug(f"Column details addition skipped: {e}")
    except Exception as err:
        logger.warning(f"Schema upgrade inspection encountered error: {err}")


def init_db(db: Session) -> None:
    """Create tables and seed initial database state if empty."""
    target_engine = db.get_bind() or engine
    Base.metadata.create_all(bind=target_engine)
    _upgrade_schema(db)

    # 1. Seed Demo Users if not present
    if not db.query(User).filter(User.email == "aarav@orvyn.com").first():
        demo_users = [
            User(
                email="aarav@orvyn.com",
                name="Aarav Sen",
                role="athlete",
                hashed_password=get_password_hash("password123"),
                is_active=True,
            ),
            User(
                email="scout@orvyn.com",
                name="Vikram Rathore",
                role="scout",
                hashed_password=get_password_hash("password123"),
                is_active=True,
            ),
            User(
                email="org@bengalcricket.org",
                name="Bengal Cricket Association",
                role="organization",
                hashed_password=get_password_hash("password123"),
                is_active=True,
            ),
        ]
        for u in demo_users:
            db.add(u)
        db.commit()

    # 2. Seed Athletes
    if db.query(AthleteProfile).count() == 0:
        athletes_data = [
            {
                "slug": "aarav-sen",
                "name": "Aarav Sen",
                "age": 17,
                "age_category": "Under 19",
                "location": "Kolkata, West Bengal",
                "role": "Batter",
                "batting_style": "Left-hand bat",
                "bowling_style": "Does not bowl",
                "level": "State",
                "teams": ["Maidan Strikers CC", "Eden Valley Academy"],
                "tournaments": ["Bengal U19 Cup", "Kolkata Super Division Trophy"],
                "matches": 41, "runs": 1688, "batting_avg": 46.9, "strike_rate": 84.2, "wickets": 0, "economy": 0.0,
                "bio": "Top-order left-hander who builds an innings around the first fifteen overs. Working on playing spin off the back foot.",
                "followers": 312,
                "career": [
                    {"team": "Maidan Strikers CC", "kind": "Club", "from": 2023, "to": "Present", "note": "Opens the batting in two-day matches."},
                    {"team": "Eden Valley Academy", "kind": "Academy", "from": 2022, "to": "Present"},
                    {"team": "St. Aldric's School", "kind": "School", "from": 2019, "to": "2023"},
                ],
                "achievements": [
                    {"title": "Player of the tournament, Bengal U19 Cup", "year": 2026, "issuer": "Bengal Cricket Association", "verified": True},
                    {"title": "Level 1 fitness assessment", "year": 2025, "issuer": "Eden Valley Academy", "verified": True},
                    {"title": "Century v Howrah Colts", "year": 2026, "issuer": "Self-reported", "verified": False},
                ],
            },
            {
                "slug": "meera-iyer",
                "name": "Meera Iyer",
                "age": 16,
                "age_category": "Under 16",
                "location": "Chennai, Tamil Nadu",
                "role": "Bowler",
                "batting_style": "Right-hand bat",
                "bowling_style": "Right-arm leg-spin",
                "level": "District",
                "teams": ["Marina Cricket Club"],
                "tournaments": ["Tamil Nadu U16 Girls League"],
                "matches": 28, "runs": 214, "batting_avg": 14.3, "strike_rate": 71.0, "wickets": 54, "economy": 4.1,
                "bio": "Leg-spinner who bowls at a steady pace through the middle overs. Strong control of length on slow pitches.",
                "followers": 188,
                "career": [
                    {"team": "Marina Cricket Club", "kind": "Club", "from": 2022, "to": "Present"},
                    {"team": "Chennai District U16", "kind": "District", "from": 2025, "to": "Present"},
                ],
                "achievements": [
                    {"title": "Best bowling figures, TN U16 Girls League (6 for 18)", "year": 2026, "issuer": "TNCA", "verified": True},
                ],
            },
            {
                "slug": "rohan-gill",
                "name": "Rohan Gill",
                "age": 19,
                "age_category": "Under 23",
                "location": "Ludhiana, Punjab",
                "role": "All-rounder",
                "batting_style": "Right-hand bat",
                "bowling_style": "Right-arm fast",
                "level": "State",
                "teams": ["Sutlej Royals", "Punjab Under-23"],
                "tournaments": ["Punjab U23 One-Day Trophy", "Ludhiana Premier League"],
                "matches": 56, "runs": 1204, "batting_avg": 31.7, "strike_rate": 118.5, "wickets": 71, "economy": 5.2,
                "bio": "Seam-bowling all-rounder who hits the ball hard from number six. Bowls the death overs for his club.",
                "followers": 421,
                "career": [
                    {"team": "Punjab Under-23", "kind": "State", "from": 2025, "to": "Present"},
                    {"team": "Sutlej Royals", "kind": "Club", "from": 2021, "to": "Present"},
                ],
                "achievements": [
                    {"title": "Fastest fifty, Punjab U23 One-Day Trophy (21 balls)", "year": 2026, "issuer": "Punjab Cricket Association", "verified": True},
                    {"title": "BCCI Level 1 umpiring course", "year": 2025, "issuer": "Self-reported", "verified": False},
                ],
            },
            {
                "slug": "isha-patil",
                "name": "Isha Patil",
                "age": 18,
                "age_category": "Under 19",
                "location": "Pune, Maharashtra",
                "role": "Wicketkeeper",
                "batting_style": "Right-hand bat",
                "bowling_style": "Does not bowl",
                "level": "Academy",
                "teams": ["Deccan Gymkhana Academy"],
                "tournaments": ["Maharashtra U19 Women's Cup"],
                "matches": 34, "runs": 902, "batting_avg": 33.4, "strike_rate": 92.0, "wickets": 0, "economy": 0.0,
                "bio": "Wicketkeeper-batter with quick hands standing up to the stumps. Bats at four or five.",
                "followers": 259,
                "career": [
                    {"team": "Deccan Gymkhana Academy", "kind": "Academy", "from": 2021, "to": "Present"},
                ],
                "achievements": [
                    {"title": "Most dismissals, Maharashtra U19 Women's Cup (14)", "year": 2026, "issuer": "Maharashtra Cricket Association", "verified": True},
                ],
            },
            {
                "slug": "kabir-nair",
                "name": "Kabir Nair",
                "age": 14,
                "age_category": "Under 14",
                "location": "Kochi, Kerala",
                "role": "All-rounder",
                "batting_style": "Right-hand bat",
                "bowling_style": "Right-arm off-spin",
                "level": "School",
                "teams": ["Fort Kochi Juniors"],
                "tournaments": ["Kerala Schools Championship"],
                "matches": 19, "runs": 388, "batting_avg": 27.7, "strike_rate": 79.3, "wickets": 26, "economy": 4.6,
                "bio": "Off-spinner who bats in the middle order. Keen to play more matches on turf.",
                "followers": 74,
                "career": [{"team": "Fort Kochi Juniors", "kind": "School", "from": 2024, "to": "Present"}],
                "achievements": [
                    {"title": "Kerala Schools Championship finalist", "year": 2026, "issuer": "Kerala Schools Sports Council", "verified": True},
                ],
            },
            {
                "slug": "tanvi-rao",
                "name": "Tanvi Rao",
                "age": 21,
                "age_category": "Under 23",
                "location": "Bengaluru, Karnataka",
                "role": "Batter",
                "batting_style": "Right-hand bat",
                "bowling_style": "Right-arm medium",
                "level": "Professional",
                "teams": ["Karnataka Women", "Garden City CC"],
                "tournaments": ["Senior Women's One Day Trophy", "Karnataka State League"],
                "matches": 63, "runs": 2310, "batting_avg": 42.8, "strike_rate": 88.6, "wickets": 9, "economy": 5.9,
                "bio": "Middle-order batter who rotates the strike well and finishes chases. Part-time medium pace.",
                "followers": 603,
                "career": [
                    {"team": "Karnataka Women", "kind": "State", "from": 2024, "to": "Present"},
                    {"team": "Garden City CC", "kind": "Club", "from": 2020, "to": "Present"},
                ],
                "achievements": [
                    {"title": "Highest run-scorer, Karnataka State League", "year": 2025, "issuer": "KSCA", "verified": True},
                    {"title": "Sports science screening", "year": 2026, "issuer": "Garden City CC", "verified": True},
                ],
            },
            {
                "slug": "diya-bose",
                "name": "Diya Bose",
                "age": 15,
                "age_category": "Under 16",
                "location": "Kolkata, West Bengal",
                "role": "Batter",
                "batting_style": "Right-hand bat",
                "bowling_style": "Right-arm off-spin",
                "level": "Club",
                "teams": ["Salt Lake Cricket Club"],
                "tournaments": ["Bengal U16 Girls Trophy"],
                "matches": 17, "runs": 441, "batting_avg": 36.8, "strike_rate": 76.5, "wickets": 8, "economy": 4.9,
                "bio": "Opening batter with a compact stance. Tracking her head position through video review with her coach.",
                "followers": 96,
                "career": [{"team": "Salt Lake Cricket Club", "kind": "Club", "from": 2024, "to": "Present"}],
                "achievements": [
                    {"title": "Half-centuries in three consecutive matches", "year": 2026, "issuer": "Self-reported", "verified": False},
                ],
            },
        ]

        for item in athletes_data:
            career_items = item.pop("career", [])
            achievements_items = item.pop("achievements", [])
            profile = AthleteProfile(**item)
            db.add(profile)
            db.commit()
            db.refresh(profile)

            for c in career_items:
                c_entry = CareerEntry(
                    athlete_id=profile.id,
                    team=c["team"],
                    kind=c["kind"],
                    from_year=c["from"],
                    to_year=str(c["to"]),
                    note=c.get("note"),
                )
                db.add(c_entry)

            for ach in achievements_items:
                ach_entry = Achievement(
                    athlete_id=profile.id,
                    title=ach["title"],
                    year=ach["year"],
                    issuer=ach["issuer"],
                    verified=ach.get("verified", False),
                )
                db.add(ach_entry)
            db.commit()

    # 3. Seed Opportunities
    if db.query(Opportunity).count() == 0:
        opps_data = [
            {
                "id": "op-1",
                "type": "Trial",
                "title": "Under-19 state squad open trials",
                "organization": "Bengal Cricket Association",
                "location": "Kolkata, West Bengal",
                "deadline": "2026-11-20",
                "age_categories": ["Under 19"],
                "summary": "Two-day open trials for batters, bowlers and wicketkeepers. Bring your own kit and a recent medical certificate.",
                "reviewed": True,
            },
            {
                "id": "op-2",
                "type": "Academy admission",
                "title": "Residential academy intake, 2027 session",
                "organization": "Deccan Gymkhana Academy",
                "location": "Pune, Maharashtra",
                "deadline": "2026-12-05",
                "age_categories": ["Under 16", "Under 19"],
                "summary": "Forty places across boys' and girls' squads, with coaching, schooling support and fitness testing.",
                "reviewed": True,
            },
            {
                "id": "op-3",
                "type": "Club recruitment",
                "title": "Recruiting two spinners for the Super Division",
                "organization": "Maidan Strikers CC",
                "location": "Kolkata, West Bengal",
                "deadline": "2026-11-15",
                "age_categories": ["Under 23", "Senior"],
                "summary": "Looking for an off-spinner and a leg-spinner for the 2027 league season. Match-day fee and kit provided.",
                "reviewed": True,
            },
            {
                "id": "op-4",
                "type": "Tournament",
                "title": "East Zone Under-16 Invitational",
                "organization": "Eastern Cricket Forum",
                "location": "Guwahati, Assam",
                "deadline": "2026-12-12",
                "age_categories": ["Under 16"],
                "summary": "Eight-team 40-over tournament. Entry is by team; individual players can register to join a composite side.",
                "reviewed": True,
            },
            {
                "id": "op-5",
                "type": "Scholarship",
                "title": "Young cricketer scholarship",
                "organization": "Ganga Sports Foundation",
                "location": "Pan-India",
                "deadline": "2027-01-10",
                "age_categories": ["Under 16", "Under 19"],
                "summary": "Covers coaching fees and equipment for one year. Open to players with a district or state record.",
                "reviewed": True,
            },
            {
                "id": "op-6",
                "type": "Sponsorship",
                "title": "Equipment sponsorship for emerging batters",
                "organization": "Willowline Sports",
                "location": "Pan-India",
                "deadline": "2027-01-31",
                "age_categories": ["Under 19", "Under 23"],
                "summary": "Bat and protective gear package for up to ten players. Listed and reviewed by the Orvyn team.",
                "reviewed": True,
            },
            {
                "id": "op-7",
                "type": "Trial",
                "title": "Women's pace bowling camp",
                "organization": "Karnataka State Cricket Association",
                "location": "Bengaluru, Karnataka",
                "deadline": "2026-11-28",
                "age_categories": ["Under 19", "Under 23"],
                "summary": "Three-day camp with biomechanics screening. Selected players are invited to winter nets.",
                "reviewed": True,
            },
        ]
        for opp in opps_data:
            db.add(Opportunity(**opp))
        db.commit()

    # 4. Seed Applications
    if db.query(Application).count() == 0:
        apps_data = [
            {"athlete_slug": "aarav-sen", "opportunity_id": "op-1", "status": "New"},
            {"athlete_slug": "diya-bose", "opportunity_id": "op-1", "status": "New"},
            {"athlete_slug": "tanvi-rao", "opportunity_id": "op-7", "status": "Shortlisted"},
            {"athlete_slug": "rohan-gill", "opportunity_id": "op-3", "status": "New"},
        ]
        for ap in apps_data:
            db.add(Application(**ap))
        db.commit()

    # 5. Seed Posts
    if db.query(Post).count() == 0:
        posts_data = [
            {
                "id": "p-1",
                "author_slug": "rohan-gill",
                "kind": "Match highlight",
                "body": "21-ball fifty against Patiala Colts. Started the over with a dot, then kept the bat straight. Clip is on my profile.",
                "likes_count": 64,
                "comments_count": 9,
                "shares_count": 5,
            },
            {
                "id": "p-2",
                "author_slug": "meera-iyer",
                "kind": "Training update",
                "body": "Two hours on landing the leg-break on a good length. Coach asked me to hold the seam a touch more upright. Will film it next week.",
                "likes_count": 38,
                "comments_count": 4,
                "shares_count": 1,
            },
            {
                "id": "p-3",
                "author_slug": "isha-patil",
                "kind": "Milestone",
                "body": "Finished the Maharashtra U19 Women's Cup with 14 dismissals. Thank you to my coaches and the keeping group at Deccan Gymkhana.",
                "likes_count": 112,
                "comments_count": 21,
                "shares_count": 12,
            },
            {
                "id": "p-4",
                "author_slug": "kabir-nair",
                "kind": "Update",
                "body": "Looking for a coach in Kochi who works with young off-spinners. Open to a trial session this month.",
                "likes_count": 17,
                "comments_count": 6,
                "shares_count": 2,
            },
        ]
        for p in posts_data:
            db.add(Post(**p))
        db.commit()

    # 6. Ensure Demo Users are linked to their respective profiles and roles
    aarav_user = db.query(User).filter(User.email == "aarav@orvyn.com").first()
    if aarav_user:
        aarav_profile = db.query(AthleteProfile).filter(AthleteProfile.slug == "aarav-sen").first()
        if aarav_profile and aarav_profile.user_id != aarav_user.id:
            aarav_profile.user_id = aarav_user.id
            db.commit()

    scout_user = db.query(User).filter(User.email == "scout@orvyn.com").first()
    if scout_user and not db.query(ScoutProfile).filter(ScoutProfile.user_id == scout_user.id).first():
        scout_profile = ScoutProfile(
            user_id=scout_user.id,
            designation="Lead Talent Scout",
            organization="Eden Valley Academy & Talent Radar",
            sports_covered=["Cricket"],
            location="Kolkata, West Bengal",
            experience_years=8,
            accreditations="BCCI Level 2 Certified Scout",
            bio="Specializing in emerging age-group cricket talent across Eastern and Northern India.",
        )
        db.add(scout_profile)
        db.commit()

    org_user = db.query(User).filter(User.email == "org@bengalcricket.org").first()
    if org_user:
        org_profile = db.query(OrganizationProfile).filter(OrganizationProfile.user_id == org_user.id).first()
        if not org_profile:
            org_profile = OrganizationProfile(
                user_id=org_user.id,
                name="Bengal Cricket Association",
                org_type="State Association",
                sports_supported=["Cricket"],
                location="Kolkata, West Bengal",
                contact_person="R. Mukherjee",
                contact_email="contact@bengalcricket.org",
                contact_phone="+91 33 2248 0411",
                website="https://bengalcricket.org",
                verification_status="Verified",
                about="Governing body for cricket in West Bengal, organizing state tournaments and player pathways.",
            )
            db.add(org_profile)
            db.commit()
            db.refresh(org_profile)

        # Ensure admin staff member entry exists
        if not db.query(OrganizationMember).filter(OrganizationMember.organization_id == org_profile.id, OrganizationMember.user_id == org_user.id).first():
            admin_member = OrganizationMember(
                organization_id=org_profile.id,
                user_id=org_user.id,
                role_in_org="admin",
            )
            db.add(admin_member)
            db.commit()

        # Link op-1 to Bengal Cricket Association
        op1 = db.query(Opportunity).filter(Opportunity.id == "op-1").first()
        if op1 and not op1.created_by_user_id:
            op1.created_by_user_id = org_user.id
            op1.organization_id = org_profile.id
            db.commit()

    # 7. Seed Scout Shortlists & Contact Requests
    if scout_user and db.query(ScoutShortlist).filter(ScoutShortlist.scout_user_id == scout_user.id).count() == 0:
        db.add(ScoutShortlist(scout_user_id=scout_user.id, athlete_slug="aarav-sen", notes="Promising left-hand opener, high strike rotation."))
        db.add(ScoutShortlist(scout_user_id=scout_user.id, athlete_slug="meera-iyer", notes="Accurate leg-spinner with great drift."))
        db.commit()

    if scout_user and db.query(ContactRequest).filter(ContactRequest.sender_user_id == scout_user.id).count() == 0:
        db.add(ContactRequest(
            sender_user_id=scout_user.id,
            athlete_slug="aarav-sen",
            subject="Eden Valley Academy Winter High-Performance Program",
            message="We have been impressed by your performances in the Bengal U19 Cup. We would like to invite you for an evaluation session.",
            status="Pending",
        ))
        db.commit()

    # 8. Link application athlete_user_id
    if aarav_user:
        for ap in db.query(Application).filter(Application.athlete_slug == "aarav-sen").all():
            if not ap.athlete_user_id:
                ap.athlete_user_id = aarav_user.id
        db.commit()

    logger.info("Database initialized and initial seed data populated successfully.")
