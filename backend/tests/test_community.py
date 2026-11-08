def test_get_community_posts(client):
    response = client.get("/api/v1/community/posts")
    assert response.status_code == 200
    posts = response.json()
    assert len(posts) >= 4
    first = posts[0]
    assert "id" in first
    assert "authorSlug" in first
    assert "kind" in first
    assert "body" in first
    assert "when" in first


def test_create_post(client, auth_headers):
    response = client.post(
        "/api/v1/community/posts",
        headers=auth_headers,
        json={
            "authorSlug": "rohan-gill",
            "kind": "Milestone",
            "body": "Selected in the state probable list! Hard work pays off.",
        },
    )
    assert response.status_code == 201
    post = response.json()
    assert post["authorSlug"] == "aarav-sen"
    assert post["kind"] == "Milestone"
    assert "Selected in the state probable list!" in post["body"]


def test_post_creation_requires_authenticated_athlete(client):
    response = client.post(
        "/api/v1/community/posts",
        json={"authorSlug": "aarav-sen", "kind": "Update", "body": "Training update"},
    )
    assert response.status_code == 401


def test_like_and_unlike_post(client, auth_headers):
    # Like
    res1 = client.post("/api/v1/community/posts/p-1/like", headers=auth_headers)
    assert res1.status_code == 200
    data1 = res1.json()
    assert data1["liked"] is True
    assert data1["likes_count"] > 64

    # Unlike
    res2 = client.post("/api/v1/community/posts/p-1/like", headers=auth_headers)
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["liked"] is False


def test_authenticated_comment_and_activity(client, auth_headers):
    response = client.post(
        "/api/v1/community/posts/p-1/comments",
        headers=auth_headers,
        json={"body": "Great work at the crease!"},
    )
    assert response.status_code == 201
    comment = response.json()
    assert comment["athlete_slug"] == "aarav-sen"
    assert comment["body"] == "Great work at the crease!"

    listed = client.get("/api/v1/community/posts/p-1/comments")
    assert listed.status_code == 200
    assert any(item["id"] == comment["id"] for item in listed.json())

    activity = client.get("/api/v1/community/activity?athlete_slug=aarav-sen")
    assert activity.status_code == 200
    assert any("Commented on" in item["summary"] for item in activity.json())


def test_authenticated_follow_and_following_feed(client, auth_headers):
    followed_before = client.get("/api/v1/community/follows", headers=auth_headers)
    assert followed_before.status_code == 200

    followed = client.post(
        "/api/v1/community/athletes/meera-iyer/follow",
        headers=auth_headers,
    )
    assert followed.status_code == 200
    assert followed.json()["followed"] is True
    assert "meera-iyer" in client.get(
        "/api/v1/community/follows", headers=auth_headers
    ).json()

    feed = client.get("/api/v1/community/feed", headers=auth_headers)
    assert feed.status_code == 200
    assert any(post["authorSlug"] == "meera-iyer" for post in feed.json())

    unfollowed = client.post(
        "/api/v1/community/athletes/meera-iyer/follow",
        headers=auth_headers,
    )
    assert unfollowed.status_code == 200
    assert unfollowed.json()["followed"] is False
