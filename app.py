"""
app.py — Cria a aplicação Flask e define as rotas do Portal da Campanha.
"""

import os
from datetime import datetime

from flask import Flask, Response, render_template, request

from config import config
from logs import configura_logging
from models import Imagem, Local, db
from seed import popula_banco

ambiente = os.environ.get("APP_ENV", "development")

app = Flask(__name__)
app.config.from_object(config[ambiente])

if not app.config["SECRET_KEY"]:
    raise RuntimeError("Defina a variável de ambiente SECRET_KEY.")

configura_logging(app)
app.logger.info("Aplicação iniciada (ambiente=%s, debug=%s)", ambiente, app.config["DEBUG"])

db.init_app(app)

with app.app_context():
    db.create_all()     # cria as tabelas que ainda não existem
    popula_banco()      # carga inicial (só se o banco estiver vazio)


@app.context_processor
def variaveis_globais():
    """Variáveis disponíveis em todos os templates."""
    return {"ano_atual": datetime.now().year}


# ─── Rotas ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("home.html")


@app.route("/imagens/<int:id>")
def imagem(id):
    """Entrega uma imagem guardada no banco (avatar ou mapa)."""
    img = db.get_or_404(Imagem, id)
    return Response(img.dados, mimetype=img.mimetype)


# ─── Mapas & Locações ─────────────────────────────────────────────────────────

@app.route("/mapas")
def mapas():
    locais = Local.query.order_by(Local.id).all()
    return render_template("mapas/lista.html", locais=locais)


@app.route("/mapas/<int:id>")
def detalhe_local(id):
    local = db.get_or_404(Local, id)
    return render_template("mapas/detalhe.html", local=local)


# ─── Tratadores de erro ───────────────────────────────────────────────────────

@app.errorhandler(404)
def nao_encontrado(erro):
    app.logger.warning("404: %s %s", request.method, request.path)
    return render_template("404.html"), 404


@app.errorhandler(500)
def erro_interno(erro):
    app.logger.exception("Erro 500 em %s", request.path)
    return render_template("500.html"), 500


if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"])
