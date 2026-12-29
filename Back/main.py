import os

from app import create_app, _env_bool

app = create_app()

if __name__ == "__main__":
    app.run(
        host=os.environ.get("FLASK_HOST", "127.0.0.1"),
        port=int(os.environ.get("FLASK_PORT", "5000")),
        debug=_env_bool("FLASK_DEBUG", False),
    )
