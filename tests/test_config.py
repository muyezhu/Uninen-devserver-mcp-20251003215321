import os
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest
import yaml

from devserver_mcp.config import load_config, resolve_config_path
from devserver_mcp.types import (
    Config,
    ServerConfig,
    ExperimentalConfig,
    ExperimentalFeature
)


def test_load_config_success():
    config_data = {
        "servers": {
            "backend": {
                "command": "python manage.py runserver",
                "working_dir": ".",
                "port": 8000,
            }
        }
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
        yaml.dump(config_data, f)
        f.flush()

        try:
            config = load_config(f.name)
            assert isinstance(config, Config)
            assert "backend" in config.servers
            assert config.servers["backend"].command == "python manage.py runserver"
            assert config.servers["backend"].port == 8000
        finally:
            os.unlink(f.name)


def test_load_config_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_config("nonexistent.yml")


def test_resolve_config_path_absolute():
    with tempfile.NamedTemporaryFile(suffix=".yml") as f:
        result = resolve_config_path(f.name)
        assert result == f.name


def test_resolve_config_path_relative_exists():
    with tempfile.TemporaryDirectory() as tmpdir:
        config_file = Path(tmpdir) / "test.yml"
        config_file.touch()

        with patch("devserver_mcp.config.Path.cwd", return_value=Path(tmpdir)):
            result = resolve_config_path("test.yml")
            assert result == str(config_file)


def test_resolve_config_path_not_exists():
    result = resolve_config_path("nonexistent.yml")
    assert result == "nonexistent.yml"


def test_resolve_config_path_in_parent_directory():
    result = resolve_config_path("devservers.yml")
    assert result == "devservers.yml"


def test_resolve_config_path_permission_error():
    with patch("devserver_mcp.config.Path.cwd") as mock_cwd:
        mock_cwd.side_effect = PermissionError()
        result = resolve_config_path("test.yml")
        assert result == "test.yml"


def test_resolve_config_path_max_depth():
    deep_path = Path("/") / "/".join(["deep"] * 25)

    with (
        patch("devserver_mcp.config.Path.cwd", return_value=deep_path),
        patch.object(Path, "exists", return_value=False),
    ):
        result = resolve_config_path("test.yml")
        assert result == "test.yml"


def test_config_model_validation():
    config_data = {
        "servers": {
            "backend": {
                "command": "python manage.py runserver",
                "port": 8000,
                "prefix_logs": False,
                "autostart": True,
            }
        }
    }

    config = Config(**config_data)  # type: ignore
    server = config.servers["backend"]

    assert isinstance(server, ServerConfig)
    assert server.command == "python manage.py runserver"
    assert server.working_dir == "."
    assert server.port == 8000
    assert server.prefix_logs is False
    assert server.autostart is True


def test_config_without_experimental_section():
    config_data = {
        "servers": {
            "backend": {
                "command": "python manage.py runserver",
                "port": 8000,
            }
        }
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
        yaml.dump(config_data, f)
        f.flush()

        try:
            config = load_config(f.name)
            assert config.experimental is None
        finally:
            os.unlink(f.name)


def test_config_with_experimental_section_playwright_enabled():
    config_data = {
        "servers": {
            "backend": {
                "command": "python manage.py runserver",
                "port": 8000,
            }
        },
        "experimental": {"playwright": True},
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
        yaml.dump(config_data, f)
        f.flush()

        try:
            config = load_config(f.name)
            assert config.experimental is not None
            assert isinstance(config.experimental, ExperimentalConfig)
            assert config.experimental.playwright is True

            # Test get_enabled_features method
            enabled_features = config.experimental.get_enabled_features()
            assert ExperimentalFeature.PLAYWRIGHT in enabled_features
            assert len(enabled_features) == 1
        finally:
            os.unlink(f.name)


def test_config_with_experimental_section_playwright_disabled():
    config_data = {
        "servers": {
            "backend": {
                "command": "python manage.py runserver",
                "port": 8000,
            }
        },
        "experimental": {"playwright": False},
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
        yaml.dump(config_data, f)
        f.flush()

        try:
            config = load_config(f.name)
            assert config.experimental is not None
            assert config.experimental.playwright is False

            # Test get_enabled_features method
            enabled_features = config.experimental.get_enabled_features()
            assert len(enabled_features) == 0
        finally:
            os.unlink(f.name)


def test_config_with_empty_experimental_section():
    config_data = {
        "servers": {
            "backend": {
                "command": "python manage.py runserver",
                "port": 8000,
            }
        },
        "experimental": {},
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
        yaml.dump(config_data, f)
        f.flush()

        try:
            config = load_config(f.name)
            assert config.experimental is not None
            # Test empty experimental section against Experimental class defaults
            assert config.experimental.playwright is ExperimentalConfig().playwright
        finally:
            os.unlink(f.name)


def test_experimental_config_direct_instantiation():
    # Test with playwright enabled
    exp_config = ExperimentalConfig(playwright=True)
    assert exp_config.playwright is True
    assert ExperimentalFeature.PLAYWRIGHT in exp_config.get_enabled_features()

    # Test with playwright disabled
    exp_config_disabled = ExperimentalConfig(playwright=False)
    assert exp_config_disabled.playwright is False
    assert len(exp_config_disabled.get_enabled_features()) == 0


def test_experimental_feature_enum():
    assert ExperimentalFeature.PLAYWRIGHT.value == "playwright"
    assert ExperimentalFeature.PLAYWRIGHT == "playwright"
    assert "playwright" in [f.value for f in ExperimentalFeature]


def test_config_model_with_experimental():
    config_data = {
        "servers": {
            "backend": {
                "command": "python manage.py runserver",
                "port": 8000,
            }
        },
        "experimental": {"playwright": True},
    }

    config = Config(**config_data)
    assert config.experimental is not None
    assert config.experimental.playwright is True
