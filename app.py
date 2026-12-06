"""
app.py — Cria a aplicação Flask e define as rotas do Portal da Campanha.
"""

import os
from datetime import datetime

from flask import Flask, render_template

from config import config

ambiente = os.environ.get("APP_ENV", "development")

app = Flask(__name__)
app.config.from_object(config[ambiente])

if not app.config["SECRET_KEY"]:
    raise RuntimeError("Defina a variável de ambiente SECRET_KEY.")


@app.context_processor
def variaveis_globais():
    """Variáveis disponíveis em todos os templates."""
    return {"ano_atual": datetime.now().year}


# ─── Rotas ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("home.html")


if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"])
