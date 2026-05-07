# Agenda prezentacji rezultatu hackathonu AI-driven

Ta agenda pomaga uporządkować narrację tak, aby odbiorcy — jury i pozostali uczestnicy — wynieśli z prezentacji konkretną wiedzę, a nie tylko wrażenie „fajnego dema”.

Pytania obejmują zarówno produkt, jak i proces. W hackathonach AI-driven sposób pracy z agentami, decyzje architektoniczne, zarządzanie kosztem i granice autonomii modeli bywają równie wartościowe jak finalny artefakt.

> Nie trzeba odpowiadać na wszystkie punkty. Wybierzcie te wątki, które najlepiej oddają charakter projektu i największe „aha moments”.

## 1. Skład zespołu

- Liczba uczestników: **Do uzupełnienia**.
- Role w zespole: **Do uzupełnienia**.
- Seniority i doświadczenie: **Do uzupełnienia**.
- Podział odpowiedzialności między ludzi i agentów AI: **Do uzupełnienia**.

## 2. Proces i metodologia

- Które etapy SDLC zostały zautomatyzowane?
  - analiza wymagań,
  - planowanie,
  - implementacja,
  - testowanie,
  - dokumentacja,
  - walidacja końcowa.
- Human-in-the-loop vs full autonomy — gdzie były punkty kontrolne?
- Jak wyglądał handoff między etapami lub agentami?
  - przekazywany kontekst,
  - artefakty,
  - pamięć lub notatki,
  - decyzje i ograniczenia.
- Podejście do planowania: top-down (`spec → kod`) czy iteracyjne?
- Jak szybko zespół reagował na błędy, halucynacje lub niepełne założenia modeli?

## 3. Stack techniczny i narzędzia

- IDE i środowisko pracy: **Do uzupełnienia**.
- Modele LLM: **Do uzupełnienia**.
- Frameworki agentowe lub narzędzia: Goose, Claude Code, Cursor, LangGraph, CrewAI lub inne użyte w projekcie.
- Architektura multi-agent vs single-agent — dlaczego wybrano takie podejście?
- MCP serwery, integracje i tool use:
  - repozytorium kodu,
  - terminal,
  - analiza plików,
  - testy,
  - systemy zewnętrzne.
- Zarządzanie kontekstem i pamięcią agentów:
  - co było utrzymywane w promptach,
  - co było utrwalone w plikach,
  - co było odtwarzane z wyników testów lub logów.

## 4. Rezultat — projekt

- Demo działającego rozwiązania: **Do uzupełnienia**.
- Architektura wytworzonego systemu: **Do uzupełnienia**.
- Najważniejsze funkcjonalności dostarczone podczas hackathonu: **Do uzupełnienia**.
- Co powstało w pełni przez AI?
- Co wymagało ręcznej interwencji?
- Jakie kompromisy podjęto ze względu na ograniczony czas?

## 5. Jakość i wiarygodność

- Jak weryfikowano poprawność generowanego kodu?
- Strategia testowania:
  - unit,
  - integration,
  - end-to-end,
  - testy manualne demo.
- Kto pisał testy: człowiek, agent AI czy wspólnie?
- Największe halucynacje lub błędy agentów i sposób ich wykrycia.
- Security i code review:
  - ręczne,
  - zautomatyzowane,
  - wspierane przez AI.
- Jakie kryteria musiały być spełnione, aby uznać artefakt za gotowy?

## 6. Ekonomia procesu

- Koszt całkowity: **Do uzupełnienia**.
- Zużycie tokenów:
  - input: **Do uzupełnienia**,
  - output: **Do uzupełnienia**.
- Wykorzystane subskrypcje i API:
  - Claude Max,
  - ChatGPT,
  - Cursor Pro,
  - inne: **Do uzupełnienia**.
- Koszt per feature: **Do uzupełnienia**.
- Koszt per linia kodu lub per artefakt: **Do uzupełnienia**.
- Które działania były najbardziej kosztowne i dlaczego?

## 7. Wnioski i refleksje

- Co zadziałało zaskakująco dobrze?
- Co było największym bottleneckiem — technicznym lub organizacyjnym?
- Czego zespół nauczył się o pracy z agentami?
- Co zrobilibyście inaczej następnym razem?
- Czy ten proces jest gotowy na produkcję lub klienta?
- Jeżeli nie jest gotowy, czego mu brakuje?
- Jakie praktyki warto powtórzyć w kolejnym projekcie?

## Sugerowana narracja prezentacji

1. **Problem i kontekst** — dlaczego projekt był wart realizacji.
2. **Eksperyment z autonomią** — jaką część pracy powierzono agentom.
3. **Demo** — pokaz działającego rezultatu.
4. **Dowody jakości** — testy, review, walidacja i ograniczenia.
5. **Koszt i efektywność** — ile kosztowało dojście do efektu.
6. **Wnioski** — co zadziałało, co nie i co dalej.
