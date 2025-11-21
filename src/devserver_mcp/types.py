from collections.abc import Awaitable, Callable
from enum import Enum

from pydantic import BaseModel


class ExperimentalFeature(str, Enum):
    PLAYWRIGHT = "playwright"


class ExperimentalConfig(BaseModel):
    playwright: bool = False

    def get_enabled_features(self) -> list[ExperimentalFeature]:
        enabled = []
        if self.playwright:
            enabled.append(ExperimentalFeature.PLAYWRIGHT)
        return enabled


class ServerConfig(BaseModel):
    command: str
    working_dir: str = "."
    port: int
    prefix_logs: bool = True
    autostart: bool = False


class Config(BaseModel):
    servers: dict[str, ServerConfig]
    experimental: ExperimentalConfig | None = None


LogCallback = Callable[[str, str, str], None] | Callable[[str, str, str], Awaitable[None]]
