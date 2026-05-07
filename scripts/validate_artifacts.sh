#!/usr/bin/env bash
set -euo pipefail
python -m unittest discover -s tests -v
python - <<'PY'
from db import init_db
init_db('/tmp/hackathon_validate.db')
print('database initialization ok')
PY
test -f README.md
test -f Dockerfile
test -f docker-compose.yml
test -f public/index.html
echo 'artifact validation ok'
