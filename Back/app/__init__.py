import os

from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from app.dataBase.db import close_connections, init_db


def _env_bool(nome, padrao=False):
    valor = os.environ.get(nome)
    if valor is None:
        return padrao
    return valor.strip().lower() in {"1", "true", "yes", "on"}


def create_app():
    app = Flask(__name__)

    # Origens permitidas (separadas por vírgula). Padrão: Vite em modo dev.
    origens = os.environ.get("CORS_ORIGINS", "http://localhost:5173")
    lista_origens = [o.strip() for o in origens.split(",") if o.strip()]
    CORS(app, origins=lista_origens)

    app.teardown_appcontext(close_connections)

    # Cria as tabelas se não existirem (não apaga dados existentes).
    init_db()

    from app.routes import bp
    app.register_blueprint(bp)

    registrar_error_handlers(app)

    return app


def registrar_error_handlers(app):

    @app.errorhandler(HTTPException)
    def tratar_http(e):
        return jsonify({"erro": e.description or e.name}), e.code

    @app.errorhandler(Exception)
    def tratar_erro_inesperado(e):
        if app.debug:
            raise e
        app.logger.exception("Erro interno não tratado")
        return jsonify({"erro": "Erro interno do servidor"}), 500
