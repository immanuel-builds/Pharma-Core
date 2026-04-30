"""Shared Flask extension instances."""

from flask_caching import Cache
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
migrate = Migrate()
cache = Cache()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
