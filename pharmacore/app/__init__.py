"""Application factory for Pharmacore."""

from flask import Flask

from pharmacore.config import DevConfig

from .core.extensions import cache, db, migrate, login_manager
from .core.schema import evolve_schema
from .core.security import set_security_headers


def create_app(config_object=DevConfig):
    """Create and configure a Flask application instance."""
    app = Flask(
        __name__,
        instance_relative_config=True,
        static_folder="interface/static",
        template_folder="interface/templates",
    )
    app.config.from_object(config_object)

    db.init_app(app)
    migrate.init_app(app, db)
    cache.init_app(app)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        from .auth.models.user import User
        return db.session.get(User, int(user_id))

    app.after_request(set_security_headers)

    from .interface.routes.main_routes import main_bp
    from .interface.routes.drug_routes import drug_bp
    from .interface.routes.interaction_routes import interaction_bp
    from .interface.routes.store_routes import store_bp
    from .interface.routes.admin_routes import admin_bp
    from .auth.routes.auth_routes import auth_bp
    from .interface.routes.user_routes import user_bp
    from .interface.routes.diagnostics_routes import diag_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(drug_bp)
    app.register_blueprint(interaction_bp)
    app.register_blueprint(store_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(diag_bp)

    @app.errorhandler(404)
    def not_found(_error):
        return (
            render_error(
                "not_found",
                "The requested Pharmacore resource was not found.",
            ),
            404,
        )

    @app.errorhandler(500)
    def server_error(_error):
        return (
            render_error(
                "error",
                "Something went wrong. Please try again.",
            ),
            500,
        )

    with app.app_context():
        db.create_all()
        evolve_schema()

    return app


def render_error(status: str, message: str):
    """Render a safe error response using the standard UI contract."""
    from flask import render_template

    from .core.response import make_response

    return render_template(
        "error.html",
        res=make_response(status, note=message),
    )
