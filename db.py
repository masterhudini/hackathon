import os
import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime

DB_PATH = os.environ.get("HACKATHON_DB", os.path.join(os.path.dirname(__file__), "data", "hackathon.db"))

AGENDA = [
    (1, "Skład zespołu", [
        "Liczba uczestników",
        "Role w zespole",
        "Seniority/doświadczenie",
    ]),
    (2, "Proces i metodologia", [
        "Które etapy SDLC zostały zautomatyzowane",
        "Human-in-the-loop vs full autonomy - gdzie są punkty kontrolne?",
        "Jak wyglądał handoff między etapami/agentami (kontekst, artefakty, pamięć)",
        "Podejście do planowania - top-down (spec → kod) czy iteracyjne?",
    ]),
    (3, "Stack techniczny i narzędzia", [
        "IDE, modele LLM, frameworki agentowe (np. Claude Code, Cursor, LangGraph, CrewAI)",
        "Architektura multi-agent vs single-agent - dlaczego taki wybór?",
        "MCP serwery / integracje / tool use",
        "Zarządzanie kontekstem i pamięcią agentów",
    ]),
    (4, "Rezultat - projekt", [
        "Demo działającego rozwiązania",
        "Architektura wytworzonego systemu",
        "Co powstało w pełni przez AI, a co wymagało ręcznej interwencji",
    ]),
    (5, "Jakość i wiarygodność", [
        "Jak weryfikowaliście poprawność generowanego kodu?",
        "Strategia testowania (unit/integration/e2e) - kto je pisał?",
        "Największe halucynacje/błędy agentów i jak je wyłapaliście",
        "Security i code review - ręczny czy zautomatyzowany?",
    ]),
    (6, "Ekonomia procesu", [
        "Koszt całkowity, zużycie tokenów (input/output split)",
        "Wykorzystane subskrypcje/API (Claude Max, ChatGPT, Cursor Pro, etc.)",
        "Koszt per feature / per linia kodu",
    ]),
    (7, "Wnioski i refleksje", [
        "Co zadziałało zaskakująco dobrze?",
        "Co było największym bottleneckiem (nie zawsze technicznym)?",
        "Czego nauczyliście się o pracy z agentami?",
        "Co zrobilibyście inaczej następnym razem?",
        "Czy ten proces jest gotowy na produkcję/klienta? Jeżeli nie, to czego mu brakuje?",
    ]),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS sections (
  id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  position INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS questions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  section_id INTEGER NOT NULL REFERENCES sections(id),
  text TEXT NOT NULL,
  answer TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL DEFAULT 'todo',
  position INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS artifacts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  type TEXT NOT NULL,
  owner TEXT NOT NULL DEFAULT '',
  url TEXT NOT NULL DEFAULT '',
  notes TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS costs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  label TEXT NOT NULL,
  provider TEXT NOT NULL DEFAULT '',
  input_tokens INTEGER NOT NULL DEFAULT 0,
  output_tokens INTEGER NOT NULL DEFAULT 0,
  amount REAL NOT NULL DEFAULT 0,
  currency TEXT NOT NULL DEFAULT 'USD'
);
CREATE TABLE IF NOT EXISTS quality_checks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'planned',
  evidence TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS insights (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  kind TEXT NOT NULL,
  text TEXT NOT NULL,
  impact TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS demo_steps (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  position INTEGER NOT NULL,
  title TEXT NOT NULL,
  speaker TEXT NOT NULL DEFAULT '',
  script TEXT NOT NULL DEFAULT '',
  duration_seconds INTEGER NOT NULL DEFAULT 60
);
"""

@contextmanager
def connect(path=None):
    db_path = path or DB_PATH
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db(path=None, seed=True):
    with connect(path) as conn:
        conn.executescript(SCHEMA)
        if seed:
            seed_db(conn)

def seed_db(conn):
    count = conn.execute("SELECT COUNT(*) FROM sections").fetchone()[0]
    if count:
        return
    for section_id, title, questions in AGENDA:
        conn.execute("INSERT INTO sections(id,title,position) VALUES(?,?,?)", (section_id, title, section_id))
        for idx, question in enumerate(questions, start=1):
            conn.execute(
                "INSERT INTO questions(section_id,text,answer,status,position) VALUES(?,?,?,?,?)",
                (section_id, question, "", "todo", idx),
            )
    now = datetime.now(UTC).isoformat()
    conn.executemany(
        "INSERT INTO artifacts(title,type,owner,url,notes,created_at) VALUES(?,?,?,?,?,?)",
        [
            ("Mapa architektury", "diagram", "Tech Lead", "", "Uzupełnić przed demo", now),
            ("Log decyzji agentów", "process", "PM", "", "Najważniejsze handoffy i punkty kontroli", now),
        ],
    )
    conn.executemany(
        "INSERT INTO costs(label,provider,input_tokens,output_tokens,amount,currency) VALUES(?,?,?,?,?,?)",
        [
            ("Prototyp backendu", "LLM API", 120000, 36000, 8.40, "USD"),
            ("Iteracje UI", "Cursor Pro", 80000, 22000, 0.00, "USD"),
        ],
    )
    conn.executemany(
        "INSERT INTO quality_checks(name,category,status,evidence) VALUES(?,?,?,?)",
        [
            ("Testy API", "integration", "passed", "python -m unittest"),
            ("Review bezpieczeństwa", "security", "planned", "Sprawdzić auth, sekrety i walidację wejścia"),
        ],
    )
    conn.executemany(
        "INSERT INTO insights(kind,text,impact) VALUES(?,?,?)",
        [
            ("worked", "Checklistowa agenda skróciła przygotowanie narracji.", "high"),
            ("bottleneck", "Najwięcej czasu zajęło precyzowanie wymagań i akceptacji.", "medium"),
        ],
    )
    conn.executemany(
        "INSERT INTO demo_steps(position,title,speaker,script,duration_seconds) VALUES(?,?,?,?,?)",
        [
            (1, "Problem i cel", "PM", "Wyjaśnij, dlaczego prezentacja procesu jest równie ważna jak demo.", 60),
            (2, "Live walkthrough", "Developer", "Pokaż agendę, koszty, jakość i demo script w aplikacji.", 180),
            (3, "Wnioski", "Team", "Zakończ trzema aha moments i decyzją: co dalej.", 90),
        ],
    )
