# MedBridge

Działający prototyp end-to-end dla pacjenta i lekarza zbudowany w FastAPI oraz prostym UI renderowanym po stronie serwera.

## Uruchomienie lokalne

```bash
pip install -r requirements.txt
uvicorn medbridge.app:app --reload
```

Następnie otwórz <http://127.0.0.1:8000>.

## Konta demonstracyjne

- Pacjent: `patient@example.com` / `patient123`
- Lekarz: `doctor@example.com` / `doctor123`

## Ścieżka demo

1. Zaloguj się jako lekarz, edytuj profil i dodaj dostępny termin.
2. Zaloguj się jako pacjent, edytuj profil, dodaj dokumentację i umów wizytę z zaznaczoną zgodą na udostępnienie danych.
3. Zaloguj się ponownie jako lekarz, sprawdź harmonogram, dane pacjenta oraz dokumenty, a następnie dodaj podsumowanie wizyty.
4. Zaloguj się jako pacjent, aby zobaczyć historię wizyt i pełne podsumowanie.

## Ograniczenia prototypu

Dane przechowywane są w pamięci procesu. Aplikacja nie implementuje rejestracji, płatności, wysyłki e-mail ani wymogów produkcyjnej zgodności regulacyjnej.
