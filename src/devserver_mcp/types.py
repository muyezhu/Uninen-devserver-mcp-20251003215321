from __future__ import annotations

from collections.abc import Awaitable, Callable
from enum import Enum

from pydantic import BaseModel, Field


class ServerConfig(BaseModel):
    command: str
    working_dir: str = "."
    port: int
    prefix_logs: bool = True
    autostart: bool = False


class ExperimentalFeature(str, Enum):
    PLAYWRIGHT = "playwright"


class ExperimentalConfig(BaseModel):
    playwright: bool = False

    def enabled_features(self) -> set[ExperimentalFeature]:
        features: set[ExperimentalFeature] = set()
        if self.playwright:
            features.add(ExperimentalFeature.PLAYWRIGHT)
        return features


class Config(BaseModel):
    servers: dict[str, ServerConfig]
    experimental: ExperimentalConfig = Field(default_factory=ExperimentalConfig)


LogCallback = Callable[[str, str, str], None] | Callable[[str, str, str], Awaitable[None]]
