"""
logs.py — Configuração do logging da aplicação (Aula 09).

As mensagens vão para o terminal (padrão do Flask) e também para o arquivo
logs/app.log, com rotação para que ele não cresça indefinidamente.
"""

import logging
import os
from logging.handlers import RotatingFileHandler


def configura_logging(app):
    os.makedirs(app.config["LOG_DIR"], exist_ok=True)

    formato = logging.Formatter(
        "%(asctime)s %(levelname)-8s [%(name)s] %(message)s"
    )

    arquivo = RotatingFileHandler(
        os.path.join(app.config["LOG_DIR"], "app.log"),
        maxBytes=100_000,
        backupCount=3,
        encoding="utf-8",
    )
    arquivo.setFormatter(formato)

    app.logger.addHandler(arquivo)
    app.logger.setLevel(app.config["LOG_LEVEL"])
