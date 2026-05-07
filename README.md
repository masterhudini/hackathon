# Hackathon Presentation Studio

Aplikacja webowa pomagająca zespołowi hackathonowemu przygotować prezentację rezultatu. Obejmuje agendę, odpowiedzi na pytania jury, artefakty procesu, koszty/tokeny, jakość, wnioski i demo script.

## Funkcje

- Seedowana agenda 7 obszarów z wymaganej specyfikacji.
- Edycja odpowiedzi i statusów pytań.
- CRUD przez API dla artefaktów, kosztów, kontroli jakości, wniosków i kroków demo.
- Dashboard postępu, kosztu i tokenów.
- Persystencja SQLite w katalogu `data/`.
- Lokalny Docker Compose.
- Testy API i walidacja artefaktów.

## Uruchomienie lokalne

```bash
python app.py
# otwórz http://localhost:8000
```

Baza SQLite zostanie utworzona automatycznie w `data/hackathon.db` i wypełniona danymi demo.

## Uruchomienie w Dockerze

```bash
docker compose up --build
# http://localhost:8000
```

Dane są przechowywane w wolumenie `hackathon-data`.

## API

- `GET /api/health`
- `GET /api/summary`
- `GET /api/sections`
- `PUT /api/answers/{id}` z JSON `{ "answer": "...", "status": "answered" }`
- `GET|POST /api/artifacts`
- `GET|POST /api/costs`
- `GET|POST /api/quality`
- `GET|POST /api/insights`
- `GET|POST /api/demo-script`
- `DELETE /api/{collection}/{id}` dla kolekcji CRUD

## Testy

```bash
bash scripts/validate_artifacts.sh
```

## Założenia

Projekt jest celowo lekki: backend opiera się na standardowej bibliotece Pythona, bez zewnętrznych zależności. Dzięki temu aplikację można łatwo uruchomić lokalnie i w kontenerze.
