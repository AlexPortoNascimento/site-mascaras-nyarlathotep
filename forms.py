"""
forms.py — Formulários Flask-WTF do Portal da Campanha (Aula 06).

Cada formulário é uma classe que herda de FlaskForm. A proteção CSRF é
inserida no template com {{ form.hidden_tag() }}.
"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import DateTimeLocalField, IntegerField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, InputRequired, Length, NumberRange, Optional, Regexp

from models import STATUS_PERSONAGEM, TIPOS_PERSONAGEM

EXTENSOES_IMAGEM = ["png", "jpg", "jpeg", "webp"]
MSG_IMAGEM = "Envie uma imagem PNG, JPG ou WEBP."


class FormularioPortal(FlaskForm):
    """Base de todos os formulários: mensagens de validação em português,
    usando as traduções que já vêm com o WTForms (ver WTF_I18N_ENABLED no config.py)."""

    class Meta:
        locales = ["pt_BR", "pt"]


def campo_numero(rotulo, minimo, maximo, padrao):
    """IntegerField obrigatório dentro de um intervalo (InputRequired aceita o valor 0)."""
    return IntegerField(
        rotulo,
        default=padrao,
        validators=[InputRequired(message="Informe um número."), NumberRange(min=minimo, max=maximo)],
    )


class LocalForm(FormularioPortal):
    pais = StringField("País", validators=[DataRequired(), Length(max=60)])
    cidade = StringField("Cidade", validators=[DataRequired(), Length(max=80)])
    icone = StringField(
        "Ícone (Bootstrap Icons)",
        default="bi-geo-alt",
        validators=[
            DataRequired(),
            Length(max=40),
            Regexp(r"^bi-[a-z0-9-]+$", message="Use o nome de um ícone, ex.: bi-compass."),
        ],
    )
    descricao = TextAreaField("Descrição", validators=[DataRequired(), Length(max=2000)], render_kw={"rows": 5})
    clima = TextAreaField("Clima", validators=[DataRequired(), Length(max=1000)], render_kw={"rows": 3})
    culto_nome = StringField("Nome do culto", validators=[DataRequired(), Length(max=120)])
    culto_descricao = TextAreaField(
        "Descrição do culto", validators=[DataRequired(), Length(max=2000)], render_kw={"rows": 4}
    )
    arquivo_mapa = FileField("Mapa (imagem)", validators=[FileAllowed(EXTENSOES_IMAGEM, MSG_IMAGEM)])
    enviar = SubmitField("Salvar")


class PersonagemForm(FormularioPortal):
    nome = StringField("Nome", validators=[DataRequired(), Length(max=80)])
    ocupacao = StringField("Ocupação", validators=[DataRequired(), Length(max=120)])
    tipo = SelectField("Tipo", choices=TIPOS_PERSONAGEM)
    status = SelectField("Status", choices=STATUS_PERSONAGEM)
    bio_curta = TextAreaField(
        "Biografia curta (aparece no card)",
        validators=[DataRequired(), Length(max=500)],
        render_kw={"rows": 3},
    )
    bio_completa = TextAreaField(
        "Biografia completa (aparece na ficha)",
        validators=[DataRequired(), Length(max=3000)],
        render_kw={"rows": 6},
    )

    # Atributos de Chamado de Cthulhu 7ª edição (mesmos nomes do model)
    forca = campo_numero("FOR", 0, 100, 50)
    constituicao = campo_numero("CON", 0, 100, 50)
    tamanho = campo_numero("TAM", 0, 100, 50)
    destreza = campo_numero("DES", 0, 100, 50)
    aparencia = campo_numero("APA", 0, 100, 50)
    inteligencia = campo_numero("INT", 0, 100, 50)
    poder = campo_numero("POD", 0, 100, 50)
    educacao = campo_numero("EDU", 0, 100, 50)

    sanidade = campo_numero("Sanidade", 0, 99, 50)
    pv = campo_numero("PV", 0, 999, 10)
    pm = campo_numero("PM", 0, 999, 10)

    arquivo_avatar = FileField("Avatar (imagem)", validators=[FileAllowed(EXTENSOES_IMAGEM, MSG_IMAGEM)])
    enviar = SubmitField("Salvar")


class HabilidadeForm(FormularioPortal):
    nome = StringField("Habilidade", validators=[DataRequired(), Length(max=60)])
    valor = campo_numero("Valor (%)", 0, 99, 50)
    enviar = SubmitField("Adicionar")


class CapituloForm(FormularioPortal):
    titulo = StringField("Título do capítulo", validators=[DataRequired(), Length(max=120)])
    ordem = campo_numero("Ordem na campanha", 0, 999, 1)
    local_id = SelectField("Local", coerce=int)    # opções vindas do banco, definidas na rota
    enviar = SubmitField("Salvar")


class SessaoForm(FormularioPortal):
    titulo = StringField("Título", validators=[DataRequired(), Length(max=120)])
    data = DateTimeLocalField(
        "Data e hora",
        format="%Y-%m-%dT%H:%M",
        validators=[Optional()],
        description="Deixe em branco se a sessão ainda não tem data definida.",
    )
    capitulo_id = SelectField("Capítulo", coerce=int)    # opções vindas do banco, definidas na rota
    resumo = TextAreaField(
        "Resumo",
        validators=[Length(max=20000)],
        render_kw={"rows": 12},
        description="Separe os parágrafos com uma linha em branco.",
    )
    enviar = SubmitField("Salvar")


class BuscaForm(FormularioPortal):
    """Busca enviada por GET (só lê dados), por isso sem token CSRF."""

    class Meta:
        csrf = False

    q = StringField("Buscar", validators=[DataRequired(), Length(min=2, max=80)])
