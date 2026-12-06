"""Pruebas del cliente HTTP con una API simulada (no necesitan el backend)."""

from datetime import date, time

import httpx
import pytest

from api_client.client import ApiClient, ApiError, ApiValidationError, NotFoundError
from models.medication import Medication
from models.schedule import Schedule

MEDICATION_JSON = {
    "id": "m1",
    "name": "Ibuprofeno",
    "description": "",
    "dosage": "400 mg",
    "notes": "",
    "is_active": True,
    "created_at": "2026-12-04T10:00:00Z",
    "updated_at": "2026-12-04T10:00:00Z",
    "schedule": [
        {
            "id": "s1",
            "medication_id": "m1",
            "times": ["08:00:00"],
            "days_of_week": [0, 1],
            "frequency": "daily",
            "start_date": "2026-12-01",
            "end_date": None,
            "is_active": True,
            "created_at": "2026-12-04T10:00:00Z",
        }
    ],
}


def make_client(handler) -> ApiClient:
    client = ApiClient("http://api.test")
    client.http.client = httpx.Client(
        base_url="http://api.test", transport=httpx.MockTransport(handler)
    )
    return client


def test_get_medication_builds_dataclasses():
    client = make_client(lambda request: httpx.Response(200, json=MEDICATION_JSON))

    med = client.medications.get_by_id("m1")

    assert isinstance(med, Medication)
    assert med.schedule[0].times == [time(8, 0)]
    assert med.schedule[0].start_date == date(2026, 12, 1)


def test_add_schedule_sends_expected_json():
    sent = {}

    def handler(request: httpx.Request):
        sent["body"] = request.read()
        return httpx.Response(201, json=MEDICATION_JSON["schedule"][0])

    client = make_client(handler)
    client.schedules.add(
        Schedule(id="", medication_id="m1", times=[time(8, 0)], start_date=date(2026, 12, 1))
    )

    assert b'"times":["08:00"]' in sent["body"]
    assert b'"start_date":"2026-12-01"' in sent["body"]


def test_http_errors_are_translated():
    responses = iter(
        [
            httpx.Response(404, json={"detail": "no existe"}),
            httpx.Response(422, json={"detail": "El nombre del medicamento no puede estar vacío."}),
            httpx.Response(500, text="boom"),
        ]
    )
    client = make_client(lambda request: next(responses))

    with pytest.raises(NotFoundError):
        client.medications.get_by_id("x")
    with pytest.raises(ApiValidationError):
        client.medications.add(Medication(name="", dosage="1"))
    with pytest.raises(ApiError):
        client.medications.get_all()


def test_missing_appointment_returns_none():
    client = make_client(lambda request: httpx.Response(404, json={"detail": "x"}))
    assert client.appointments.get_by_id("x") is None


def test_is_online_false_when_api_unreachable():
    def handler(request):
        raise httpx.ConnectError("sin conexión")

    assert make_client(handler).is_online() is False
