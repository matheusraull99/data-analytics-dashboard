"""Configuracoes centrais do projeto via pydantic-settings."""

from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Parametros configuraveis (sobrescreviveis por variaveis de ambiente)."""

    model_config = SettingsConfigDict(env_prefix="ANALYTICS_", env_file=".env")

    data_dir: Path = PROJECT_ROOT / "data"
    output_dir: Path = PROJECT_ROOT / "output"
    csv_filename: str = "sales.csv"
    n_rows: int = 2000
    seed: int = 42
    start_date: str = "2024-01-01"
    end_date: str = "2024-12-31"

    @property
    def csv_path(self) -> Path:
        """Caminho completo do CSV de vendas."""
        return self.data_dir / self.csv_filename

    def ensure_dirs(self) -> None:
        """Garante a existencia dos diretorios de dados e saida."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)


settings = Settings()
