"""Entry point. Vercel imports `app`; on your own computer, run: python app.py"""

import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

from afterglow import create_app

load_dotenv(Path(__file__).with_name(".env"))


def setting(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise SystemExit(f"Setting {name} is missing. See .env.example.")
    return value


# Cloud servers run on UTC, where "today" starts hours early or late for the user.
zone = ZoneInfo(setting("APP_TIMEZONE"))

# Vercel fills in its own address, so ALLOWED_HOSTS is needed only for other domains.
hosts = os.environ.get("ALLOWED_HOSTS") or os.environ.get("VERCEL_PROJECT_PRODUCTION_URL") or "localhost,127.0.0.1"

app = create_app(
    setting("DATABASE_URL"),
    [host.strip() for host in hosts.split(",") if host.strip()],
    setting("APP_PASSWORD"),
    today=lambda: datetime.now(zone).date(),
)

if __name__ == "__main__":
    # Debug mode stays off: it can let other devices run code on this computer.
    app.run(host="127.0.0.1", port=5000, debug=False)
