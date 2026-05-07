# MedBridge

A small end-to-end FastAPI prototype for patient-controlled medical documentation and doctor visit summaries.

## Run locally

```bash
pip install -r requirements.txt
uvicorn medbridge.app:app --reload
```

Open <http://127.0.0.1:8000>.

## Demo accounts

- Patient: `patient@example.com` / `patient123`
- Doctor: `doctor@example.com` / `doctor123`

## Prototype flow

1. Patient logs in, edits medical profile, adds documentation, books a doctor slot, and grants sharing consent.
2. Doctor logs in, edits profile/available slots, sees the booked schedule, previews shared patient profile and documents, and adds visit summary.
3. Patient logs back in and sees completed visit recommendations in visit history.

Data is stored in memory for local demonstration only.
