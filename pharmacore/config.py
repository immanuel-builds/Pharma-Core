import os


class Config:
    """Base configuration shared by all app environments."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")

    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
    os.makedirs(INSTANCE_DIR, exist_ok=True)

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(INSTANCE_DIR, 'pharmacore.db')}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 300

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class DevConfig(Config):
    """Local development configuration."""

    DEBUG = True


class ProdConfig(Config):
    """Production-oriented configuration."""

    DEBUG = False
    SESSION_COOKIE_SECURE = True
