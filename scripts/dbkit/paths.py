"""Where the database lives inside the skill."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DATA = ROOT / "data"
SITES = DATA / "sites"
MEASUREMENTS = DATA / "measurements"
SOURCES = DATA / "sources"
SCHEMA = DATA / "schema"
REPORTS = DATA / "reports"
CACHE = DATA / ".cache"          # downloaded packages, never committed
BUILD = DATA / "build"           # the SQLite file, rebuilt on demand, never committed
DB_FILE = BUILD / "design.sqlite"
TAXONOMY = DATA / "taxonomy.json"
SECTOR_RULES = DATA / "sectors.json"
