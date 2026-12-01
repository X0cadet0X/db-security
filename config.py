import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Путь к базе данных.
# Можно переопределить переменной окружения DEMO_DB.
DB_PATH = Path(os.getenv("DEMO_DB", str(BASE_DIR / "demo.db")))

# Папка с SQL-скриптами.
SQL_DIR = BASE_DIR / "sql"

# Папка для логов/выводов демо.
OUTPUT_DIR = BASE_DIR / "output"

# Создаём папку output, если её ещё нет.
OUTPUT_DIR.mkdir(exist_ok=True)