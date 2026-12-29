import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')

FRONTEND_DIR = BASE_DIR / 'frontend'
TEMPLATE_DIR = FRONTEND_DIR / 'templates'
STATIC_DIR = FRONTEND_DIR / 'static'


class Config:
    SECRET_KEY = os.getenv(
        'FLASK_SECRET_KEY',
        'replace-this-development-secret-key'
    )

    DATABASE_URL = os.getenv('DATABASE_URL')

    DB_POOL_SIZE = 5


LIMITS = {
    'latency_ms': 150.0,
    'jitter_ms': 30.0,
    'packet_loss': 3.0,
    'dns_ms': 250.0,
}