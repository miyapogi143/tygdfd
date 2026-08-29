import os
import shutil
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "inventory_system.settings")
os.environ["DJANGO_USE_TMP_DB"] = "1"

# /tmp is the only writable path on Vercel, and it is wiped on every cold
# start. We copy the db.sqlite3 committed to the repo (built + migrated
# locally, see README) into /tmp so the app boots with schema + any seed
# data every time the function cold-starts.
# IMPORTANT: any writes made while the function stays "warm" WILL be lost
# on the next cold start / redeploy. This is a hard limitation of running
# SQLite on serverless -- see README for persistent-DB alternatives.
COMMITTED_DB = BASE_DIR / "db.sqlite3"
RUNTIME_DB = Path("/tmp/db.sqlite3")

if not RUNTIME_DB.exists() and COMMITTED_DB.exists():
    shutil.copy(COMMITTED_DB, RUNTIME_DB)

from django.core.wsgi import get_wsgi_application  # noqa: E402

app = get_wsgi_application()
