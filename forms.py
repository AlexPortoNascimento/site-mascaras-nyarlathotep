"""
forms.py — Formulários Flask-WTF do Portal da Campanha (Aula 06).

Cada formulário é uma classe que herda de FlaskForm. A proteção CSRF é
inserida no template com {{ form.hidden_tag() }}.
"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Regexp

EXTENSOES_IMAGEM = ["png", "jpg", "jpeg", "webp"]
MSG_IMAGEM = "Envie uma imagem PNG, JPG ou WEBP."


class LocalForm(FlaskForm):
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
