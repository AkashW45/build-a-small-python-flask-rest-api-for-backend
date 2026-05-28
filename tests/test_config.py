import pytest
from importlib import reload

import config


@pytest.fixture(autouse=True)
def _reset_config_after_test():
    """Reload config module after each test to re-evaluate Config attributes with original env."""
    yield
    # Reload with the environment that monkeypatch has restored to its original state
    reload(config)


class TestConfigDefaults:
    def test_default_database(self):
        assert config.Config.DATABASE == 'bookshelf.db'

    def test_default_secret_key(self):
        assert config.Config.SECRET_KEY == 'dev-secret-key'


class TestConfigWithEnvOverride:
    def test_custom_database_env(self, monkeypatch):
        monkeypatch.setenv('DATABASE_PATH', 'custom_books.db')
        reload(config)
        assert config.Config.DATABASE == 'custom_books.db'

    def test_custom_secret_key_env(self, monkeypatch):
        monkeypatch.setenv('SECRET_KEY', 'prod-secret')
        reload(config)
        assert config.Config.SECRET_KEY == 'prod-secret'

    def test_empty_database_env(self, monkeypatch):
        monkeypatch.setenv('DATABASE_PATH', '')
        reload(config)
        # os.environ.get returns the empty string when the key exists but is empty
        assert config.Config.DATABASE == ''