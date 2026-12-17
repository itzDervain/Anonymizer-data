from dataclasses import dataclass, field
from pathlib import Path
from platformdirs import user_data_dir

APP_NAME = "DataAnonymizer"
APP_AUTHOR = "DataAnonymizer"

@dataclass(frozen=True)
class Settings:
    app_name: str = APP_NAME
    base_dir: Path = field(
        default_factory=lambda: Path(
            user_data_dir(APP_NAME, APP_AUTHOR)
        )
    )
    supported_formats: tuple = (
        "dataframe",
        "csv",
        "xlsx",
        "xls",
        "json",
    )

    default_encoding: str = "utf-8"
    token_prefix: str = "PSEUDO"
    token_length: int = 12
    encryption_algorithm: str = "AES-256-GCM"
    encryption_key_size: int = 32
    session_id_length: int = 32
    auto_create_directories: bool = True
    max_file_size_mb: int = 100

    @property
    def sessions_dir(self) -> Path:
        return self.base_dir / "sessions"

    @property
    def keys_dir(self) -> Path:
        return self.base_dir / "keys"

    @property
    def temporary_dir(self) -> Path:
        return self.base_dir / "temporary"

    def initialize(self) -> None:
        if self.auto_create_directories:
            self.sessions_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            self.keys_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            self.temporary_dir.mkdir(
                parents=True,
                exist_ok=True
            )

settings = Settings()