from collections.abc import Awaitable, Callable
from typing import Optional

from pydantic import BaseModel, Field


class ServerConfig(BaseModel):
    command: str
    working_dir: str = "."
    port: int
    prefix_logs: bool = True
    autostart: bool = False


class ExperimentalConfig(BaseModel):
    playwright: bool = Field(default=False)


class Config(BaseModel):
    servers: dict[str, ServerConfig]
    experimental: Optional[ExperimentalConfig] = None


LogCallback = Callable[[str, str, str], None] | Callable[[str, str, str], Awaitable[None]]
