"""
BloodLink package — Python version of BloodLinkApplication.java

create_app() builds the Flask web application:
    * Jinja2 templates  (templates/)      <- Thymeleaf pages
    * static files      (static/)         <- CSS, JavaScript, brand assets
    * SQLite database   (data/bloodlink.db) <- H2 file database
"""
from flask import Flask

from . import config
from .database import close_db, init_db


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder=str(config.TEMPLATE_DIR),
        static_folder=str(config.STATIC_DIR),
        static_url_path="",          # /css/style.css and /js/app.js, same as Spring Boot
    )
    app.config.update(
        SECRET_KEY=config.get_secret_key(),
        MAX_CONTENT_LENGTH=config.MAX_CONTENT_LENGTH,
        TEMPLATES_AUTO_RELOAD=True,  # spring.thymeleaf.cache=false
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )

    init_db()                        # create tables + seed data on start-up
    app.teardown_appcontext(close_db)

    from .auth import bp as auth_bp, login_required_hook
    from .routes import bp as main_bp

    app.before_request(login_required_hook)   # LoginInterceptor
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    return app
