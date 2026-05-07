# Autonomiczna orkiestracja pracy z Goose

Ten dokument opisuje rekomendowany sposób prowadzenia zadania przez Goose w repozytorium hackathonowym. Może służyć jako część prezentacji procesu AI-driven oraz jako notatka operacyjna dla zespołu.

## Cel orkiestracji

Celem jest przełożenie wymagań na działające, zwalidowane artefakty w repozytorium przy minimalnej liczbie ręcznych interwencji, ale z jasnymi punktami kontroli jakości.

## Wejścia procesu

- Plik wymagań lub opis zadania.
- Dodatkowy payload z metadanymi, np. branch, komenda testowa i kryteria akceptacji.
- Aktualny stan repozytorium.
- Ograniczenia projektu: brak nieuzasadnionych zależności, praca tylko w workspace, walidacja przed zakończeniem.

## Etapy SDLC obsługiwane przez Goose

| Etap | Automatyzacja | Artefakt wyjściowy |
| --- | --- | --- |
| Analiza wymagań | Goose czyta wymagania i payload | lista wymagań oraz założeń |
| Inspekcja repozytorium | Goose analizuje strukturę i narzędzia | plan zmian dopasowany do projektu |
| Planowanie | Goose mapuje wymagania na pliki i testy | krótki plan implementacji |
| Implementacja | Goose tworzy lub edytuje pliki | dokumenty, skrypty, konfiguracja |
| Testowanie | Goose uruchamia wskazaną komendę | wynik walidacji |
| Raportowanie | Goose podsumowuje zmiany | finalny raport z testami i ryzykami |

## Human-in-the-loop vs autonomia

### Autonomiczne działania

- Odczyt wymagań i payloadu.
- Inspekcja repozytorium.
- Dobór minimalnej struktury plików.
- Tworzenie artefaktów dokumentacyjnych.
- Dodanie skryptu walidacyjnego.
- Uruchomienie testów i naprawa wykrytych problemów.

### Punkty kontrolne człowieka

- Akceptacja finalnej narracji prezentacji.
- Uzupełnienie danych zespołu, kosztów i statystyk tokenów.
- Weryfikacja, czy opis procesu odpowiada faktycznemu przebiegowi hackathonu.
- Decyzja, które elementy agendy zostaną pokazane publicznie.

## Handoff między etapami

Goose przekazuje kontekst przez trwałe artefakty w repozytorium:

- `docs/presentation-agenda.md` — narracja i pytania do wystąpienia.
- `docs/goose-orchestration.md` — dokumentacja procesu autonomicznego.
- `docs/presentation-checklist.md` — lista kontrolna do użycia przed prezentacją.
- `scripts/validate_artifacts.sh` — wykonywalny test akceptacyjny.

Dzięki temu kolejny agent lub członek zespołu nie musi rekonstruować decyzji wyłącznie z historii rozmowy.

## Zarządzanie kontekstem i pamięcią

- **Kontekst krótkoterminowy**: bieżące wymagania, payload, wyniki poleceń i plan pracy.
- **Pamięć trwała**: dokumenty zapisane w repozytorium oraz skrypt walidacyjny.
- **Źródła prawdy**: pliki w repozytorium mają pierwszeństwo przed założeniami modelu.
- **Ograniczanie halucynacji**: każda istotna sekcja jest walidowana przez test tekstowy sprawdzający obecność kluczowych tematów.

## Strategia jakości

- Walidacja struktury dokumentów.
- Sprawdzenie obecności siedmiu głównych sekcji agendy.
- Sprawdzenie obecności tematów: SDLC, human-in-the-loop, handoff, stack, demo, jakość, ekonomia i wnioski.
- Wymuszenie braku pustych artefaktów.
- Raportowanie błędów w sposób czytelny dla człowieka i CI.

## Granice autonomii

Goose może przygotować strukturę, treść bazową i walidację, ale nie powinien zgadywać danych specyficznych dla zespołu, takich jak:

- liczba uczestników,
- realny koszt API,
- rzeczywiste zużycie tokenów,
- faktyczne subskrypcje,
- szczegóły demo, których nie ma w wymaganiach.

Takie pola pozostają oznaczone jako `Do uzupełnienia`.
