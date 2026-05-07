#!/usr/bin/env bash
set -euo pipefail

fail() {
  echo "ERROR: $*" >&2
  exit 1
}

assert_file() {
  local file="$1"
  [[ -s "$file" ]] || fail "Expected non-empty file: $file"
}

assert_contains() {
  local file="$1"
  local pattern="$2"
  if ! grep -Eiq -- "$pattern" "$file"; then
    fail "Expected '$file' to contain pattern: $pattern"
  fi
}

assert_file README.md
assert_file docs/presentation-agenda.md
assert_file docs/goose-orchestration.md
assert_file docs/presentation-checklist.md

# Agenda must cover all required presentation areas.
assert_contains docs/presentation-agenda.md "Skład zespołu"
assert_contains docs/presentation-agenda.md "Proces i metodologia"
assert_contains docs/presentation-agenda.md "Stack techniczny i narzędzia"
assert_contains docs/presentation-agenda.md "Rezultat"
assert_contains docs/presentation-agenda.md "Jakość i wiarygodność"
assert_contains docs/presentation-agenda.md "Ekonomia procesu"
assert_contains docs/presentation-agenda.md "Wnioski i refleksje"

# Required process topics for AI-driven hackathon presentations.
assert_contains docs/presentation-agenda.md "SDLC"
assert_contains docs/presentation-agenda.md "Human-in-the-loop|human-in-the-loop"
assert_contains docs/presentation-agenda.md "handoff"
assert_contains docs/presentation-agenda.md "top-down"
assert_contains docs/presentation-agenda.md "multi-agent|single-agent"
assert_contains docs/presentation-agenda.md "MCP"
assert_contains docs/presentation-agenda.md "token"
assert_contains docs/presentation-agenda.md "Security|security"

# Goose orchestration documentation must describe autonomous delivery mechanics.
assert_contains docs/goose-orchestration.md "Goose"
assert_contains docs/goose-orchestration.md "Autonomiczne działania"
assert_contains docs/goose-orchestration.md "Punkty kontrolne"
assert_contains docs/goose-orchestration.md "Handoff"
assert_contains docs/goose-orchestration.md "Zarządzanie kontekstem"
assert_contains docs/goose-orchestration.md "Granice autonomii"

# Checklist must be actionable.
assert_contains docs/presentation-checklist.md "\[ \]"
assert_contains docs/presentation-checklist.md "Demo"
assert_contains docs/presentation-checklist.md "Ekonomia"
assert_contains docs/presentation-checklist.md "gotowość procesu"

echo "All hackathon presentation artifacts are valid."
