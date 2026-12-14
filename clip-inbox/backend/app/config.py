import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent          # backend/
DB_PATH = Path(os.getenv("INBOX_DB") or (BASE_DIR / "data" / "inbox.db"))

# 生产环境请设置：只允许你的站点域名跨域访问
ALLOWED_ORIGINS = [o.strip() for o in os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000",
).split(",") if o.strip()]