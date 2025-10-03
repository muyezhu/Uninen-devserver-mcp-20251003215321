import os
import tempfile

import yaml

from devserver_mcp.config import load_config
from devserver_mcp.types import Config, ExperimentalConfig, ExperimentalFeature


def test_config_without_experimental_section():
    """Test that config works without experimental section."""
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
    """Test config with experimental section and playwright enabled."""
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
    """Test config with experimental section and playwright disabled."""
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
    """Test config with empty experimental section uses defaults."""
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
            assert config.experimental.playwright is False  # Default value
        finally:
            os.unlink(f.name)


def test_experimental_config_direct_instantiation():
    """Test direct instantiation of ExperimentalConfig."""
    # Test with playwright enabled
    exp_config = ExperimentalConfig(playwright=True)
    assert exp_config.playwright is True
    assert ExperimentalFeature.PLAYWRIGHT in exp_config.get_enabled_features()

    # Test with playwright disabled (default)
    exp_config_default = ExperimentalConfig()
    assert exp_config_default.playwright is False
    assert len(exp_config_default.get_enabled_features()) == 0


def test_experimental_feature_enum():
    """Test the ExperimentalFeature enum."""
    assert ExperimentalFeature.PLAYWRIGHT.value == "playwright"
    assert ExperimentalFeature.PLAYWRIGHT == "playwright"
    assert "playwright" in [f.value for f in ExperimentalFeature]


def test_config_model_with_experimental():
    """Test Config model validation with experimental section."""
    config_data = {
        "servers": {
            "backend": {
                "command": "python manage.py runserver",
                "port": 8000,
            }
        },
        "experimental": {"playwright": True},
    }

    config = Config(**config_data)  # type: ignore
    assert config.experimental is not None
    assert config.experimental.playwright is True
