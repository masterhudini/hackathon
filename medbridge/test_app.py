from fastapi.testclient import TestClient

from medbridge.app import app


def test_demo_patient_doctor_flow() -> None:
    patient = TestClient(app)
    doctor = TestClient(app)

    # Patient login and profile/document setup.
    response = patient.post(
        "/login",
        data={"email": "patient@example.com", "password": "patient123"},
        follow_redirects=False,
    )
    assert response.status_code == 303

    response = patient.post(
        "/patient/profile",
        data={
            "first_name": "Anna",
            "last_name": "Testowa",
            "date_of_birth": "1990-01-01",
            "allergies": "Brak",
            "chronic_conditions": "Nadciśnienie",
            "medications": "Ramipryl",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303

    response = patient.post(
        "/patient/documents",
        data={"name": "Wyniki badań", "notes": "Morfologia w normie", "doctor_id": "doctor-1"},
        follow_redirects=False,
    )
    assert response.status_code == 303

    # Doctor login, profile update, and slot publication.
    response = doctor.post(
        "/login",
        data={"email": "doctor@example.com", "password": "doctor123"},
        follow_redirects=False,
    )
    assert response.status_code == 303

    response = doctor.post(
        "/doctor/profile",
        data={"first_name": "Jan", "last_name": "Specjalista", "specialization": "Internista"},
        follow_redirects=False,
    )
    assert response.status_code == 303

    response = doctor.post("/doctor/slots", data={"starts_at": "2026-06-01T09:00"}, follow_redirects=False)
    assert response.status_code == 303

    patient_page = patient.get("/patient").text
    assert "2026-06-01 09:00" in patient_page

    # Book first visible custom slot and share data.
    from medbridge.app import slots, appointments

    slot_id = next(slot.id for slot in slots.values() if slot.starts_at == "2026-06-01 09:00")
    response = patient.post(
        "/patient/appointments",
        data={"slot_id": slot_id, "share_consent": "yes"},
        follow_redirects=False,
    )
    assert response.status_code == 303

    doctor_page = doctor.get("/doctor").text
    assert "Anna Testowa" in doctor_page
    assert "Nadciśnienie" in doctor_page
    assert "Wyniki badań" in doctor_page

    appointment_id = next(a.id for a in appointments.values() if a.slot_id == slot_id)
    response = doctor.post(
        f"/doctor/appointments/{appointment_id}/summary",
        data={
            "diagnosis": "Kontrola ciśnienia",
            "recommendations": "Pomiar ciśnienia dwa razy dziennie",
            "prescriptions": "Kontynuacja Ramipryl",
            "referrals": "EKG",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303

    patient_history = patient.get("/patient").text
    assert "Kontrola ciśnienia" in patient_history
    assert "Pomiar ciśnienia dwa razy dziennie" in patient_history
    assert "EKG" in patient_history


def test_role_access_control() -> None:
    patient = TestClient(app)
    patient.post("/login", data={"email": "patient@example.com", "password": "patient123"})
    assert patient.get("/doctor").status_code == 403

    anonymous = TestClient(app)
    assert anonymous.get("/patient", follow_redirects=False).status_code == 303
