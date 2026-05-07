from fastapi.testclient import TestClient

from medbridge.app import app

client = TestClient(app)


def auth(email: str, password: str) -> dict[str, str]:
    response = client.post('/api/login', json={'email': email, 'password': password})
    assert response.status_code == 200
    return {'Authorization': f"Bearer {response.json()['token']}"}


def test_end_to_end_patient_doctor_flow():
    patient_headers = auth('patient@example.com', 'patient123')
    doctor_headers = auth('doctor@example.com', 'doctor123')

    patient_profile = client.put('/api/patient/profile', headers=patient_headers, json={
        'first_name': 'Maria',
        'last_name': 'Zielinska',
        'date_of_birth': '1985-02-03',
        'allergies': 'brak',
        'chronic_conditions': 'nadcisnienie',
        'regular_medications': 'amlodypina',
    })
    assert patient_profile.status_code == 200
    assert patient_profile.json()['first_name'] == 'Maria'

    doctor_profile = client.put('/api/doctor/profile', headers=doctor_headers, json={
        'first_name': 'Jan',
        'last_name': 'Lekarski',
        'specialization': 'Internista',
        'available_slots': ['2026-06-01 12:00'],
    })
    assert doctor_profile.status_code == 200

    doctors = client.get('/api/doctors', headers=patient_headers).json()
    doctor_id = doctors[0]['user_id']
    document = client.post('/api/patient/documents', headers=patient_headers, json={
        'filename': 'historia.pdf',
        'description': 'Historia leczenia',
        'content': 'Wazne wyniki badan',
        'shared_with_doctor_ids': [doctor_id],
    })
    assert document.status_code == 200

    appointment = client.post('/api/patient/appointments', headers=patient_headers, json={
        'doctor_id': doctor_id,
        'slot': '2026-06-01 12:00',
        'share_consent': True,
    })
    assert appointment.status_code == 200
    appointment_id = appointment.json()['id']

    schedule = client.get('/api/doctor/appointments', headers=doctor_headers)
    assert schedule.status_code == 200
    assert schedule.json()[0]['patient']['data_shared'] is True

    shared = client.get(f'/api/doctor/appointments/{appointment_id}/patient', headers=doctor_headers)
    assert shared.status_code == 200
    assert shared.json()['patient']['first_name'] == 'Maria'
    assert shared.json()['documents'][0]['filename'] == 'historia.pdf'

    summary = client.post(f'/api/doctor/appointments/{appointment_id}/summary', headers=doctor_headers, json={
        'diagnosis': 'Kontrola nadcisnienia',
        'recommendations': 'Kontynuowac leczenie i mierzyc cisnienie',
        'prescribed_medications': 'amlodypina',
        'referrals': 'morfologia',
    })
    assert summary.status_code == 200
    assert summary.json()['status'] == 'completed'

    history = client.get('/api/patient/appointments', headers=patient_headers)
    assert history.status_code == 200
    assert history.json()[0]['summary']['diagnosis'] == 'Kontrola nadcisnienia'


def test_access_control_blocks_wrong_roles_and_missing_consent():
    patient_headers = auth('patient@example.com', 'patient123')
    doctor_headers = auth('doctor@example.com', 'doctor123')

    assert client.get('/api/doctor/profile', headers=patient_headers).status_code == 403
    assert client.get('/api/patient/profile', headers=doctor_headers).status_code == 403

    client.put('/api/doctor/profile', headers=doctor_headers, json={'available_slots': ['2026-06-02 09:00']})
    appointment = client.post('/api/patient/appointments', headers=patient_headers, json={
        'doctor_id': 'doctor-1',
        'slot': '2026-06-02 09:00',
        'share_consent': False,
    })
    assert appointment.status_code == 200
    blocked = client.get(f"/api/doctor/appointments/{appointment.json()['id']}/patient", headers=doctor_headers)
    assert blocked.status_code == 403
