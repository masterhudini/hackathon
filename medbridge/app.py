"""MedBridge prototype.

Run locally:
    pip install -r requirements.txt
    uvicorn medbridge.app:app --reload

Seed users:
    patient@example.com / patient123
    doctor@example.com  / doctor123
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Literal
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

Role = Literal["patient", "doctor"]


@dataclass
class User:
    id: str
    email: str
    password: str
    role: Role


@dataclass
class PatientProfile:
    user_id: str
    first_name: str = "Anna"
    last_name: str = "Kowalska"
    date_of_birth: str = "1990-04-12"
    allergies: str = "penicylina"
    chronic_conditions: str = "astma"
    regular_medications: str = "salbutamol w razie potrzeby"


@dataclass
class DoctorProfile:
    user_id: str
    first_name: str = "Piotr"
    last_name: str = "Nowak"
    specialization: str = "Kardiolog"
    available_slots: list[str] = field(default_factory=lambda: ["2026-05-08 09:00", "2026-05-08 10:00"])


@dataclass
class MedicalDocument:
    id: str
    patient_id: str
    filename: str
    description: str
    content: str
    shared_with_doctor_ids: list[str]
    created_at: str


@dataclass
class VisitSummary:
    diagnosis: str
    recommendations: str
    prescribed_medications: str
    referrals: str
    created_at: str


@dataclass
class Appointment:
    id: str
    patient_id: str
    doctor_id: str
    slot: str
    status: str = "scheduled"
    share_consent: bool = True
    summary: VisitSummary | None = None


class ProfileUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    date_of_birth: str | None = None
    allergies: str | None = None
    chronic_conditions: str | None = None
    regular_medications: str | None = None
    specialization: str | None = None
    available_slots: list[str] | None = None


class LoginRequest(BaseModel):
    email: str
    password: str


class DocumentCreate(BaseModel):
    filename: str = Field(min_length=1)
    description: str = ""
    content: str = ""
    shared_with_doctor_ids: list[str] = Field(default_factory=list)


class AppointmentCreate(BaseModel):
    doctor_id: str
    slot: str
    share_consent: bool = True


class ConsentUpdate(BaseModel):
    share_consent: bool


class VisitSummaryCreate(BaseModel):
    diagnosis: str
    recommendations: str
    prescribed_medications: str = ""
    referrals: str = ""


app = FastAPI(title="MedBridge", version="0.1.0")

USERS: dict[str, User] = {
    "patient-1": User("patient-1", "patient@example.com", "patient123", "patient"),
    "doctor-1": User("doctor-1", "doctor@example.com", "doctor123", "doctor"),
}
PATIENTS: dict[str, PatientProfile] = {"patient-1": PatientProfile("patient-1")}
DOCTORS: dict[str, DoctorProfile] = {"doctor-1": DoctorProfile("doctor-1")}
DOCUMENTS: dict[str, MedicalDocument] = {}
APPOINTMENTS: dict[str, Appointment] = {}
TOKENS: dict[str, str] = {}


def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def public_user(user: User) -> dict[str, str]:
    return {"id": user.id, "email": user.email, "role": user.role}


def serialize(value: Any) -> Any:
    if value is None:
        return None
    if hasattr(value, "__dataclass_fields__"):
        data = asdict(value)
        if isinstance(value, DoctorProfile):
            user = USERS[value.user_id]
            data.update({"email": user.email, "id": value.user_id})
        if isinstance(value, PatientProfile):
            user = USERS[value.user_id]
            data.update({"email": user.email, "id": value.user_id})
        return data
    if isinstance(value, list):
        return [serialize(item) for item in value]
    return value


def current_user(authorization: str | None = Header(default=None)) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token")
    token = authorization.removeprefix("Bearer ").strip()
    user_id = TOKENS.get(token)
    if not user_id:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token")
    return USERS[user_id]


def require_role(role: Role):
    def checker(user: User = Depends(current_user)) -> User:
        if user.role != role:
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"Only {role}s can access this resource")
        return user

    return checker


def patient_can_share_with_doctor(patient_id: str, doctor_id: str) -> bool:
    return any(
        appointment.patient_id == patient_id
        and appointment.doctor_id == doctor_id
        and appointment.share_consent
        for appointment in APPOINTMENTS.values()
    )


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return HTML


@app.post("/api/login")
def login(payload: LoginRequest) -> dict[str, Any]:
    for user in USERS.values():
        if user.email == payload.email and user.password == payload.password:
            token = uuid4().hex
            TOKENS[token] = user.id
            return {"token": token, "user": public_user(user)}
    raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")


@app.get("/api/me")
def me(user: User = Depends(current_user)) -> dict[str, Any]:
    return {"user": public_user(user), "profile": serialize(PATIENTS.get(user.id) or DOCTORS.get(user.id))}


@app.get("/api/patient/profile")
def get_patient_profile(user: User = Depends(require_role("patient"))) -> dict[str, Any]:
    return serialize(PATIENTS[user.id])


@app.put("/api/patient/profile")
def update_patient_profile(payload: ProfileUpdate, user: User = Depends(require_role("patient"))) -> dict[str, Any]:
    profile = PATIENTS[user.id]
    for field_name in ["first_name", "last_name", "date_of_birth", "allergies", "chronic_conditions", "regular_medications"]:
        value = getattr(payload, field_name)
        if value is not None:
            setattr(profile, field_name, value)
    return serialize(profile)


@app.get("/api/doctor/profile")
def get_doctor_profile(user: User = Depends(require_role("doctor"))) -> dict[str, Any]:
    return serialize(DOCTORS[user.id])


@app.put("/api/doctor/profile")
def update_doctor_profile(payload: ProfileUpdate, user: User = Depends(require_role("doctor"))) -> dict[str, Any]:
    profile = DOCTORS[user.id]
    for field_name in ["first_name", "last_name", "specialization", "available_slots"]:
        value = getattr(payload, field_name)
        if value is not None:
            setattr(profile, field_name, value)
    return serialize(profile)


@app.get("/api/doctors")
def list_doctors(user: User = Depends(require_role("patient"))) -> list[dict[str, Any]]:
    return [serialize(profile) for profile in DOCTORS.values()]


@app.post("/api/patient/documents")
def create_document(payload: DocumentCreate, user: User = Depends(require_role("patient"))) -> dict[str, Any]:
    unknown = [doctor_id for doctor_id in payload.shared_with_doctor_ids if doctor_id not in DOCTORS]
    if unknown:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Unknown doctor ids: {unknown}")
    document = MedicalDocument(
        id=uuid4().hex,
        patient_id=user.id,
        filename=payload.filename,
        description=payload.description,
        content=payload.content,
        shared_with_doctor_ids=payload.shared_with_doctor_ids,
        created_at=now(),
    )
    DOCUMENTS[document.id] = document
    return serialize(document)


@app.get("/api/patient/documents")
def list_patient_documents(user: User = Depends(require_role("patient"))) -> list[dict[str, Any]]:
    return [serialize(doc) for doc in DOCUMENTS.values() if doc.patient_id == user.id]


@app.post("/api/patient/appointments")
def create_appointment(payload: AppointmentCreate, user: User = Depends(require_role("patient"))) -> dict[str, Any]:
    doctor = DOCTORS.get(payload.doctor_id)
    if not doctor:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Doctor not found")
    if payload.slot not in doctor.available_slots:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Selected slot is not available")
    appointment = Appointment(id=uuid4().hex, patient_id=user.id, doctor_id=payload.doctor_id, slot=payload.slot, share_consent=payload.share_consent)
    APPOINTMENTS[appointment.id] = appointment
    doctor.available_slots.remove(payload.slot)
    return serialize(appointment)


@app.put("/api/patient/appointments/{appointment_id}/consent")
def update_consent(appointment_id: str, payload: ConsentUpdate, user: User = Depends(require_role("patient"))) -> dict[str, Any]:
    appointment = APPOINTMENTS.get(appointment_id)
    if not appointment or appointment.patient_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Appointment not found")
    appointment.share_consent = payload.share_consent
    return serialize(appointment)


@app.get("/api/patient/appointments")
def list_patient_appointments(user: User = Depends(require_role("patient"))) -> list[dict[str, Any]]:
    return [appointment_view(appointment) for appointment in APPOINTMENTS.values() if appointment.patient_id == user.id]


@app.get("/api/doctor/appointments")
def list_doctor_appointments(user: User = Depends(require_role("doctor"))) -> list[dict[str, Any]]:
    return [appointment_view(appointment, include_patient=True, doctor_id=user.id) for appointment in APPOINTMENTS.values() if appointment.doctor_id == user.id]


@app.get("/api/doctor/appointments/{appointment_id}/patient")
def doctor_patient_data(appointment_id: str, user: User = Depends(require_role("doctor"))) -> dict[str, Any]:
    appointment = APPOINTMENTS.get(appointment_id)
    if not appointment or appointment.doctor_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Appointment not found")
    if not appointment.share_consent:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Patient did not consent to data sharing")
    documents = [
        doc for doc in DOCUMENTS.values()
        if doc.patient_id == appointment.patient_id and (user.id in doc.shared_with_doctor_ids or patient_can_share_with_doctor(appointment.patient_id, user.id))
    ]
    return {"patient": serialize(PATIENTS[appointment.patient_id]), "documents": serialize(documents), "appointment": serialize(appointment)}


@app.post("/api/doctor/appointments/{appointment_id}/summary")
def add_summary(appointment_id: str, payload: VisitSummaryCreate, user: User = Depends(require_role("doctor"))) -> dict[str, Any]:
    appointment = APPOINTMENTS.get(appointment_id)
    if not appointment or appointment.doctor_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Appointment not found")
    appointment.status = "completed"
    appointment.summary = VisitSummary(payload.diagnosis, payload.recommendations, payload.prescribed_medications, payload.referrals, now())
    return serialize(appointment)


def appointment_view(appointment: Appointment, include_patient: bool = False, doctor_id: str | None = None) -> dict[str, Any]:
    data = serialize(appointment)
    doctor = DOCTORS[appointment.doctor_id]
    data["doctor"] = {"id": doctor.user_id, "name": f"{doctor.first_name} {doctor.last_name}", "specialization": doctor.specialization}
    if include_patient:
        patient = PATIENTS[appointment.patient_id]
        data["patient"] = {"id": patient.user_id, "name": f"{patient.first_name} {patient.last_name}", "data_shared": appointment.share_consent}
        if doctor_id and appointment.share_consent:
            data["shared_documents_count"] = len([doc for doc in DOCUMENTS.values() if doc.patient_id == patient.user_id])
    return data


HTML = r"""
<!doctype html>
<html lang="pl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>MedBridge</title>
  <style>
    body{font-family:system-ui,Arial,sans-serif;margin:0;background:#f6f8fb;color:#172033} header{background:#0f766e;color:white;padding:1rem 2rem} main{max-width:1120px;margin:auto;padding:1rem;display:grid;gap:1rem} section{background:white;border-radius:12px;padding:1rem;box-shadow:0 1px 8px #d8dee9} input,textarea,select,button{display:block;width:100%;box-sizing:border-box;margin:.35rem 0 .75rem;padding:.65rem;border:1px solid #cbd5e1;border-radius:8px} button{background:#0f766e;color:white;border:0;cursor:pointer;font-weight:700}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1rem}.hidden{display:none}.card{border:1px solid #e2e8f0;border-radius:8px;padding:.75rem;margin:.5rem 0}.muted{color:#64748b}.danger{background:#be123c} pre{white-space:pre-wrap;background:#f1f5f9;padding:.75rem;border-radius:8px}
  </style>
</head>
<body>
<header><h1>MedBridge</h1><p>Scentralizowana dokumentacja pacjenta i obsługa wizyt lekarskich</p></header>
<main>
<section id="login"><h2>Logowanie</h2><p class="muted">Demo: patient@example.com / patient123 albo doctor@example.com / doctor123</p><input id="email" value="patient@example.com"><input id="password" type="password" value="patient123"><button onclick="signIn()">Zaloguj</button></section>
<section id="session" class="hidden"><b id="who"></b><button class="danger" onclick="logout()">Wyloguj</button></section>
<div id="patient" class="hidden grid">
<section><h2>Profil pacjenta</h2><input id="pFirst" placeholder="Imię"><input id="pLast" placeholder="Nazwisko"><input id="pDob" placeholder="Data urodzenia"><textarea id="pAllergies" placeholder="Alergie"></textarea><textarea id="pChronic" placeholder="Choroby przewlekłe"></textarea><textarea id="pMeds" placeholder="Stałe leki"></textarea><button onclick="savePatientProfile()">Zapisz profil</button></section>
<section><h2>Dokumentacja medyczna</h2><input id="docName" placeholder="Nazwa pliku" value="wyniki-morfologia.pdf"><input id="docDesc" placeholder="Opis" value="Morfologia krwi"><textarea id="docContent" placeholder="Treść / notatka">Hemoglobina i leukocyty w normie.</textarea><button onclick="addDocument()">Dodaj i udostępnij dokument lekarzom</button><div id="documents"></div></section>
<section><h2>Umawianie wizyty</h2><select id="doctorSelect" onchange="renderSlots()"></select><select id="slotSelect"></select><label><input id="consent" type="checkbox" checked style="display:inline;width:auto"> zgoda na udostępnienie danych lekarzowi</label><button onclick="bookAppointment()">Umów wizytę</button></section>
<section><h2>Historia wizyt i zalecenia</h2><div id="patientAppointments"></div></section>
</div>
<div id="doctor" class="hidden grid">
<section><h2>Profil lekarza</h2><input id="dFirst" placeholder="Imię"><input id="dLast" placeholder="Nazwisko"><input id="dSpec" placeholder="Specjalizacja"><textarea id="dSlots" placeholder="Terminy, każdy w osobnej linii"></textarea><button onclick="saveDoctorProfile()">Zapisz profil i terminy</button></section>
<section><h2>Harmonogram</h2><div id="doctorAppointments"></div></section>
<section><h2>Dane pacjenta i podsumowanie wizyty</h2><div id="patientData"></div><input id="summaryAppointment" placeholder="ID wizyty"><input id="diagnosis" placeholder="Rozpoznanie"><textarea id="recommendations" placeholder="Zalecenia"></textarea><textarea id="medications" placeholder="Przepisane leki"></textarea><textarea id="referrals" placeholder="Skierowania"></textarea><button onclick="addSummary()">Dodaj podsumowanie</button></section>
</div>
</main>
<script>
let token=localStorage.medbridgeToken||''; let user=null; let doctors=[];
async function api(path, opts={}){opts.headers={...(opts.headers||{}),'Content-Type':'application/json'}; if(token) opts.headers.Authorization='Bearer '+token; const res=await fetch(path,opts); if(!res.ok) throw new Error(await res.text()); return res.json();}
async function signIn(){const data=await api('/api/login',{method:'POST',body:JSON.stringify({email:email.value,password:password.value})}); token=data.token; localStorage.medbridgeToken=token; await load();}
function logout(){localStorage.removeItem('medbridgeToken'); token=''; location.reload();}
async function load(){if(!token)return; const data=await api('/api/me'); user=data.user; login.classList.add('hidden'); session.classList.remove('hidden'); who.textContent=`${user.email} (${user.role})`; patient.classList.toggle('hidden',user.role!=='patient'); doctor.classList.toggle('hidden',user.role!=='doctor'); if(user.role==='patient') await loadPatient(); else await loadDoctor();}
async function loadPatient(){const p=await api('/api/patient/profile'); pFirst.value=p.first_name; pLast.value=p.last_name; pDob.value=p.date_of_birth; pAllergies.value=p.allergies; pChronic.value=p.chronic_conditions; pMeds.value=p.regular_medications; doctors=await api('/api/doctors'); doctorSelect.innerHTML=doctors.map(d=>`<option value="${d.user_id}">${d.first_name} ${d.last_name} - ${d.specialization}</option>`).join(''); renderSlots(); await renderDocuments(); await renderPatientAppointments();}
function renderSlots(){const d=doctors.find(x=>x.user_id===doctorSelect.value); slotSelect.innerHTML=(d?.available_slots||[]).map(s=>`<option>${s}</option>`).join('');}
async function savePatientProfile(){await api('/api/patient/profile',{method:'PUT',body:JSON.stringify({first_name:pFirst.value,last_name:pLast.value,date_of_birth:pDob.value,allergies:pAllergies.value,chronic_conditions:pChronic.value,regular_medications:pMeds.value})}); alert('Zapisano profil');}
async function addDocument(){await api('/api/patient/documents',{method:'POST',body:JSON.stringify({filename:docName.value,description:docDesc.value,content:docContent.value,shared_with_doctor_ids:doctors.map(d=>d.user_id)})}); await renderDocuments();}
async function renderDocuments(){const docs=await api('/api/patient/documents'); documents.innerHTML=docs.map(d=>`<div class=card><b>${d.filename}</b><p>${d.description}</p><p class=muted>Udostępniono: ${d.shared_with_doctor_ids.join(', ')}</p></div>`).join('');}
async function bookAppointment(){await api('/api/patient/appointments',{method:'POST',body:JSON.stringify({doctor_id:doctorSelect.value,slot:slotSelect.value,share_consent:consent.checked})}); await loadPatient();}
async function renderPatientAppointments(){const apps=await api('/api/patient/appointments'); patientAppointments.innerHTML=apps.map(a=>`<div class=card><b>${a.slot}</b> ${a.doctor.name} (${a.status})<br>Zgoda: ${a.share_consent?'tak':'nie'}<pre>${a.summary?`Rozpoznanie: ${a.summary.diagnosis}\nZalecenia: ${a.summary.recommendations}\nLeki: ${a.summary.prescribed_medications}\nSkierowania: ${a.summary.referrals}`:'Brak podsumowania'}</pre></div>`).join('');}
async function loadDoctor(){const d=await api('/api/doctor/profile'); dFirst.value=d.first_name; dLast.value=d.last_name; dSpec.value=d.specialization; dSlots.value=d.available_slots.join('\n'); await renderDoctorAppointments();}
async function saveDoctorProfile(){await api('/api/doctor/profile',{method:'PUT',body:JSON.stringify({first_name:dFirst.value,last_name:dLast.value,specialization:dSpec.value,available_slots:dSlots.value.split('\n').map(s=>s.trim()).filter(Boolean)})}); alert('Zapisano profil lekarza');}
async function renderDoctorAppointments(){const apps=await api('/api/doctor/appointments'); doctorAppointments.innerHTML=apps.map(a=>`<div class=card><b>${a.slot}</b> ${a.patient.name} (${a.status})<br>ID: ${a.id}<br>Dane udostępnione: ${a.patient.data_shared?'tak':'nie'}<button onclick="loadPatientData('${a.id}')">Podgląd danych</button></div>`).join('');}
async function loadPatientData(id){summaryAppointment.value=id; const d=await api(`/api/doctor/appointments/${id}/patient`); patientData.innerHTML=`<div class=card><b>${d.patient.first_name} ${d.patient.last_name}</b><p>Alergie: ${d.patient.allergies}</p><p>Choroby: ${d.patient.chronic_conditions}</p><p>Leki: ${d.patient.regular_medications}</p><h3>Dokumenty</h3>${d.documents.map(x=>`<pre>${x.filename}\n${x.description}\n${x.content}</pre>`).join('')}</div>`;}
async function addSummary(){await api(`/api/doctor/appointments/${summaryAppointment.value}/summary`,{method:'POST',body:JSON.stringify({diagnosis:diagnosis.value,recommendations:recommendations.value,prescribed_medications:medications.value,referrals:referrals.value})}); await renderDoctorAppointments(); alert('Dodano podsumowanie');}
load().catch(()=>{});
</script>
</body>
</html>
"""
