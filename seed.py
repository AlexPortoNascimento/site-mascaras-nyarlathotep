"""
seed.py — Carga inicial do banco a partir da pasta dados_iniciais/.

Os dados que antes ficavam nos arquivos JavaScript do site estático
(locais, personagens, capítulos, sessões e imagens) são gravados no banco
apenas quando ele está vazio. Chamado pelo app.py, dentro do app_context.
"""

import json
import mimetypes
import os
from datetime import datetime

from flask import current_app

from models import ATRIBUTOS, Capitulo, Habilidade, Imagem, Local, Personagem, Sessao, db

PASTA = os.path.join(os.path.abspath(os.path.dirname(__file__)), "dados_iniciais")


def _ler_json(nome):
    with open(os.path.join(PASTA, nome), encoding="utf-8") as arquivo:
        return json.load(arquivo)


def _ler_imagem(subpasta, nome):
    if not nome:
        return None
    caminho = os.path.join(PASTA, "img", subpasta, nome)
    with open(caminho, "rb") as arquivo:
        dados = arquivo.read()
    mimetype = mimetypes.guess_type(nome)[0] or "application/octet-stream"
    return Imagem(nome=nome, mimetype=mimetype, dados=dados)


def _ler_resumo(nome):
    with open(os.path.join(PASTA, "resumos", nome), encoding="utf-8") as arquivo:
        return arquivo.read().strip()


def popula_banco():
    """Grava os dados iniciais (somente se o banco estiver vazio)."""
    if Local.query.count() > 0:
        return

    # Locais (com o mapa) — guardados por id textual para ligar os capítulos
    locais = {}
    for item in _ler_json("locais.json"):
        local = Local(
            pais=item["pais"],
            cidade=item["cidade"],
            icone=item["icone"],
            descricao=item["descricao"],
            clima=item["clima"],
            culto_nome=item["culto"]["nome"],
            culto_descricao=item["culto"]["descricao"],
            mapa=_ler_imagem("mapas", item["mapa"]),
        )
        locais[item["id"]] = local
        db.session.add(local)

    # Capítulos e sessões
    for item in _ler_json("capitulos.json"):
        capitulo = Capitulo(titulo=item["titulo"], ordem=item["ordem"], local=locais[item["local"]])
        for s in item["sessoes"]:
            resumo = _ler_resumo(s["resumo_arquivo"]) if "resumo_arquivo" in s else s["resumo"]
            data = datetime.fromisoformat(s["data"]) if s["data"] else None
            capitulo.sessoes.append(Sessao(data=data, titulo=s["titulo"], resumo=resumo))
        db.session.add(capitulo)

    # Personagens e habilidades
    for item in _ler_json("personagens.json"):
        personagem = Personagem(
            nome=item["nome"],
            ocupacao=item["ocupacao"],
            tipo=item["tipo"],
            status=item["status"],
            bio_curta=item["bioCurta"],
            bio_completa=item["bioCompleta"],
            sanidade=item["sanidade"],
            pv=item["pv"],
            pm=item["pm"],
            avatar=_ler_imagem("personagens", item["avatar"]),
        )
        for campo, sigla in ATRIBUTOS:
            setattr(personagem, campo, item["atributos"][sigla])
        for h in item["habilidades"]:
            personagem.habilidades.append(Habilidade(nome=h["nome"], valor=h["valor"]))
        db.session.add(personagem)

    db.session.commit()
    current_app.logger.info(
        "Banco populado com os dados iniciais: %s locais, %s capítulos, %s sessões, %s personagens",
        Local.query.count(), Capitulo.query.count(), Sessao.query.count(), Personagem.query.count(),
    )
