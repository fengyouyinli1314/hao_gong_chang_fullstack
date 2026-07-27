from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    app_name: str = "Warehouse Simulation API"
    app_version: str = "0.1.0"
    cors_origins: list[str] = field(default_factory=lambda: ["http://localhost:5173"])


settings = Settings()
