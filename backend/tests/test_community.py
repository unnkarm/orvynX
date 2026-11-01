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


def test_create_post(client):
    response = client.post(
        "/api/v1/community/posts",
        json={
            "authorSlug": "aarav-sen",
            "kind": "Milestone",
            "body": "Selected in the state probable list! Hard work pays off.",
        },
    )
    assert response.status_code == 201
    post = response.json()
    assert post["authorSlug"] == "aarav-sen"
    assert post["kind"] == "Milestone"
    assert "Selected in the state probable list!" in post["body"]


def test_like_and_unlike_post(client):
    # Like
    res1 = client.post("/api/v1/community/posts/p-1/like?athlete_slug=aarav-sen")
    assert res1.status_code == 200
    data1 = res1.json()
    assert data1["liked"] is True
    assert data1["likes_count"] > 64

    # Unlike
    res2 = client.post("/api/v1/community/posts/p-1/like?athlete_slug=aarav-sen")
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["liked"] is False
