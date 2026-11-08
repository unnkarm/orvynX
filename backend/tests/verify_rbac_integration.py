"""
Comprehensive Role-Based Access Control (RBAC) & Permissions Verification Suite
Tests all 8 steps specified in the requirements against actual database records.
"""

import os
import sys
import datetime
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Setup path and isolated in-memory DB
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.database import Base
from app.db.init_db import init_db
from app.models.user import User
from app.models.athlete import AthleteProfile
from app.models.scout import ScoutProfile, ScoutShortlist, ContactRequest
from app.models.organization import OrganizationProfile, OrganizationMember
from app.models.opportunity import Opportunity, Application

from app.schemas.user import UserCreate, UserLogin
from app.schemas.athlete import AthleteUpdate
from app.schemas.scout import ScoutProfileUpdate, ScoutShortlistCreate, ContactRequestCreate, ContactRequestUpdate
from app.schemas.organization import OrganizationProfileUpdate, StaffMemberCreate
from app.schemas.opportunity import OpportunityCreate, OpportunityUpdate, ApplicationStatusUpdate

from app.api.v1.endpoints.auth import register, login, get_current_user_profile
from app.api.v1.endpoints.athletes import update_athlete, get_my_contact_requests, update_contact_request_status
from app.api.v1.endpoints.scouts import (
    get_my_scout_profile, update_my_scout_profile,
    get_scout_shortlist, add_to_shortlist, remove_from_shortlist,
    get_scout_contact_requests, create_contact_request
)
from app.api.v1.endpoints.organizations import (
    get_my_organization, update_my_organization,
    list_staff_members, add_staff_member, remove_staff_member,
    get_organization_applications
)
from app.api.v1.endpoints.opportunities import (
    create_opportunity, update_opportunity, delete_opportunity,
    apply_to_opportunity, update_applicant_status
)
from app.api.deps import (
    get_current_user, require_role, require_athlete, require_scout, require_organization,
    check_athlete_ownership, check_organization_ownership
)
from app.core.security import create_access_token


def setup_suite_db():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSession()
    init_db(db)
    return db


def get_user_by_token(token: str, db):
    return get_current_user(token=token, db=db)


def run_all_tests():
    db = setup_suite_db()
    passed = 0
    total = 0

    print("=" * 80)
    print("STARTING ORVYN RBAC & PERMISSIONS INTEGRATION VERIFICATION")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # TEST 1: Athlete Registration & Login
    # -------------------------------------------------------------------------
    total += 1
    print("\n[TEST 1] Testing Athlete Registration, Role DB Persistence & Profile Creation...")
    ath_in = UserCreate(email="test.athlete@example.com", name="Rohan Varma", role="athlete", password="password123")
    ath_res = register(user_in=ath_in, db=db)
    assert ath_res["role"] == "athlete", f"Expected athlete, got {ath_res.get('role')}"
    assert ath_res["slug"] is not None, "Athlete slug must be generated"

    # Verify in DB
    ath_user = db.query(User).filter(User.email == "test.athlete@example.com").first()
    assert ath_user is not None
    assert ath_user.role == "athlete"
    ath_prof = db.query(AthleteProfile).filter(AthleteProfile.user_id == ath_user.id).first()
    assert ath_prof is not None, "Stub AthleteProfile must exist in DB"
    assert ath_prof.slug == ath_res["slug"]

    # Test login
    login_in = UserLogin(email="test.athlete@example.com", password="password123")
    login_res = login(credentials=login_in, db=db)
    assert login_res["access_token"] is not None
    ath_token = login_res["access_token"]

    # Verify session via get_current_user_profile
    current_ath = get_user_by_token(ath_token, db)
    me_ath = get_current_user_profile(current_user=current_ath, db=db)
    assert me_ath["role"] == "athlete"
    assert me_ath["onboarding_completed"] is False
    print("[PASS] TEST 1: Athlete registered, persisted in DB, stub created, login token verified.")
    passed += 1

    # -------------------------------------------------------------------------
    # TEST 2: Scout / Coach Registration & Login
    # -------------------------------------------------------------------------
    total += 1
    print("\n[TEST 2] Testing Scout Registration, Role DB Persistence & ScoutProfile Creation...")
    scout_in = UserCreate(email="test.scout@example.com", name="Vikram Sharma", role="scout", password="password123")
    scout_res = register(user_in=scout_in, db=db)
    assert scout_res["role"] == "scout"

    # Verify in DB
    scout_user = db.query(User).filter(User.email == "test.scout@example.com").first()
    assert scout_user.role == "scout"
    scout_prof = db.query(ScoutProfile).filter(ScoutProfile.user_id == scout_user.id).first()
    assert scout_prof is not None, "Stub ScoutProfile must exist in DB"

    # Test login
    scout_login_res = login(credentials=UserLogin(email="test.scout@example.com", password="password123"), db=db)
    scout_token = scout_login_res["access_token"]

    current_scout = get_user_by_token(scout_token, db)
    me_scout = get_current_user_profile(current_user=current_scout, db=db)
    assert me_scout["role"] == "scout"
    assert me_scout["onboarding_completed"] is False
    print("[PASS] TEST 2: Scout registered, persisted in DB, stub created, login token verified.")
    passed += 1

    # -------------------------------------------------------------------------
    # TEST 3: Organization Registration & Login
    # -------------------------------------------------------------------------
    total += 1
    print("\n[TEST 3] Testing Organization Registration, Role DB Persistence & Staff Admin Creation...")
    org_in = UserCreate(email="test.org@example.com", name="Karnataka State Academy", role="organization", password="password123")
    org_res = register(user_in=org_in, db=db)
    assert org_res["role"] == "organization"

    # Verify in DB
    org_user = db.query(User).filter(User.email == "test.org@example.com").first()
    assert org_user is not None
    assert org_user.role == "organization"
    org_prof = db.query(OrganizationProfile).filter(OrganizationProfile.user_id == org_user.id).first()
    assert org_prof is not None
    assert org_prof.verification_status == "Pending"

    # Verify admin member in OrganizationMember
    org_admin_member = db.query(OrganizationMember).filter(
        OrganizationMember.organization_id == org_prof.id,
        OrganizationMember.user_id == org_user.id,
    ).first()
    assert org_admin_member is not None
    assert org_admin_member.role_in_org == "admin"

    # Test login
    org_login_res = login(credentials=UserLogin(email="test.org@example.com", password="password123"), db=db)
    org_token = org_login_res["access_token"]

    current_org = get_user_by_token(org_token, db)
    me_org = get_current_user_profile(current_user=current_org, db=db)
    assert me_org["role"] == "organization"
    assert me_org["onboarding_completed"] is False
    print("[PASS] TEST 3: Organization registered, OrganizationProfile & admin member created, login token verified.")
    passed += 1

    # -------------------------------------------------------------------------
    # TEST 4: Role-Specific Onboarding
    # -------------------------------------------------------------------------
    total += 1
    print("\n[TEST 4] Testing Role-Specific Onboarding Flow & Profile Updates...")
    # 4a. Athlete Onboarding
    ath_update_data = AthleteUpdate(
        role="Top-order batter",
        battingStyle="Right-hand bat",
        bowlingStyle="Right-arm off break",
        level="State",
        location="Bengaluru, Karnataka",
        currentTeam="Karnataka U19",
        bio="Aggressive top-order batsman with strong back-foot play.",
    )
    updated_ath = update_athlete(slug=ath_res["slug"], athlete_in=ath_update_data, db=db, current_user=current_ath)
    assert updated_ath["role"] == "Top-order batter"
    assert updated_ath["level"] == "State"
    # Re-check onboarding_completed on /me
    me_ath_updated = get_current_user_profile(current_user=current_ath, db=db)
    assert me_ath_updated["onboarding_completed"] is True

    # 4b. Scout Onboarding
    scout_update_in = ScoutProfileUpdate(
        designation="Head of Scouting",
        organization="Karnataka Cricket Association",
        sports_covered=["Cricket"],
        location="Bengaluru",
        experience_years=10,
        accreditations="BCCI Level 2 Coach",
        bio="10+ years identifying pace bowling talent.",
    )
    updated_scout = update_my_scout_profile(profile_in=scout_update_in, db=db, current_user=current_scout)
    assert updated_scout["designation"] == "Head of Scouting"
    assert updated_scout["experience_years"] == 10
    me_scout_updated = get_current_user_profile(current_user=current_scout, db=db)
    assert me_scout_updated["onboarding_completed"] is True

    # 4c. Organization Onboarding
    org_update_in = OrganizationProfileUpdate(
        name="Karnataka State Elite Academy",
        org_type="Academy",
        sports_supported=["Cricket"],
        location="Bengaluru, Karnataka",
        contact_person="Ramesh Rao",
        contact_email="ramesh@ksacademy.org",
        contact_phone="+91 80 2345 6789",
        website="https://ksacademy.org",
        about="Premier state-of-the-art cricket high performance academy.",
    )
    updated_org = update_my_organization(org_in=org_update_in, db=db, current_user=current_org)
    assert updated_org["name"] == "Karnataka State Elite Academy"
    assert updated_org["contact_email"] == "ramesh@ksacademy.org"
    me_org_updated = get_current_user_profile(current_user=current_org, db=db)
    assert me_org_updated["onboarding_completed"] is True

    print("[PASS] TEST 4: Role-specific onboarding completes for Athlete, Scout, and Organization.")
    passed += 1

    # -------------------------------------------------------------------------
    # TEST 5: Backend Authorization & Ownership - Cross-User Profile Editing
    # -------------------------------------------------------------------------
    total += 1
    print("\n[TEST 5] Testing Cross-User Profile Editing Security Checks (403 Forbidden)...")
    # Register Athlete 2
    ath2_in = UserCreate(email="attacker.athlete@example.com", name="Sneaky Player", role="athlete", password="password123")
    ath2_res = register(user_in=ath2_in, db=db)
    ath2_login = login(credentials=UserLogin(email="attacker.athlete@example.com", password="password123"), db=db)
    ath2_user = get_user_by_token(ath2_login["access_token"], db)

    # Athlete 2 attempts to edit Athlete 1's profile
    forbidden_caught = False
    try:
        update_athlete(
            slug=ath_res["slug"],
            athlete_in=AthleteUpdate(name="Hacked Profile"),
            db=db,
            current_user=ath2_user,
        )
    except HTTPException as e:
        if e.status_code == 403:
            forbidden_caught = True
            print(f"  -> Caught expected 403 Forbidden: {e.detail}")

    assert forbidden_caught, "Athlete 2 editing Athlete 1's profile MUST be blocked with 403 Forbidden"
    print("[PASS] TEST 5: Unauthorized cross-user profile modification strictly blocked with 403.")
    passed += 1

    # -------------------------------------------------------------------------
    # TEST 6: Scout Shortlist & Contact Outreach Permissions
    # -------------------------------------------------------------------------
    total += 1
    print("\n[TEST 6] Testing Scout Shortlist & Contact Outreach Permissions...")
    # Scout adds Athlete 1 to shortlist
    sl_in = ScoutShortlistCreate(athlete_slug=ath_res["slug"], notes="Top prospect for U19 tournament")
    sl_item = add_to_shortlist(athlete_slug=ath_res["slug"], body=sl_in, db=db, current_user=current_scout)
    assert sl_item["athlete_slug"] == ath_res["slug"]

    # Verify idempotent shortlist addition (updates notes if already in shortlist)
    sl_updated = add_to_shortlist(
        athlete_slug=ath_res["slug"],
        body=ScoutShortlistCreate(athlete_slug=ath_res["slug"], notes="Updated notes for U19 tournament"),
        db=db,
        current_user=current_scout,
    )
    assert sl_updated["notes"] == "Updated notes for U19 tournament"

    # Non-scout (Athlete) cannot call scout endpoints
    ath_scout_blocked = False
    try:
        # require_scout check
        require_scout(ath_user)
    except HTTPException as e:
        if e.status_code == 403:
            ath_scout_blocked = True
            print(f"  -> Caught expected 403 for Athlete accessing Scout API: {e.detail}")
    assert ath_scout_blocked, "Athlete accessing scout shortlist must return 403"

    # Scout sends contact request to Athlete 1
    cr_in = ContactRequestCreate(
        athlete_slug=ath_res["slug"],
        subject="Invitation to Academy Trials",
        message="We were impressed by your technique and invite you for our squad trials.",
    )
    cr_res = create_contact_request(request_in=cr_in, db=db, current_user=current_scout)
    cr_id = cr_res["id"]

    # Athlete 1 reads contact requests
    my_requests = get_my_contact_requests(db=db, current_user=current_ath)
    assert len(my_requests) >= 1
    assert any(r["id"] == cr_id for r in my_requests)

    # Athlete 1 accepts request
    accepted = update_contact_request_status(
        request_id=cr_id,
        status_update=ContactRequestUpdate(status="Accepted"),
        db=db,
        current_user=current_ath,
    )
    assert accepted["status"] == "Accepted"

    # Athlete 2 cannot modify Athlete 1's contact request
    ath2_cr_blocked = False
    try:
        update_contact_request_status(
            request_id=cr_id,
            status_update=ContactRequestUpdate(status="Declined"),
            db=db,
            current_user=ath2_user,
        )
    except HTTPException as e:
        if e.status_code == 403:
            ath2_cr_blocked = True
    assert ath2_cr_blocked, "Cross-athlete contact request update must return 403"

    # Scout removes from shortlist
    remove_res = remove_from_shortlist(athlete_slug=ath_res["slug"], db=db, current_user=current_scout)
    assert "removed" in remove_res.get("message", "").lower()
    print("[PASS] TEST 6: Scout shortlisting, contact requests, and athlete response permissions verified.")
    passed += 1

    # -------------------------------------------------------------------------
    # TEST 7: Cross-Organization Opportunity & Application Ownership
    # -------------------------------------------------------------------------
    total += 1
    print("\n[TEST 7] Testing Cross-Organization Opportunity & Application Ownership...")
    # Org A creates Opportunity
    opp_in = OpportunityCreate(
        type="Trial",
        title="Karnataka State U19 Open Selection",
        organization="Karnataka State Elite Academy",
        location="Bengaluru",
        deadline="2026-12-31",
        ageCategories=["Under 19"],
        summary="State selection trials for youth cricketers.",
    )
    opp_a = create_opportunity(opp_in=opp_in, db=db, current_user=current_org)
    assert opp_a.id is not None
    assert opp_a.organization_id == org_prof.id

    # Athlete cannot create opportunity
    ath_create_opp_blocked = False
    try:
        create_opportunity(opp_in=opp_in, db=db, current_user=current_ath)
    except HTTPException as e:
        if e.status_code == 403:
            ath_create_opp_blocked = True
    assert ath_create_opp_blocked, "Athlete attempting to create opportunity must return 403"

    # Register Org B
    org_b_in = UserCreate(email="org_b@example.com", name="Rival Cricket Club", role="organization", password="password123")
    register(user_in=org_b_in, db=db)
    org_b_login = login(credentials=UserLogin(email="org_b@example.com", password="password123"), db=db)
    current_org_b = get_user_by_token(org_b_login["access_token"], db)

    # Org B attempts to update Org A's opportunity
    org_b_edit_blocked = False
    try:
        update_opportunity(
            id=opp_a.id,
            opp_in=OpportunityUpdate(title="Malicious Title"),
            db=db,
            current_user=current_org_b,
        )
    except HTTPException as e:
        if e.status_code == 403:
            org_b_edit_blocked = True
            print(f"  -> Caught expected 403 for Org B editing Org A's opportunity: {e.detail}")
    assert org_b_edit_blocked, "Org B editing Org A's opportunity must be blocked with 403"

    # Org B attempts to delete Org A's opportunity
    org_b_del_blocked = False
    try:
        delete_opportunity(id=opp_a.id, db=db, current_user=current_org_b)
    except HTTPException as e:
        if e.status_code == 403:
            org_b_del_blocked = True
    assert org_b_del_blocked, "Org B deleting Org A's opportunity must be blocked with 403"

    # Athlete 1 applies for Org A's opportunity
    app_res = apply_to_opportunity(id=opp_a.id, db=db, current_user=current_ath)
    assert app_res["status"] == "New"
    assert app_res["slug"] == ath_res["slug"]

    # Athlete 2 attempts to apply impersonating Athlete 1
    impersonate_blocked = False
    try:
        apply_to_opportunity(id=opp_a.id, athlete_slug=ath_res["slug"], db=db, current_user=ath2_user)
    except HTTPException as e:
        if e.status_code == 403:
            impersonate_blocked = True
            print(f"  -> Caught expected 403 for athlete impersonation: {e.detail}")
    assert impersonate_blocked, "Athlete cannot apply for another athlete"

    # Org B attempts to alter applicant status on Org A's opportunity
    org_b_status_blocked = False
    try:
        update_applicant_status(
            id=opp_a.id,
            athlete_slug=ath_res["slug"],
            status_update=ApplicationStatusUpdate(status="Declined"),
            db=db,
            current_user=current_org_b,
        )
    except HTTPException as e:
        if e.status_code == 403:
            org_b_status_blocked = True
    assert org_b_status_blocked, "Org B cannot update applicant status on Org A's opportunity"

    # Org A successfully updates applicant status
    updated_app = update_applicant_status(
        id=opp_a.id,
        athlete_slug=ath_res["slug"],
        status_update=ApplicationStatusUpdate(status="Shortlisted"),
        db=db,
        current_user=current_org,
    )
    assert updated_app["status"] == "Shortlisted"
    print("[PASS] TEST 7: Cross-organization opportunity and applicant permissions strictly enforced.")
    passed += 1

    # -------------------------------------------------------------------------
    # TEST 8: Organization Multi-Staff Management
    # -------------------------------------------------------------------------
    total += 1
    print("\n[TEST 8] Testing Organization Multi-Staff Management Permissions...")
    # Register a coach user
    coach_in = UserCreate(email="staff.coach@example.com", name="Anand K", role="coach", password="password123")
    register(user_in=coach_in, db=db)

    # Org A Admin adds coach as staff member
    staff_in = StaffMemberCreate(email="staff.coach@example.com", role_in_org="coach")
    staff_member = add_staff_member(staff_in=staff_in, db=db, current_user=current_org)
    assert staff_member["email"] == "staff.coach@example.com"
    assert staff_member["role_in_org"] == "coach"
    member_id = staff_member["id"]

    # Org B attempts to remove Org A's staff member
    org_b_staff_del_blocked = False
    try:
        remove_staff_member(member_id=member_id, db=db, current_user=current_org_b)
    except HTTPException as e:
        if e.status_code == 403:
            org_b_staff_del_blocked = True
    assert org_b_staff_del_blocked, "Org B cannot remove Org A's staff member"

    # Org A Admin removes staff member
    del_res = remove_staff_member(member_id=member_id, db=db, current_user=current_org)
    assert "removed" in del_res.get("message", "").lower()

    # Verify removed in DB
    db_member = db.query(OrganizationMember).filter(OrganizationMember.id == member_id).first()
    assert db_member is None
    print("[PASS] TEST 8: Multi-staff addition, cross-org boundary protection, and removal verified.")
    passed += 1

    # -------------------------------------------------------------------------
    # TEST 9: Token Expiration, Invalidation & Tampering
    # -------------------------------------------------------------------------
    total += 1
    print("\n[TEST 9] Testing Token Expiration, Tampering & Security Rejections (401)...")
    # Expired token
    expired_token = create_access_token(
        subject=str(ath_user.id),
        role="athlete",
        name=ath_user.name,
        expires_delta=datetime.timedelta(seconds=-60),
    )
    exp_caught = False
    try:
        get_current_user(token=expired_token, db=db)
    except HTTPException as e:
        if e.status_code == 401 and "expired" in e.detail.lower():
            exp_caught = True
            print(f"  -> Caught expected 401 for expired token: {e.detail}")
    assert exp_caught, "Expired token must raise 401"

    # Tampered / bogus token
    bogus_caught = False
    try:
        get_current_user(token="invalid.bogus.jwt.token", db=db)
    except HTTPException as e:
        if e.status_code == 401:
            bogus_caught = True
            print(f"  -> Caught expected 401 for bogus token: {e.detail}")
    assert bogus_caught, "Tampered token must raise 401"
    print("[PASS] TEST 9: Expired and tampered tokens rejected with 401 Unauthorized.")
    passed += 1

    # -------------------------------------------------------------------------
    # TEST 10: Session Persistence & Dynamic Role Reconstruction from DB
    # -------------------------------------------------------------------------
    total += 1
    print("\n[TEST 10] Testing Session Persistence & Role Reconstruction Directly from DB...")
    # Emulate client restart / refresh: /api/v1/auth/me called with valid token
    fresh_user = get_user_by_token(ath_token, db)
    refreshed_me = get_current_user_profile(current_user=fresh_user, db=db)
    assert refreshed_me["id"] == ath_user.id
    assert refreshed_me["role"] == "athlete"
    assert refreshed_me["email"] == "test.athlete@example.com"
    assert refreshed_me["onboarding_completed"] is True

    # Confirm authorization checks rely on DB, not client claims
    # If role in database changes, authorization immediately reflects database
    ath_user.role = "scout"
    db.commit()
    db.refresh(ath_user)

    # Calling require_scout now succeeds
    allowed_scout = require_scout(ath_user)
    assert allowed_scout.id == ath_user.id

    # Calling require_athlete now fails
    ath_guard_failed = False
    try:
        require_athlete(ath_user)
    except HTTPException as e:
        if e.status_code == 403:
            ath_guard_failed = True
    assert ath_guard_failed, "Role check MUST reflect current database state immediately"
    print("[PASS] TEST 10: Role authorization verified against live DB on every request.")
    passed += 1

    print("\n" + "=" * 80)
    print(f"ALL TESTS PASSED: {passed} / {total} tests succeeded!")
    print("=" * 80)


if __name__ == "__main__":
    run_all_tests()
