from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from html import escape
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from starlette.datastructures import FormData

app = FastAPI(title="MedBridge")


@dataclass
class User:
    id: str
    email: str
    password: str
    role: str
    profile: dict[str, Any]


@dataclass
class MedicalDocument:
    id: str
    patient_id: str
    name: str
    notes: str
    uploaded_at: str
    shared_with: set[str] = field(default_factory=set)


@dataclass
class AppointmentSlot:
    id: str
    doctor_id: str
    starts_at: str
    booked: bool = False


@dataclass
class VisitSummary:
    diagnosis: str = ""
    recommendations: str = ""
    prescriptions: str = ""
    referrals: str = ""
    completed_at: str = ""


@dataclass
class Appointment:
    id: str
    patient_id: str
    doctor_id: str
    slot_id: str
    starts_at: str
    share_consent: bool
    summary: VisitSummary = field(default_factory=VisitSummary)


users: dict[str, User] = {
    "patient-1": User(
        id="patient-1",
        email="patient@example.com",
        password="patient123",
        role="patient",
        profile={
            "first_name": "Anna",
            "last_name": "Kowalska",
            "date_of_birth": "1988-04-12",
            "allergies": "Penicylina",
            "chronic_conditions": "Astma",
            "medications": "Budezonid wziewnie",
        },
    ),
    "doctor-1": User(
        id="doctor-1",
        email="doctor@example.com",
        password="doctor123",
        role="doctor",
        profile={
            "first_name": "Jan",
            "last_name": "Nowak",
            "specialization": "Kardiolog",
        },
    ),
}

documents: dict[str, MedicalDocument] = {}
slots: dict[str, AppointmentSlot] = {}
appointments: dict[str, Appointment] = {}
sessions: dict[str, str] = {}


def seed_slots() -> None:
    if slots:
        return
    base = datetime.now().replace(minute=0, second=0, microsecond=0) + timedelta(days=1)
    for idx in range(4):
        slot_id = f"slot-{idx + 1}"
        starts_at = (base + timedelta(days=idx, hours=idx % 2)).strftime("%Y-%m-%d %H:%M")
        slots[slot_id] = AppointmentSlot(id=slot_id, doctor_id="doctor-1", starts_at=starts_at)


seed_slots()


def h(value: Any) -> str:
    return escape(str(value or ""))


def current_user(request: Request) -> User | None:
    sid = request.cookies.get("medbridge_session")
    user_id = sessions.get(sid or "")
    return users.get(user_id or "")


def require_user(request: Request, role: str | None = None) -> User:
    user = current_user(request)
    if not user:
        raise HTTPException(status_code=303, headers={"Location": "/login"})
    if role and user.role != role:
        raise HTTPException(status_code=403, detail="Brak dostępu do tej części aplikacji")
    return user


def page(title: str, user: User | None, body: str) -> HTMLResponse:
    nav = ""
    if user:
        home = "/patient" if user.role == "patient" else "/doctor"
        nav = f"""
        <nav>
          <a href="{home}">Panel</a>
          <a href="/logout">Wyloguj ({h(user.email)})</a>
        </nav>
        """
    html = f"""
    <!doctype html>
    <html lang="pl">
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>{h(title)} - MedBridge</title>
      <style>
        :root {{ font-family: Arial, sans-serif; color: #19324a; background: #f4f8fb; }}
        body {{ margin: 0; }}
        header {{ background: #0f5e9c; color: white; padding: 1rem 2rem; }}
        main {{ max-width: 1100px; margin: 0 auto; padding: 1.5rem; }}
        nav a {{ color: white; margin-right: 1rem; font-weight: bold; }}
        section, form, .card {{ background: white; border-radius: 12px; padding: 1rem; margin: 1rem 0; box-shadow: 0 1px 5px #ccd; }}
        label {{ display: block; margin: .6rem 0; }}
        input, textarea, select {{ width: 100%; box-sizing: border-box; padding: .55rem; border: 1px solid #bdd0df; border-radius: 8px; }}
        textarea {{ min-height: 5rem; }}
        button, .button {{ display: inline-block; background: #0f5e9c; color: white; border: 0; border-radius: 8px; padding: .65rem 1rem; text-decoration: none; cursor: pointer; }}
        .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1rem; }}
        .muted {{ color: #687786; }}
        .ok {{ color: #176b37; font-weight: bold; }}
        .warn {{ color: #9b4c00; font-weight: bold; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ text-align: left; border-bottom: 1px solid #e2e8f0; padding: .5rem; vertical-align: top; }}
      </style>
    </head>
    <body>
      <header><h1>MedBridge</h1>{nav}</header>
      <main>{body}</main>
    </body>
    </html>
    """
    return HTMLResponse(html)


def patient_docs(patient_id: str, doctor_id: str | None = None) -> list[MedicalDocument]:
    docs = [doc for doc in documents.values() if doc.patient_id == patient_id]
    if doctor_id:
        docs = [doc for doc in docs if doctor_id in doc.shared_with]
    return docs


def patient_appointments(patient_id: str) -> list[Appointment]:
    return sorted([a for a in appointments.values() if a.patient_id == patient_id], key=lambda a: a.starts_at)


def doctor_appointments(doctor_id: str) -> list[Appointment]:
    return sorted([a for a in appointments.values() if a.doctor_id == doctor_id], key=lambda a: a.starts_at)


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> Response:
    user = current_user(request)
    if user:
        return RedirectResponse("/patient" if user.role == "patient" else "/doctor", status_code=303)
    return RedirectResponse("/login", status_code=303)


@app.get("/login", response_class=HTMLResponse)
def login_form(request: Request) -> HTMLResponse:
    body = """
    <section>
      <h2>Logowanie</h2>
      <p>Prototyp zawiera przygotowaną bazę użytkowników:</p>
      <ul>
        <li>Pacjent: <strong>patient@example.com</strong> / <strong>patient123</strong></li>
        <li>Lekarz: <strong>doctor@example.com</strong> / <strong>doctor123</strong></li>
      </ul>
      <form method="post" action="/login">
        <label>E-mail <input name="email" type="email" required></label>
        <label>Hasło <input name="password" type="password" required></label>
        <button>Zaloguj</button>
      </form>
    </section>
    """
    return page("Logowanie", None, body)


@app.post("/login")
def login(email: str = Form(...), password: str = Form(...)) -> Response:
    for user in users.values():
        if user.email == email and user.password == password:
            sid = uuid4().hex
            sessions[sid] = user.id
            response = RedirectResponse("/patient" if user.role == "patient" else "/doctor", status_code=303)
            response.set_cookie("medbridge_session", sid, httponly=True, samesite="lax")
            return response
    return HTMLResponse("Nieprawidłowy e-mail lub hasło. <a href='/login'>Spróbuj ponownie</a>", status_code=401)


@app.get("/logout")
def logout(request: Request) -> Response:
    sid = request.cookies.get("medbridge_session")
    if sid:
        sessions.pop(sid, None)
    response = RedirectResponse("/login", status_code=303)
    response.delete_cookie("medbridge_session")
    return response


@app.get("/patient", response_class=HTMLResponse)
def patient_dashboard(request: Request) -> HTMLResponse:
    user = require_user(request, "patient")
    profile = user.profile
    docs_html = "".join(
        f"<tr><td>{h(doc.name)}</td><td>{h(doc.notes)}</td><td>{h(doc.uploaded_at)}</td><td>{', '.join(h(users[d].profile.get('last_name')) for d in doc.shared_with) or 'Brak'}</td></tr>"
        for doc in patient_docs(user.id)
    ) or "<tr><td colspan='4' class='muted'>Brak dokumentów</td></tr>"
    available_options = "".join(
        f"<option value='{h(slot.id)}'>{h(users[slot.doctor_id].profile['first_name'])} {h(users[slot.doctor_id].profile['last_name'])} ({h(users[slot.doctor_id].profile['specialization'])}) - {h(slot.starts_at)}</option>"
        for slot in slots.values() if not slot.booked
    ) or "<option disabled>Brak wolnych terminów</option>"
    visits_html = "".join(render_patient_visit(a) for a in patient_appointments(user.id)) or "<p class='muted'>Brak wizyt.</p>"
    body = f"""
    <div class="grid">
      <section>
        <h2>Profil pacjenta</h2>
        <form method="post" action="/patient/profile">
          <label>Imię <input name="first_name" value="{h(profile.get('first_name'))}" required></label>
          <label>Nazwisko <input name="last_name" value="{h(profile.get('last_name'))}" required></label>
          <label>Data urodzenia <input name="date_of_birth" type="date" value="{h(profile.get('date_of_birth'))}" required></label>
          <label>Alergie <textarea name="allergies">{h(profile.get('allergies'))}</textarea></label>
          <label>Choroby przewlekłe <textarea name="chronic_conditions">{h(profile.get('chronic_conditions'))}</textarea></label>
          <label>Leki przyjmowane na stałe <textarea name="medications">{h(profile.get('medications'))}</textarea></label>
          <button>Zapisz profil</button>
        </form>
      </section>
      <section>
        <h2>Dodaj dokumentację medyczną</h2>
        <form method="post" action="/patient/documents" enctype="multipart/form-data">
          <label>Nazwa dokumentu <input name="name" required placeholder="np. Wyniki morfologii"></label>
          <label>Plik (opcjonalny w prototypie) <input name="file" type="file"></label>
          <label>Opis / najważniejsze informacje <textarea name="notes"></textarea></label>
          <label>Udostępnij lekarzowi
            <select name="doctor_id">
              <option value="">Nie udostępniaj teraz</option>
              {''.join(f'<option value="{h(d.id)}">{h(d.profile["first_name"])} {h(d.profile["last_name"])} - {h(d.profile["specialization"])}</option>' for d in users.values() if d.role == 'doctor')}
            </select>
          </label>
          <button>Dodaj dokument</button>
        </form>
      </section>
    </div>
    <section>
      <h2>Dokumentacja medyczna</h2>
      <table><tr><th>Nazwa</th><th>Opis</th><th>Dodano</th><th>Udostępniono</th></tr>{docs_html}</table>
    </section>
    <section>
      <h2>Umów wizytę</h2>
      <form method="post" action="/patient/appointments">
        <label>Lekarz i termin <select name="slot_id" required>{available_options}</select></label>
        <label><input name="share_consent" type="checkbox" value="yes" required style="width:auto"> Wyrażam zgodę na udostępnienie profilu i dokumentacji wybranemu lekarzowi</label>
        <button>Umów wizytę</button>
      </form>
    </section>
    <section>
      <h2>Historia wizyt i podsumowania</h2>
      {visits_html}
    </section>
    """
    return page("Panel pacjenta", user, body)


def render_patient_visit(appointment: Appointment) -> str:
    doctor = users[appointment.doctor_id]
    summary = appointment.summary
    summary_html = "<p class='warn'>Lekarz nie dodał jeszcze podsumowania.</p>"
    if summary.completed_at:
        summary_html = f"""
        <h4>Podsumowanie wizyty</h4>
        <p><strong>Rozpoznanie:</strong> {h(summary.diagnosis)}</p>
        <p><strong>Zalecenia:</strong> {h(summary.recommendations)}</p>
        <p><strong>Przepisane leki:</strong> {h(summary.prescriptions)}</p>
        <p><strong>Skierowania na badania:</strong> {h(summary.referrals)}</p>
        <p class="muted">Dodano: {h(summary.completed_at)}</p>
        """
    return f"""
    <div class="card">
      <h3>{h(appointment.starts_at)} - dr {h(doctor.profile.get('first_name'))} {h(doctor.profile.get('last_name'))}</h3>
      <p>Zgoda na udostępnienie danych: <span class="ok">{'tak' if appointment.share_consent else 'nie'}</span></p>
      {summary_html}
    </div>
    """


@app.post("/patient/profile")
async def update_patient_profile(request: Request) -> Response:
    user = require_user(request, "patient")
    form = await request.form()
    for key in ["first_name", "last_name", "date_of_birth", "allergies", "chronic_conditions", "medications"]:
        user.profile[key] = str(form.get(key, ""))
    return RedirectResponse("/patient", status_code=303)


@app.post("/patient/documents")
async def add_document(
    request: Request,
    name: str = Form(...),
    notes: str = Form(""),
    doctor_id: str = Form(""),
    file: UploadFile | None = None,
) -> Response:
    user = require_user(request, "patient")
    display_name = name
    if file and file.filename:
        display_name = f"{name} ({file.filename})"
    doc = MedicalDocument(
        id=uuid4().hex,
        patient_id=user.id,
        name=display_name,
        notes=notes,
        uploaded_at=date.today().isoformat(),
    )
    if doctor_id in users and users[doctor_id].role == "doctor":
        doc.shared_with.add(doctor_id)
    documents[doc.id] = doc
    return RedirectResponse("/patient", status_code=303)


@app.post("/patient/appointments")
def book_appointment(request: Request, slot_id: str = Form(...), share_consent: str = Form(...)) -> Response:
    user = require_user(request, "patient")
    slot = slots.get(slot_id)
    if not slot or slot.booked:
        raise HTTPException(status_code=400, detail="Wybrany termin jest niedostępny")
    slot.booked = True
    appointment = Appointment(
        id=uuid4().hex,
        patient_id=user.id,
        doctor_id=slot.doctor_id,
        slot_id=slot.id,
        starts_at=slot.starts_at,
        share_consent=share_consent == "yes",
    )
    appointments[appointment.id] = appointment
    if appointment.share_consent:
        for doc in patient_docs(user.id):
            doc.shared_with.add(slot.doctor_id)
    return RedirectResponse("/patient", status_code=303)


@app.get("/doctor", response_class=HTMLResponse)
def doctor_dashboard(request: Request) -> HTMLResponse:
    user = require_user(request, "doctor")
    profile = user.profile
    slots_html = "".join(
        f"<tr><td>{h(slot.starts_at)}</td><td>{'zarezerwowany' if slot.booked else 'wolny'}</td></tr>"
        for slot in sorted([s for s in slots.values() if s.doctor_id == user.id], key=lambda s: s.starts_at)
    ) or "<tr><td colspan='2'>Brak terminów</td></tr>"
    schedule_html = "".join(render_doctor_appointment(a) for a in doctor_appointments(user.id)) or "<p class='muted'>Brak umówionych wizyt.</p>"
    body = f"""
    <div class="grid">
      <section>
        <h2>Profil lekarza</h2>
        <form method="post" action="/doctor/profile">
          <label>Imię <input name="first_name" value="{h(profile.get('first_name'))}" required></label>
          <label>Nazwisko <input name="last_name" value="{h(profile.get('last_name'))}" required></label>
          <label>Specjalizacja <input name="specialization" value="{h(profile.get('specialization'))}" required></label>
          <button>Zapisz profil</button>
        </form>
      </section>
      <section>
        <h2>Udostępnij termin wizyty</h2>
        <form method="post" action="/doctor/slots">
          <label>Data i godzina <input name="starts_at" type="datetime-local" required></label>
          <button>Dodaj termin</button>
        </form>
      </section>
    </div>
    <section>
      <h2>Dostępne terminy</h2>
      <table><tr><th>Termin</th><th>Status</th></tr>{slots_html}</table>
    </section>
    <section>
      <h2>Harmonogram umówionych wizyt</h2>
      {schedule_html}
    </section>
    """
    return page("Panel lekarza", user, body)


def render_doctor_appointment(appointment: Appointment) -> str:
    patient = users[appointment.patient_id]
    profile = patient.profile if appointment.share_consent else {}
    docs = patient_docs(patient.id, appointment.doctor_id) if appointment.share_consent else []
    docs_html = "".join(f"<li>{h(d.name)} - {h(d.notes)}</li>" for d in docs) or "<li>Brak udostępnionych dokumentów</li>"
    summary = appointment.summary
    return f"""
    <div class="card">
      <h3>{h(appointment.starts_at)} - {h(patient.profile.get('first_name'))} {h(patient.profile.get('last_name'))}</h3>
      <p>Zgoda pacjenta na udostępnienie danych: <strong>{'tak' if appointment.share_consent else 'nie'}</strong></p>
      <div class="grid">
        <div>
          <h4>Dane pacjenta</h4>
          <p><strong>Data urodzenia:</strong> {h(profile.get('date_of_birth', 'Niedostępne'))}</p>
          <p><strong>Alergie:</strong> {h(profile.get('allergies', 'Niedostępne'))}</p>
          <p><strong>Choroby przewlekłe:</strong> {h(profile.get('chronic_conditions', 'Niedostępne'))}</p>
          <p><strong>Leki stałe:</strong> {h(profile.get('medications', 'Niedostępne'))}</p>
          <h4>Dokumentacja</h4><ul>{docs_html}</ul>
        </div>
        <form method="post" action="/doctor/appointments/{h(appointment.id)}/summary">
          <h4>Podsumowanie wizyty</h4>
          <label>Rozpoznanie <textarea name="diagnosis" required>{h(summary.diagnosis)}</textarea></label>
          <label>Zalecenia <textarea name="recommendations" required>{h(summary.recommendations)}</textarea></label>
          <label>Przepisane leki <textarea name="prescriptions">{h(summary.prescriptions)}</textarea></label>
          <label>Skierowania na badania <textarea name="referrals">{h(summary.referrals)}</textarea></label>
          <button>Dodaj / zaktualizuj podsumowanie</button>
        </form>
      </div>
    </div>
    """


@app.post("/doctor/profile")
async def update_doctor_profile(request: Request) -> Response:
    user = require_user(request, "doctor")
    form: FormData = await request.form()
    for key in ["first_name", "last_name", "specialization"]:
        user.profile[key] = str(form.get(key, ""))
    return RedirectResponse("/doctor", status_code=303)


@app.post("/doctor/slots")
def add_slot(request: Request, starts_at: str = Form(...)) -> Response:
    user = require_user(request, "doctor")
    normalized = starts_at.replace("T", " ")
    slot_id = uuid4().hex
    slots[slot_id] = AppointmentSlot(id=slot_id, doctor_id=user.id, starts_at=normalized)
    return RedirectResponse("/doctor", status_code=303)


@app.post("/doctor/appointments/{appointment_id}/summary")
async def add_summary(request: Request, appointment_id: str) -> Response:
    user = require_user(request, "doctor")
    appointment = appointments.get(appointment_id)
    if not appointment or appointment.doctor_id != user.id:
        raise HTTPException(status_code=404, detail="Nie znaleziono wizyty")
    form = await request.form()
    appointment.summary = VisitSummary(
        diagnosis=str(form.get("diagnosis", "")),
        recommendations=str(form.get("recommendations", "")),
        prescriptions=str(form.get("prescriptions", "")),
        referrals=str(form.get("referrals", "")),
        completed_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
    )
    return RedirectResponse("/doctor", status_code=303)


@app.get("/api/me")
def api_me(request: Request) -> dict[str, Any]:
    user = require_user(request)
    return {"id": user.id, "email": user.email, "role": user.role, "profile": user.profile}
