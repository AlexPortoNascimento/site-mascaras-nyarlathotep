"""
app.py — Cria a aplicação Flask e define as rotas do Portal da Campanha.
"""

import mimetypes
import os
from datetime import datetime

from flask import Flask, Response, flash, redirect, render_template, request, url_for
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from werkzeug.utils import secure_filename

from config import config
from forms import BuscaForm, CapituloForm, HabilidadeForm, LocalForm, PersonagemForm, SessaoForm
from logs import configura_logging
from models import TIPOS_PERSONAGEM, Capitulo, Habilidade, Imagem, Local, Personagem, Sessao, db
from seed import popula_banco

ambiente = os.environ.get("APP_ENV", "development")

app = Flask(__name__)
app.config.from_object(config[ambiente])

if not app.config["SECRET_KEY"]:
    raise RuntimeError("Defina a variável de ambiente SECRET_KEY.")

configura_logging(app)
CSRFProtect(app)     # exige o token CSRF em todo POST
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
        # formulário de busca da navbar (GET: os dados vêm de request.args)
        "form_busca": BuscaForm(formdata=request.args if request.endpoint == "busca" else None),
    }


# ─── Funções auxiliares ───────────────────────────────────────────────────────

def salvar_imagem(arquivo):
    """Cria um objeto Imagem a partir de um arquivo enviado (FileField).

    O mimetype vem da extensão (já validada pelo FileAllowed), e não do
    navegador, para que o arquivo seja sempre servido como imagem.
    """
    nome = secure_filename(arquivo.filename) or "imagem"
    return Imagem(
        nome=nome,
        mimetype=mimetypes.guess_type(nome)[0] or "application/octet-stream",
        dados=arquivo.read(),
    )


def gravar(mensagem_erro, *args):
    """Faz o commit; em caso de erro, desfaz (rollback), registra no log e avisa o usuário."""
    try:
        db.session.commit()
        return True
    except IntegrityError:
        db.session.rollback()
        app.logger.exception(mensagem_erro, *args)
        flash("Não foi possível salvar: já existe um registro com esses dados.", "danger")
        return False


def preencher_local(local, form):
    """Copia os dados validados do LocalForm para o model Local."""
    local.pais = form.pais.data
    local.cidade = form.cidade.data
    local.icone = form.icone.data
    local.descricao = form.descricao.data
    local.clima = form.clima.data
    local.culto_nome = form.culto_nome.data
    local.culto_descricao = form.culto_descricao.data


# Campos do PersonagemForm com o mesmo nome dos atributos do model Personagem
CAMPOS_PERSONAGEM = [
    "nome", "ocupacao", "tipo", "status", "bio_curta", "bio_completa",
    "forca", "constituicao", "tamanho", "destreza", "aparencia", "inteligencia", "poder", "educacao",
    "sanidade", "pv", "pm",
]


def preencher_personagem(personagem, form):
    """Copia os dados validados do PersonagemForm para o model Personagem."""
    for campo in CAMPOS_PERSONAGEM:
        setattr(personagem, campo, getattr(form, campo).data)


def opcoes_locais():
    """Opções do SelectField de local: [(id, país), ...]."""
    return [(l.id, f"{l.pais} — {l.cidade}") for l in Local.query.order_by(Local.pais).all()]


def opcoes_capitulos():
    """Opções do SelectField de capítulo: [(id, título), ...]."""
    return [(c.id, c.titulo) for c in Capitulo.ordenados()]


def preencher_sessao(sessao, form):
    """Copia os dados validados do SessaoForm para o model Sessao."""
    sessao.titulo = form.titulo.data
    sessao.data = form.data.data
    sessao.capitulo_id = form.capitulo_id.data
    sessao.resumo = form.resumo.data or ""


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


@app.route("/mapas/novo", methods=["GET", "POST"])
def novo_local():
    form = LocalForm()
    if form.validate_on_submit():
        local = Local()
        preencher_local(local, form)
        if form.arquivo_mapa.data:
            local.mapa = salvar_imagem(form.arquivo_mapa.data)
        db.session.add(local)
        if gravar("Falha ao gravar local %r", local.pais):
            app.logger.info("Local criado: id=%s pais=%r", local.id, local.pais)
            flash(f"Locação \"{local.pais}\" adicionada!", "success")
            return redirect(url_for("detalhe_local", id=local.id))
    return render_template("mapas/form.html", form=form, local=None, titulo="Nova locação")


@app.route("/mapas/<int:id>/editar", methods=["GET", "POST"])
def editar_local(id):
    local = db.get_or_404(Local, id)
    form = LocalForm(obj=local)    # preenche com os dados do banco
    if form.validate_on_submit():
        preencher_local(local, form)
        if form.arquivo_mapa.data:
            antigo = local.mapa
            local.mapa = salvar_imagem(form.arquivo_mapa.data)
            if antigo:
                db.session.delete(antigo)
        if gravar("Falha ao atualizar local id=%s", id):
            app.logger.info("Local atualizado: id=%s pais=%r", local.id, local.pais)
            flash("Locação atualizada!", "info")
            return redirect(url_for("detalhe_local", id=local.id))
    return render_template("mapas/form.html", form=form, local=local, titulo=f"Editar {local.pais}")


@app.route("/mapas/<int:id>/deletar", methods=["POST"])
def deletar_local(id):
    local = db.get_or_404(Local, id)
    if local.capitulos:
        app.logger.warning("Remoção bloqueada: local id=%s possui %s capítulo(s)", id, len(local.capitulos))
        flash("Esta locação possui capítulos e não pode ser removida. Remova os capítulos antes.", "warning")
        return redirect(url_for("detalhe_local", id=id))
    if local.mapa:
        db.session.delete(local.mapa)
    db.session.delete(local)
    db.session.commit()
    app.logger.warning("Local removido: id=%s pais=%r", id, local.pais)
    flash(f"Locação \"{local.pais}\" removida.", "warning")
    return redirect(url_for("mapas"))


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
    return render_template("personagens/detalhe.html", p=p, form_habilidade=HabilidadeForm())


@app.route("/personagens/novo", methods=["GET", "POST"])
def novo_personagem():
    form = PersonagemForm()
    if form.validate_on_submit():
        personagem = Personagem()
        preencher_personagem(personagem, form)
        if form.arquivo_avatar.data:
            personagem.avatar = salvar_imagem(form.arquivo_avatar.data)
        db.session.add(personagem)
        if gravar("Falha ao gravar personagem %r", personagem.nome):
            app.logger.info("Personagem criado: id=%s nome=%r", personagem.id, personagem.nome)
            flash(f"Personagem \"{personagem.nome}\" adicionado!", "success")
            return redirect(url_for("detalhe_personagem", id=personagem.id))
    return render_template("personagens/form.html", form=form, personagem=None, titulo="Novo personagem")


@app.route("/personagens/<int:id>/editar", methods=["GET", "POST"])
def editar_personagem(id):
    personagem = db.get_or_404(Personagem, id)
    form = PersonagemForm(obj=personagem)
    if form.validate_on_submit():
        preencher_personagem(personagem, form)
        if form.arquivo_avatar.data:
            antigo = personagem.avatar
            personagem.avatar = salvar_imagem(form.arquivo_avatar.data)
            if antigo:
                db.session.delete(antigo)
        if gravar("Falha ao atualizar personagem id=%s", id):
            app.logger.info("Personagem atualizado: id=%s nome=%r", personagem.id, personagem.nome)
            flash("Ficha atualizada!", "info")
            return redirect(url_for("detalhe_personagem", id=personagem.id))
    return render_template("personagens/form.html", form=form, personagem=personagem,
                           titulo=f"Editar {personagem.nome}")


@app.route("/personagens/<int:id>/deletar", methods=["POST"])
def deletar_personagem(id):
    personagem = db.get_or_404(Personagem, id)
    nome = personagem.nome
    if personagem.avatar:
        db.session.delete(personagem.avatar)
    db.session.delete(personagem)     # cascade: remove também as habilidades
    db.session.commit()
    app.logger.warning("Personagem removido: id=%s nome=%r", id, nome)
    flash(f"Personagem \"{nome}\" removido.", "warning")
    return redirect(url_for("personagens"))


@app.route("/personagens/<int:id>/habilidades", methods=["POST"])
def nova_habilidade(id):
    personagem = db.get_or_404(Personagem, id)
    form = HabilidadeForm()
    if form.validate_on_submit():
        habilidade = Habilidade(nome=form.nome.data, valor=form.valor.data, personagem=personagem)
        db.session.add(habilidade)
        db.session.commit()
        app.logger.info("Habilidade criada: id=%s %r=%s personagem_id=%s",
                        habilidade.id, habilidade.nome, habilidade.valor, id)
        flash(f"Habilidade \"{habilidade.nome}\" adicionada.", "success")
    else:
        # o formulário fica na ficha: os erros voltam como mensagens flash
        for campo in (form.nome, form.valor):
            for erro in campo.errors:
                flash(f"{campo.label.text}: {erro}", "danger")
        app.logger.debug("Habilidade inválida para personagem_id=%s: %s", id, form.errors)
    return redirect(url_for("detalhe_personagem", id=id, _anchor="habilidades"))


@app.route("/habilidades/<int:id>/deletar", methods=["POST"])
def deletar_habilidade(id):
    habilidade = db.get_or_404(Habilidade, id)
    personagem_id = habilidade.personagem_id
    db.session.delete(habilidade)
    db.session.commit()
    app.logger.warning("Habilidade removida: id=%s %r personagem_id=%s", id, habilidade.nome, personagem_id)
    flash(f"Habilidade \"{habilidade.nome}\" removida.", "warning")
    return redirect(url_for("detalhe_personagem", id=personagem_id, _anchor="habilidades"))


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


@app.route("/sessoes/nova", methods=["GET", "POST"])
def nova_sessao():
    form = SessaoForm()
    form.capitulo_id.choices = opcoes_capitulos()
    if not form.capitulo_id.choices:
        flash("Cadastre um capítulo antes de registrar sessões.", "warning")
        return redirect(url_for("novo_capitulo"))
    if request.method == "GET" and request.args.get("capitulo", type=int):
        form.capitulo_id.data = request.args.get("capitulo", type=int)   # capítulo pré-selecionado
    if form.validate_on_submit():
        sessao = Sessao()
        preencher_sessao(sessao, form)
        db.session.add(sessao)
        db.session.commit()
        app.logger.info("Sessão criada: id=%s titulo=%r data=%s", sessao.id, sessao.titulo, sessao.data)
        flash(f"Sessão \"{sessao.titulo}\" registrada!", "success")
        return redirect(url_for("detalhe_sessao", id=sessao.id))
    return render_template("sessoes/form.html", form=form, sessao=None, titulo="Nova sessão")


@app.route("/sessoes/<int:id>/editar", methods=["GET", "POST"])
def editar_sessao(id):
    sessao = db.get_or_404(Sessao, id)
    form = SessaoForm(obj=sessao)
    form.capitulo_id.choices = opcoes_capitulos()
    if form.validate_on_submit():
        preencher_sessao(sessao, form)
        db.session.commit()
        app.logger.info("Sessão atualizada: id=%s titulo=%r data=%s", sessao.id, sessao.titulo, sessao.data)
        flash("Sessão atualizada!", "info")
        return redirect(url_for("detalhe_sessao", id=sessao.id))
    return render_template("sessoes/form.html", form=form, sessao=sessao, titulo="Editar sessão")


@app.route("/sessoes/<int:id>/deletar", methods=["POST"])
def deletar_sessao(id):
    sessao = db.get_or_404(Sessao, id)
    capitulo_id = sessao.capitulo_id
    db.session.delete(sessao)
    db.session.commit()
    app.logger.warning("Sessão removida: id=%s titulo=%r", id, sessao.titulo)
    flash(f"Sessão \"{sessao.titulo}\" removida.", "warning")
    return redirect(url_for("sessoes", capitulo=capitulo_id, _anchor=f"cap-{capitulo_id}"))


@app.route("/capitulos/novo", methods=["GET", "POST"])
def novo_capitulo():
    form = CapituloForm()
    form.local_id.choices = opcoes_locais()
    if not form.local_id.choices:
        flash("Cadastre uma locação antes de criar capítulos.", "warning")
        return redirect(url_for("novo_local"))
    if request.method == "GET":
        if request.args.get("local", type=int):
            form.local_id.data = request.args.get("local", type=int)     # local pré-selecionado
        ultimo = Capitulo.query.order_by(Capitulo.ordem.desc()).first()
        form.ordem.data = (ultimo.ordem + 1) if ultimo else 1
    if form.validate_on_submit():
        capitulo = Capitulo(titulo=form.titulo.data, ordem=form.ordem.data, local_id=form.local_id.data)
        db.session.add(capitulo)
        db.session.commit()
        app.logger.info("Capítulo criado: id=%s titulo=%r local_id=%s", capitulo.id, capitulo.titulo, capitulo.local_id)
        flash(f"Capítulo \"{capitulo.titulo}\" criado!", "success")
        return redirect(url_for("sessoes", capitulo=capitulo.id, _anchor=f"cap-{capitulo.id}"))
    return render_template("sessoes/capitulo_form.html", form=form, titulo="Novo capítulo")


@app.route("/capitulos/<int:id>/deletar", methods=["POST"])
def deletar_capitulo(id):
    capitulo = db.get_or_404(Capitulo, id)
    total = len(capitulo.sessoes)
    db.session.delete(capitulo)     # cascade: remove também as sessões do capítulo
    db.session.commit()
    app.logger.warning("Capítulo removido: id=%s titulo=%r (%s sessões)", id, capitulo.titulo, total)
    flash(f"Capítulo \"{capitulo.titulo}\" e suas {total} sessão(ões) removidos.", "warning")
    return redirect(url_for("sessoes"))


# ─── Busca ────────────────────────────────────────────────────────────────────

@app.route("/busca")
def busca():
    form = BuscaForm(formdata=request.args)
    termo = ""
    personagens = locais = sessoes_encontradas = []
    if request.args and form.validate():
        termo = form.q.data.strip()
        personagens = Personagem.query.filter(
            or_(Personagem.nome.contains(termo), Personagem.ocupacao.contains(termo))
        ).order_by(Personagem.nome).all()
        locais = Local.query.filter(
            or_(Local.pais.contains(termo), Local.cidade.contains(termo))
        ).order_by(Local.pais).all()
        sessoes_encontradas = Sessao.query.filter(
            or_(Sessao.titulo.contains(termo), Sessao.resumo.contains(termo))
        ).order_by(Sessao.data).all()
    total = len(personagens) + len(locais) + len(sessoes_encontradas)
    app.logger.debug("Busca: termo=%r resultados=%s", termo, total)
    return render_template(
        "busca.html",
        form=form,
        termo=termo,
        total=total,
        personagens=personagens,
        locais=locais,
        sessoes=sessoes_encontradas,
    )


# ─── Tratadores de erro ───────────────────────────────────────────────────────

@app.errorhandler(404)
def nao_encontrado(erro):
    app.logger.warning("404: %s %s", request.method, request.path)
    return render_template("404.html"), 404


@app.errorhandler(413)
def arquivo_grande(erro):
    app.logger.warning("413: upload acima do limite em %s", request.path)
    limite_mb = app.config["MAX_CONTENT_LENGTH"] // (1024 * 1024)
    return render_template("413.html", limite_mb=limite_mb), 413


@app.errorhandler(500)
def erro_interno(erro):
    app.logger.exception("Erro 500 em %s", request.path)
    return render_template("500.html"), 500


if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"])
