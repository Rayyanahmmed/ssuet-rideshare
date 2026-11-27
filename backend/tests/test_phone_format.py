"""Pakistani phone numbers are stored as +92XXXXXXXXXX whatever form the member types."""

import pytest

from app.core.phone import normalize_pk_phone
from tests.helpers import register


def register_payload(**overrides):
    """Build a valid registration body (same shape as helpers.register) with overrides."""
    import uuid

    from tests.helpers import student_id_for

    suffix = uuid.uuid4().hex[:6]
    body = {
        "full_name": f"Phone Test {suffix}",
        "email": f"phone{suffix}@ssuet.edu.pk",
        "password": "Password123",
        "phone": "+923001234567",
        "role": "STUDENT",
        "university_id": student_id_for(suffix),
        "department": "Computer Science",
        "degree_programme": "BCS",
        "semester": 3,
    }
    body.update(overrides)
    return body


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("03001234567", "+923001234567"),
        ("3001234567", "+923001234567"),
        ("+923001234567", "+923001234567"),
        ("923001234567", "+923001234567"),
        ("0092 300-1234567", "+923001234567"),
        ("  +92 300 123 4567  ", "+923001234567"),
    ],
)
def test_valid_pakistani_numbers_are_normalised(raw, expected):
    assert normalize_pk_phone(raw) == expected


@pytest.mark.parametrize("raw", ["12345", "0111234567", "+1 2025550123", "", "abcdefghij"])
def test_invalid_numbers_are_rejected(raw):
    with pytest.raises(ValueError):
        normalize_pk_phone(raw)


def test_register_stores_normalised_phone(client):
    payload = register_payload(phone="03001234567")
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201, response.text
    token = response.json()["access_token"]
    me = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200, me.text
    assert me.json()["phone"] == "+923001234567"


def test_register_rejects_bad_phone(client):
    payload = register_payload(phone="12345")
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 422
