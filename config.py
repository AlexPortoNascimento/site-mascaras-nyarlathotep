"""
config.py — Configurações da aplicação, separadas por ambiente (Aula 09).

Os valores sensíveis (SECRET_KEY, DATABASE_URL) vêm de variáveis de ambiente,
carregadas do arquivo .env pela biblioteca python-dotenv.
"""

import os

from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    """Configuração base, compartilhada por todos os ambientes."""

    SECRET_KEY = os.environ.get("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///portal.db")

    LOG_DIR = os.path.join(BASE_DIR, "logs")
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")

    # Mensagens de validação do WTForms em português (traduções embutidas no WTForms)
    WTF_I18N_ENABLED = False

    # Tamanho máximo de upload (imagens de avatar e mapa): 2 MB
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024

    DEBUG = False
    TESTING = False


class DevelopmentConfig(Config):
    DEBUG = True
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "DEBUG")
    # Chave apenas para desenvolvimento local. Em produção, use o .env.
    SECRET_KEY = os.environ.get("SECRET_KEY", "chave-de-desenvolvimento")


class ProductionConfig(Config):
    DEBUG = False


class TestingConfig(Config):
    TESTING = True
    SECRET_KEY = "chave-de-teste"
    SQLALCHEMY_DATABASE_URI = "sqlite://"   # banco em memória
    WTF_CSRF_ENABLED = False
    LOG_DIR = os.path.join(BASE_DIR, "logs", "testes")


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
