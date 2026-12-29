
from flask import Flask, render_template
from backend.config import Config, TEMPLATE_DIR, STATIC_DIR
from backend.routes.auth import auth_bp
from backend.routes.student import student_bp
from backend.routes.admin import admin_bp


def create_app():
    app = Flask(
        __name__,
        template_folder=str(TEMPLATE_DIR),
        static_folder=str(STATIC_DIR),
    )

    app.secret_key = Config.SECRET_KEY

    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(admin_bp)

    @app.errorhandler(500)
    def server_error(error):
        return (
            render_template(
                'error.html',
                message=(
                    'A server/database error occurred. '
                    'Check the Supabase PostgreSQL connection '
                    'and database configuration.'
                ),
            ),
            500,
        )

    return app


app = create_app()


if __name__ == '__main__':
    app.run(debug=True)
