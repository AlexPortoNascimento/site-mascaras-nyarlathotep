"""
models.py — Entidades (models) do Portal da Campanha (Aulas 07 e 08).

Relacionamentos:
    Imagem     1 ── N  Personagem (avatar)
    Imagem     1 ── N  Local      (mapa)
    Local      1 ── N  Capitulo
    Capitulo   1 ── N  Sessao      (cascade: remover o capítulo remove as sessões)
    Personagem 1 ── N  Habilidade  (cascade: remover o personagem remove as habilidades)
"""

import re
from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


# ─── Opções fixas, usadas nos models e nos formulários ────────────────────────

TIPOS_PERSONAGEM = ["PJ", "PNJ", "Antagonista"]
STATUS_PERSONAGEM = ["Vivo", "Ferido", "Preso", "Morto"]

# (atributo do model, sigla exibida na ficha) — Chamado de Cthulhu 7ª edição
ATRIBUTOS = [
    ("forca", "FOR"),
    ("constituicao", "CON"),
    ("tamanho", "TAM"),
    ("destreza", "DES"),
    ("aparencia", "APA"),
    ("inteligencia", "INT"),
    ("poder", "POD"),
    ("educacao", "EDU"),
]


class Imagem(db.Model):
    """Arquivo de imagem (avatar ou mapa) guardado no próprio banco."""

    __tablename__ = "imagem"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    mimetype = db.Column(db.String(40), nullable=False)
    dados = db.Column(db.LargeBinary, nullable=False)

    def __repr__(self):
        return f"<Imagem {self.id}: {self.nome}>"


class Local(db.Model):
    """País / locação visitada pelos investigadores."""

    __tablename__ = "local"

    id = db.Column(db.Integer, primary_key=True)
    pais = db.Column(db.String(60), nullable=False, unique=True)
    cidade = db.Column(db.String(80), nullable=False)
    icone = db.Column(db.String(40), nullable=False, default="bi-geo-alt")
    descricao = db.Column(db.Text, nullable=False)
    clima = db.Column(db.Text, nullable=False)
    culto_nome = db.Column(db.String(120), nullable=False)
    culto_descricao = db.Column(db.Text, nullable=False)

    mapa_id = db.Column(db.Integer, db.ForeignKey("imagem.id"), nullable=True)
    mapa = db.relationship("Imagem")

    capitulos = db.relationship(
        "Capitulo", back_populates="local", order_by="Capitulo.ordem"
    )

    def __repr__(self):
        return f"<Local {self.id}: {self.pais}>"


class Capitulo(db.Model):
    """Capítulo da campanha, ambientado em um local."""

    __tablename__ = "capitulo"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(120), nullable=False)
    ordem = db.Column(db.Integer, nullable=False, default=0)

    local_id = db.Column(db.Integer, db.ForeignKey("local.id"), nullable=False)
    local = db.relationship("Local", back_populates="capitulos")

    sessoes = db.relationship(
        "Sessao",
        back_populates="capitulo",
        cascade="all, delete-orphan",
        order_by="Sessao.id",
    )

    @property
    def sessoes_ordenadas(self):
        """Sessões com data primeiro (em ordem cronológica); as sem data por último."""
        return sorted(self.sessoes, key=lambda s: (s.data is None, s.data or datetime.max, s.id))

    @property
    def sessoes_com_data(self):
        return [s for s in self.sessoes if s.data is not None]

    @classmethod
    def ordenados(cls):
        return cls.query.order_by(cls.ordem, cls.id).all()

    def __repr__(self):
        return f"<Capitulo {self.id}: {self.titulo}>"


class Sessao(db.Model):
    """Sessão de jogo. Sem data = sessão ainda não agendada."""

    __tablename__ = "sessao"

    id = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.DateTime, nullable=True)
    titulo = db.Column(db.String(120), nullable=False)
    resumo = db.Column(db.Text, nullable=False, default="")

    capitulo_id = db.Column(db.Integer, db.ForeignKey("capitulo.id"), nullable=False)
    capitulo = db.relationship("Capitulo", back_populates="sessoes")

    @property
    def paragrafos(self):
        """Resumo dividido em parágrafos (separados por linha em branco)."""
        blocos = re.split(r"\n\s*\n", self.resumo.replace("\r\n", "\n").strip())
        return [b.strip().replace("\n", " ") for b in blocos if b.strip()]

    @classmethod
    def ultima(cls):
        """Sessão mais recente que já aconteceu (ou None)."""
        return (
            cls.query.filter(cls.data < datetime.now())
            .order_by(cls.data.desc())
            .first()
        )

    @classmethod
    def proxima(cls):
        """Primeira sessão com data a partir de agora (ou None)."""
        return (
            cls.query.filter(cls.data >= datetime.now())
            .order_by(cls.data)
            .first()
        )

    def __repr__(self):
        return f"<Sessao {self.id}: {self.titulo}>"


class Personagem(db.Model):
    """Investigador (PJ), aliado (PNJ) ou antagonista."""

    __tablename__ = "personagem"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), nullable=False)
    ocupacao = db.Column(db.String(120), nullable=False)
    tipo = db.Column(db.String(20), nullable=False, default="PJ")
    status = db.Column(db.String(20), nullable=False, default="Vivo")
    bio_curta = db.Column(db.Text, nullable=False)
    bio_completa = db.Column(db.Text, nullable=False)

    forca = db.Column(db.Integer, nullable=False, default=50)
    constituicao = db.Column(db.Integer, nullable=False, default=50)
    tamanho = db.Column(db.Integer, nullable=False, default=50)
    destreza = db.Column(db.Integer, nullable=False, default=50)
    aparencia = db.Column(db.Integer, nullable=False, default=50)
    inteligencia = db.Column(db.Integer, nullable=False, default=50)
    poder = db.Column(db.Integer, nullable=False, default=50)
    educacao = db.Column(db.Integer, nullable=False, default=50)

    sanidade = db.Column(db.Integer, nullable=False, default=50)
    pv = db.Column(db.Integer, nullable=False, default=10)
    pm = db.Column(db.Integer, nullable=False, default=10)

    avatar_id = db.Column(db.Integer, db.ForeignKey("imagem.id"), nullable=True)
    avatar = db.relationship("Imagem")

    habilidades = db.relationship(
        "Habilidade",
        back_populates="personagem",
        cascade="all, delete-orphan",
        order_by="Habilidade.id",
    )

    @property
    def atributos(self):
        """Lista de (sigla, valor) para exibir a tabela de atributos."""
        return [(sigla, getattr(self, campo)) for campo, sigla in ATRIBUTOS]

    @classmethod
    def por_tipo(cls, tipo=None):
        """Personagens de um tipo (PJ, PNJ, Antagonista), ou todos."""
        consulta = cls.query
        if tipo:
            consulta = consulta.filter_by(tipo=tipo)
        return consulta.order_by(cls.id).all()

    def __repr__(self):
        return f"<Personagem {self.id}: {self.nome}>"


class Habilidade(db.Model):
    """Perícia de um personagem (ex.: Ocultismo 45%)."""

    __tablename__ = "habilidade"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(60), nullable=False)
    valor = db.Column(db.Integer, nullable=False)

    personagem_id = db.Column(db.Integer, db.ForeignKey("personagem.id"), nullable=False)
    personagem = db.relationship("Personagem", back_populates="habilidades")

    def __repr__(self):
        return f"<Habilidade {self.id}: {self.nome} {self.valor}>"
