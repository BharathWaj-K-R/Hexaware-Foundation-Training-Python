import os
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv


class PropertyUtil:
    BASE_DIR = Path(__file__).resolve().parents[1]
    ENV_PATH = BASE_DIR / ".env"

    @classmethod
    def _load_environment(cls):
        if cls.ENV_PATH.exists():
            load_dotenv(cls.ENV_PATH, override=True)

    @classmethod
    def GetMySQLConfig(cls):
        cls._load_environment()
        return {
            "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
            "port": int(os.getenv("MYSQL_PORT", "3307")),
            "user": os.getenv("MYSQL_USER", "vitalwatch"),
            "password": os.getenv("MYSQL_PASSWORD", ""),
            "database": os.getenv("MYSQL_DATABASE", "VitalWatchDB"),
            "connection_timeout": int(os.getenv("MYSQL_CONNECTION_TIMEOUT", "8")),
            "autocommit": False,
        }

    @classmethod
    def GetMongoConfig(cls):
        cls._load_environment()
        username = os.getenv("MONGO_INITDB_ROOT_USERNAME", "vitalwatch_admin")
        password = os.getenv("MONGO_INITDB_ROOT_PASSWORD", "")
        host = os.getenv("MONGO_HOST", "127.0.0.1")
        port = int(os.getenv("MONGO_PORT", "27018"))
        database = os.getenv("MONGO_DATABASE", "VitalWatchMongo")
        uri = os.getenv("MONGO_URI", "").strip()
        if not uri:
            uri = (f"mongodb://{quote_plus(username)}:{quote_plus(password)}"
                   f"@{host}:{port}/?authSource=admin")
        return {
            "uri": uri,
            "database": database,
            "server_selection_timeout_ms": int(
                os.getenv("MONGO_SERVER_SELECTION_TIMEOUT_MS", "5000")
            ),
        }

    @classmethod
    def GetEWSConfig(cls):
        cls._load_environment()
        return {
            "heart_rate_low": float(os.getenv("EWS_HEART_RATE_LOW", "50")),
            "heart_rate_high": float(os.getenv("EWS_HEART_RATE_HIGH", "110")),
            "heart_rate_critical_low": float(os.getenv("EWS_HEART_RATE_CRITICAL_LOW", "40")),
            "heart_rate_critical_high": float(os.getenv("EWS_HEART_RATE_CRITICAL_HIGH", "130")),
            "spo2_low": float(os.getenv("EWS_SPO2_LOW", "94")),
            "spo2_critical_low": float(os.getenv("EWS_SPO2_CRITICAL_LOW", "90")),
            "temperature_low": float(os.getenv("EWS_TEMPERATURE_LOW", "36.0")),
            "temperature_high": float(os.getenv("EWS_TEMPERATURE_HIGH", "37.9")),
            "temperature_critical_low": float(os.getenv("EWS_TEMPERATURE_CRITICAL_LOW", "35.0")),
            "temperature_critical_high": float(os.getenv("EWS_TEMPERATURE_CRITICAL_HIGH", "39.0")),
            "alert_threshold_score": int(os.getenv("EWS_ALERT_THRESHOLD", "2")),
        }

    @classmethod
    def GetSimulationConfig(cls):
        cls._load_environment()
        return {
            "patients": int(os.getenv("SIMULATION_PATIENTS", "300")),
            "workers": int(os.getenv("SIMULATION_WORKERS", "6")),
            "queue_size": int(os.getenv("SIMULATION_QUEUE_SIZE", "3000")),
            "disconnect_timeout_seconds": int(os.getenv("DISCONNECT_TIMEOUT_SECONDS", "300")),
        }
