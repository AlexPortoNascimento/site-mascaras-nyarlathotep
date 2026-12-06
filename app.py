"""
app.py — Cria a aplicação Flask e define as rotas do Portal da Campanha.
"""

import os
from datetime import datetime

from flask import Flask, Response, render_template, request

from config import config
from logs import configura_logging
from models import TIPOS_PERSONAGEM, Capitulo, Imagem, Local, Personagem, Sessao, db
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


# Classes CSS dos badges de status e ícones por tipo de personagem
BADGE_STATUS = {
    "Vivo": "badge-vivo",
    "Morto": "badge-morto",
    "Preso": "badge-preso",
    "Ferido": "badge-ferido",
}
ICONE_TIPO = {
    "PJ": "bi-person-fill",
    "PNJ": "bi-person-lines-fill",
    "Antagonista": "bi-person-x-fill",
}
MESES = [
    "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
]


@app.context_processor
def variaveis_globais():
    """Variáveis disponíveis em todos os templates."""
    return {
        "ano_atual": datetime.now().year,
        "badge_status": BADGE_STATUS,
        "icone_tipo": ICONE_TIPO,
    }


# ─── Rotas ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    proxima = Sessao.proxima()
    proxima_label = None
    if proxima:
        d = proxima.data
        proxima_label = f"{d.day} de {MESES[d.month - 1]} de {d.year}, às {d:%Hh%M}"

    # Último capítulo jogado = capítulo da sessão mais recente que já ocorreu
    ultima_sessao = Sessao.ultima()
    capitulos = Capitulo.ordenados()
    capitulo_destaque = ultima_sessao.capitulo if ultima_sessao else (capitulos[0] if capitulos else None)

    # Próxima locação = local do capítulo seguinte ao capítulo em destaque
    local_destaque = None
    if capitulo_destaque in capitulos:
        posicao = capitulos.index(capitulo_destaque)
        if posicao + 1 < len(capitulos):
            local_destaque = capitulos[posicao + 1].local
    if local_destaque is None:
        local_destaque = Local.query.order_by(Local.id).first()

    personagem_destaque = (
        Personagem.query.filter_by(tipo="PJ").order_by(Personagem.id).first()
        or Personagem.query.order_by(Personagem.id).first()
    )

    return render_template(
        "home.html",
        proxima=proxima,
        proxima_label=proxima_label,
        capitulo_destaque=capitulo_destaque,
        ultima_sessao=ultima_sessao,
        personagem_destaque=personagem_destaque,
        local_destaque=local_destaque,
    )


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


# ─── Investigadores & Figuras ─────────────────────────────────────────────────

FILTROS_PERSONAGEM = [
    (None, "Todos", "bi-grid"),
    ("PJ", "Protagonistas (PJ)", "bi-person-fill"),
    ("PNJ", "Aliados (PNJ)", "bi-person-lines-fill"),
    ("Antagonista", "Antagonistas", "bi-person-x-fill"),
]


@app.route("/personagens")
def personagens():
    tipo = request.args.get("tipo")
    if tipo not in TIPOS_PERSONAGEM:
        tipo = None
    return render_template(
        "personagens/lista.html",
        personagens=Personagem.por_tipo(tipo),
        filtros=FILTROS_PERSONAGEM,
        tipo_ativo=tipo,
    )


@app.route("/personagens/<int:id>")
def detalhe_personagem(id):
    p = db.get_or_404(Personagem, id)
    return render_template("personagens/detalhe.html", p=p)


# ─── Crônicas (capítulos e sessões) ───────────────────────────────────────────

@app.route("/sessoes")
def sessoes():
    # ?capitulo=<id> indica qual capítulo deve aparecer aberto no accordion
    aberto = request.args.get("capitulo", type=int)
    return render_template("sessoes/lista.html", capitulos=Capitulo.ordenados(), aberto_id=aberto)


@app.route("/sessoes/<int:id>")
def detalhe_sessao(id):
    sessao = db.get_or_404(Sessao, id)
    return render_template("sessoes/detalhe.html", sessao=sessao)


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
