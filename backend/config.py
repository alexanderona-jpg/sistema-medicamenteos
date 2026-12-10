"""Configuración del backend, leída de variables de entorno o del archivo .env."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Valores configurables de la API."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Cadena de conexión a PostgreSQL (driver psycopg 3).
    database_url: str = (
        "postgresql+psycopg://health_app:health_app@localhost:5432/health_tracker"
    )

    # Base de datos exclusiva para las pruebas automáticas de la API.
    test_database_url: str = (
        "postgresql+psycopg://health_app:health_app@localhost:5432/health_tracker_test"
    )

    # Orígenes permitidos para CORS (el frontend web de Flet, por ejemplo).
    cors_origins: list[str] = ["*"]

    # Clave que firma los tokens. Esta es solo para desarrollo: la real va en .env.
    secret_key: str = "clave-de-desarrollo-cambiar-en-el-archivo-env"
    token_minutes: int = 720  # lo que dura una sesión
    max_failed_attempts: int = 5  # fallos antes de bloquear la cuenta
    lock_minutes: int = 15


settings = Settings()
