# Hackathon AI-driven — artefakty prezentacji

Repozytorium zawiera gotowe artefakty pomagające przygotować prezentację rezultatu hackathonu AI-driven oraz udokumentować sposób autonomicznej orkiestracji pracy z agentem Goose.

## Zawartość

- [`docs/presentation-agenda.md`](docs/presentation-agenda.md) — uporządkowana agenda prezentacji z pytaniami kontrolnymi dla zespołu.
- [`docs/goose-orchestration.md`](docs/goose-orchestration.md) — opis autonomicznego przepływu pracy Goose: wejścia, etapy, punkty kontroli i handoff artefaktów.
- [`docs/presentation-checklist.md`](docs/presentation-checklist.md) — praktyczna checklista przed wystąpieniem przed jury lub uczestnikami.
- [`scripts/validate_artifacts.sh`](scripts/validate_artifacts.sh) — test walidujący obecność wymaganych artefaktów i sekcji.

## Jak używać

1. Uzupełnij pola oznaczone jako `Do uzupełnienia` danymi swojego zespołu i projektu.
2. Wybierz z agendy wątki, które najlepiej pokazują wartość eksperymentu i najważniejsze „aha moments”.
3. Przejdź przez checklistę, aby upewnić się, że prezentacja obejmuje zarówno produkt, jak i proces pracy z AI.
4. Uruchom walidację artefaktów:

```bash
bash scripts/validate_artifacts.sh
```

## Założenie

Agenda jest traktowana jako elastyczna lista kontrolna, a nie obowiązkowy scenariusz slajd po slajdzie. Celem jest pokazanie dojrzałości procesu: autonomii agentów, kontroli człowieka, jakości, kosztów i wniosków z eksperymentu.
