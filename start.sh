#!/usr/bin/env bash
set -e



cd "$(dirname "$0")"


if ! command -v python3 >/dev/null 2>&1; then

    echo "Error: Python 3 is not installed."

    exit 1
fi

if [ ! -f ".venv/bin/python" ]; then

    python3 -m venv .venv

fi

.venv/bin/python -m pip install -r requirements.txt

.venv/bin/python manage.py migrate --noinput

echo "Checking NFL player data..."

if [ "$(.venv/bin/python manage.py shell -c 'from core.models import Player; print(Player.objects.count())' | tail -n 1)" = "0" ]; then
    .venv/bin/python manage.py loaddata nfl_data.json
fi

echo "Starting Stat Lab..."

exec .venv/bin/python manage.py runserver "127.0.0.1:${PORT:-8000}"