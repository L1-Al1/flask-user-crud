import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app, db


@pytest.fixture()
def client():
    test_app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        }
    )
    with test_app.test_client() as test_client:
        yield test_client
    with test_app.app_context():
        db.session.remove()
        db.drop_all()


def assert_json(response):
    assert response.content_type.startswith("application/json")


def test_create_and_get_user(client):
    res = client.post(
        "/users",
        json={
            "name": "Ali Huseynli",
            "email": "ALI@Example.com",
            "age": 20,
            "role": "student",
        },
    )
    assert res.status_code == 201
    assert_json(res)
    created = res.get_json()
    assert created["id"] == 1
    assert created["name"] == "Ali Huseynli"
    assert created["email"] == "ali@example.com"
    assert created["age"] == 20
    assert created["role"] == "student"

    list_res = client.get("/users")
    assert list_res.status_code == 200
    assert_json(list_res)
    assert len(list_res.get_json()) == 1

    get_res = client.get(f"/users/{created['id']}")
    assert get_res.status_code == 200
    assert_json(get_res)
    assert get_res.get_json() == created


def test_create_validation_errors(client):
    missing_res = client.post("/users", json={"name": "Ali"})
    assert missing_res.status_code == 400
    assert_json(missing_res)
    assert missing_res.get_json() == {"error": "Name and email are required"}

    empty_res = client.post("/users", json={"name": "  ", "email": ""})
    assert empty_res.status_code == 400
    assert_json(empty_res)
    assert empty_res.get_json() == {"error": "Name and email are required"}

    bad_email = client.post("/users", json={"name": "Ali", "email": "not-an-email"})
    assert bad_email.status_code == 400
    assert_json(bad_email)

    bad_age_bool = client.post(
        "/users", json={"name": "Ali", "email": "ali@example.com", "age": True}
    )
    assert bad_age_bool.status_code == 400
    assert_json(bad_age_bool)

    bad_age_range = client.post(
        "/users", json={"name": "Ali", "email": "ali@example.com", "age": -5}
    )
    assert bad_age_range.status_code == 400
    assert_json(bad_age_range)

    bad_json = client.post(
        "/users", data="not json", content_type="application/json"
    )
    assert bad_json.status_code == 400
    assert_json(bad_json)


def test_duplicate_email_conflict(client):
    first = client.post(
        "/users", json={"name": "Ali", "email": "ali@example.com"}
    )
    assert first.status_code == 201

    dup = client.post(
        "/users", json={"name": "Ali 2", "email": "ALI@example.com"}
    )
    assert dup.status_code == 409
    assert_json(dup)
    assert "already exists" in dup.get_json()["error"]


def test_get_user_not_found(client):
    res = client.get("/users/999")
    assert res.status_code == 404
    assert_json(res)
    assert res.get_json() == {"error": "User not found"}


def test_update_user_and_errors(client):
    u1 = client.post(
        "/users",
        json={"name": "Ali", "email": "ali@example.com", "age": 20, "role": "student"},
    ).get_json()
    client.post(
        "/users",
        json={"name": "Nigar", "email": "nigar@example.com", "age": 22, "role": "admin"},
    )

    update_res = client.put(
        f"/users/{u1['id']}",
        json={
            "name": "Ali Huseynli",
            "email": "ali.h@example.com",
            "age": 21,
            "role": "instructor",
        },
    )
    assert update_res.status_code == 200
    assert_json(update_res)
    updated = update_res.get_json()
    assert updated["name"] == "Ali Huseynli"
    assert updated["email"] == "ali.h@example.com"
    assert updated["age"] == 21
    assert updated["role"] == "instructor"

    missing_fields = client.put(f"/users/{u1['id']}", json={"name": "Only Name"})
    assert missing_fields.status_code == 400
    assert_json(missing_fields)
    assert missing_fields.get_json() == {"error": "Name and email are required"}

    conflict_res = client.put(
        f"/users/{u1['id']}",
        json={"name": "Ali", "email": "nigar@example.com"},
    )
    assert conflict_res.status_code == 409
    assert_json(conflict_res)

    not_found = client.put(
        "/users/999", json={"name": "Ghost", "email": "ghost@example.com"}
    )
    assert not_found.status_code == 404
    assert_json(not_found)
    assert not_found.get_json() == {"error": "User not found"}


def test_delete_user_and_errors(client):
    created = client.post(
        "/users", json={"name": "Ali", "email": "ali@example.com"}
    ).get_json()

    del_res = client.delete(f"/users/{created['id']}")
    assert del_res.status_code == 200
    assert_json(del_res)
    assert del_res.get_json()["id"] == created["id"]

    after_get = client.get(f"/users/{created['id']}")
    assert after_get.status_code == 404
    assert_json(after_get)

    second_del = client.delete(f"/users/{created['id']}")
    assert second_del.status_code == 404
    assert_json(second_del)
    assert second_del.get_json() == {"error": "User not found"}


def test_global_json_error_handlers(client):
    not_found = client.get("/does-not-exist")
    assert not_found.status_code == 404
    assert_json(not_found)

    bad_method = client.delete("/users")
    assert bad_method.status_code == 405
    assert_json(bad_method)
