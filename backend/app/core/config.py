import os
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[2] 
BASE_DIR = Path(__file__).resolve().parents[3]    

load_dotenv(BACKEND_DIR / ".env")
load_dotenv(BASE_DIR / ".env")


class Settings:
    PROJECT_NAME: str = "VetCare - Gestión de Citas API"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    def validate(self) -> None:
        if not self.DATABASE_URL:
            raise RuntimeError(
                "Falta la variable de entorno DATABASE_URL. "
                "Verifica tu archivo backend/.env o las variables de entorno."
            )


settings = Settings()
settings.validate()