# Portal da Campanha — Máscaras de Nyarlathotep

Aplicação Web em **Flask** de apoio à campanha de RPG *Máscaras de Nyarlathotep* (*Chamado de Cthulhu*, 7ª edição, ambientada em 1925). É a evolução do site estático do Trabalho 1: o conteúdo (locais, capítulos, sessões, personagens, habilidades e imagens) passou a ficar em um banco de dados SQLite e pode ser cadastrado, editado e removido pelo próprio site.

---

## Preâmbulo

| | |
|---|---|
| **Nome do grupo** | _(a definir)_ |
| **Componente** | Alexandre Porto do Nascimento |
| **Aplicação no PythonAnywhere** | _(link a preencher após a implantação)_ |
| **Código no GitHub** | https://github.com/AlexPortoNascimento/site-mascaras-nyarlathotep |

### Divisão de tarefas

O grupo tem um único integrante, responsável por todas as tarefas:

| Tarefa | Responsável |
|---|---|
| Estrutura do projeto, configuração (`config.py`, `.env`) e logging (`logs.py`) | Alexandre Porto do Nascimento |
| Models e banco de dados (`models.py`, `seed.py`, `dados_iniciais/`) | Alexandre Porto do Nascimento |
| Formulários Flask-WTF (`forms.py`) | Alexandre Porto do Nascimento |
| Rotas e regras da aplicação (`app.py`) | Alexandre Porto do Nascimento |
| Templates Jinja2, CSS e JavaScript (`templates/`, `static/`) | Alexandre Porto do Nascimento |
| Implantação no PythonAnywhere e documentação | Alexandre Porto do Nascimento |

### Requisitos do trabalho atendidos

| Requisito | Mínimo | Implementado |
|---|---|---|
| Rotas | 5 | 22 rotas (ver [Mapa de rotas](#mapa-de-rotas)) |
| Models | 3 | 6: `Imagem`, `Local`, `Capitulo`, `Sessao`, `Personagem`, `Habilidade` |
| Forms | 2 | 6: `LocalForm`, `PersonagemForm`, `HabilidadeForm`, `CapituloForm`, `SessaoForm`, `BuscaForm` |
| Log para debug | sim | `logs/app.log` com rotação (`RotatingFileHandler`) e `app.logger` nas rotas |

---

## Tecnologias

- **Python 3.13** e **Flask 3** (rotas, `request`, `redirect`/`url_for`, padrão PRG, `flash`)
- **Jinja2** (herança de templates com `extends`/`block`, `include` de partials, `for`/`if`)
- **Flask-WTF / WTForms** (formulários, validação, proteção CSRF com `CSRFProtect`, upload com `FileField`)
- **Flask-SQLAlchemy** com **SQLite** (models, relacionamentos 1:N, `cascade`, `Model.query`, `db.session`)
- **python-dotenv** (variáveis de ambiente no arquivo `.env`)
- **logging** do Python (`app.logger` e `RotatingFileHandler`)
- **Bootstrap 5.3** e **Bootstrap Icons** (arquivos locais em `static/vendor/`), HTML5, CSS3 e JavaScript puro

---

## Como executar localmente

```bash
# 1. Ambiente virtual
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 2. Dependências
pip install -r requirements.txt

# 3. Variáveis de ambiente
cp .env.example .env              # edite o .env e defina a SECRET_KEY
python -c "import secrets; print(secrets.token_hex(32))"   # gera uma chave

# 4. Executar
python app.py
```

Acesse **http://127.0.0.1:5000**. Na primeira execução, o banco `instance/portal.db` é criado (`db.create_all()`) e populado com os dados da campanha (`popula_banco()`). Para voltar aos dados originais, pare o servidor, apague `instance/portal.db` e execute de novo.

### Variáveis de ambiente (`.env`)

| Variável | Uso | Padrão |
|---|---|---|
| `APP_ENV` | `development` ou `production` | `development` |
| `SECRET_KEY` | assina a sessão e os tokens CSRF | obrigatória em produção |
| `DATABASE_URL` | endereço do banco | `sqlite:///portal.db` (arquivo em `instance/`) |
| `LOG_LEVEL` | nível mínimo do log | `DEBUG` em desenvolvimento, `INFO` em produção |

---

## Organização da aplicação

A aplicação segue a separação de responsabilidades em camadas (padrão MVC do Flask):

- **Model:** `models.py` (entidades) e o banco SQLite em `instance/`.
- **View:** `templates/` (HTML com Jinja2) e `static/` (CSS, JavaScript e bibliotecas).
- **Controller:** as rotas em `app.py`, que recebem a requisição, validam os formulários de `forms.py` e coordenam models e templates.

Regra de dependência: `app.py` importa `config.py`, `logs.py`, `models.py`, `forms.py` e `seed.py`; nenhum desses módulos importa o `app.py`, o que evita importações circulares. O objeto `db` é criado em `models.py` e ligado à aplicação com `db.init_app(app)`.

### Estrutura de diretórios

```
site-mascaras-nyarlathotep/
├── app.py                  # cria a aplicação, rotas, tratadores de erro e execução
├── config.py               # configurações por ambiente (lê o .env)
├── logs.py                 # configuração do logging (logs/app.log com rotação)
├── models.py               # db e os 6 models com relacionamentos
├── forms.py                # 6 formulários Flask-WTF
├── seed.py                 # carga inicial do banco a partir de dados_iniciais/
├── requirements.txt        # dependências do projeto
├── .env.example            # modelo das variáveis de ambiente (sem segredos)
├── .gitignore              # o que não vai para o Git
├── README.md               # este documento
│
├── dados_iniciais/         # conteúdo original da campanha, lido só pelo seed.py
│   ├── locais.json         #   7 países/locações e seus cultos
│   ├── capitulos.json      #   7 capítulos e as sessões de cada um
│   ├── personagens.json    #   8 personagens com atributos e habilidades
│   ├── resumos/            #   19 resumos de sessão em texto (.txt)
│   └── img/                #   avatares (personagens/) e mapas (mapas/)
│
├── templates/              # páginas HTML com Jinja2
│   ├── base.html           #   layout mestre: <head>, navbar, flash, footer, scripts
│   ├── partials/
│   │   ├── _navbar.html    #   navegação, link ativo por request.endpoint e busca
│   │   ├── _footer.html    #   rodapé com o ano atual
│   │   ├── _flash.html     #   mensagens de flash() (sucesso, aviso, erro)
│   │   └── _form_campo.html#   rótulo + campo + erros de um campo de formulário
│   ├── home.html           #   início: hero, contagem regressiva, destaques, rolador
│   ├── busca.html          #   resultados da busca
│   ├── 404.html, 413.html, 500.html   # páginas de erro
│   ├── mapas/              #   lista.html, detalhe.html, form.html (locais)
│   ├── personagens/        #   lista.html, detalhe.html (ficha), form.html
│   └── sessoes/            #   lista.html (accordion), detalhe.html, form.html, capitulo_form.html
│
├── static/                 # arquivos servidos como estão em /static/
│   ├── css/
│   │   ├── variables.css   #   paleta, fontes e "hooks" de background
│   │   └── style.css       #   estilos próprios (carregado após o Bootstrap)
│   ├── js/
│   │   ├── countdown.js    #   contagem regressiva até a próxima sessão
│   │   ├── dice-roller.js  #   rolador de dados
│   │   └── confirmar.js    #   confirmação antes de remover registros
│   └── vendor/             #   Bootstrap 5 e Bootstrap Icons (CSS, JS e fontes)
│
├── instance/               # (gerado, fora do Git) banco SQLite portal.db
└── logs/                   # (gerado, fora do Git) app.log
```

### Models e relacionamentos

```
Imagem 1 ── N Personagem (avatar)        Local 1 ── N Capitulo 1 ── N Sessao
Imagem 1 ── N Local (mapa)               Personagem 1 ── N Habilidade
```

| Model | Tabela | Campos principais | Observações |
|---|---|---|---|
| `Imagem` | `imagem` | `nome`, `mimetype`, `dados` (binário) | Avatares e mapas ficam no próprio banco e são entregues pela rota `/imagens/<id>`. |
| `Local` | `local` | `pais` (único), `cidade`, `icone`, `descricao`, `clima`, `culto_nome`, `culto_descricao`, `mapa_id` | Não pode ser removido enquanto tiver capítulos. |
| `Capitulo` | `capitulo` | `titulo`, `ordem`, `local_id` | `cascade="all, delete-orphan"`: remover o capítulo remove suas sessões. |
| `Sessao` | `sessao` | `data` (opcional), `titulo`, `resumo`, `capitulo_id` | Sem data = sessão "a confirmar". `Sessao.proxima()` alimenta a contagem regressiva. |
| `Personagem` | `personagem` | `nome`, `ocupacao`, `tipo` (PJ/PNJ/Antagonista), `status`, biografias, 8 atributos, `sanidade`, `pv`, `pm`, `avatar_id` | `Personagem.por_tipo()` é usada no filtro. Remover o personagem remove as habilidades e o avatar. |
| `Habilidade` | `habilidade` | `nome`, `valor`, `personagem_id` | Adicionada e removida na própria ficha. |

### Formulários (`forms.py`)

Todos herdam de `FormularioPortal` (um `FlaskForm` com as mensagens de validação em português, vindas das traduções do WTForms).

| Formulário | Campos | Validação |
|---|---|---|
| `LocalForm` | país, cidade, ícone, descrição, clima, culto, mapa (`FileField`) | `DataRequired`, `Length`, `Regexp` (ícone), `FileAllowed` (png, jpg, jpeg, webp) |
| `PersonagemForm` | nome, ocupação, tipo e status (`SelectField`), biografias, 8 atributos, sanidade, PV, PM, avatar | `InputRequired` + `NumberRange` nos números, `FileAllowed` no avatar |
| `HabilidadeForm` | nome, valor | valor entre 0 e 99 |
| `CapituloForm` | título, ordem, local (`SelectField` com opções do banco) | `coerce=int` |
| `SessaoForm` | título, data e hora (`DateTimeLocalField`, opcional), capítulo (`SelectField`), resumo | `Optional` na data |
| `BuscaForm` | termo `q` | enviado por GET, sem CSRF; mínimo de 2 caracteres |

### Mapa de rotas

Regra do projeto: **GET só lê**; tudo que altera dados usa **POST com token CSRF** e termina em `redirect` (padrão Post-Redirect-Get) com uma mensagem `flash()`.

| Rota | Método | Função | O que faz |
|---|---|---|---|
| `/` | GET | `index` | Início com destaques e contagem regressiva |
| `/imagens/<id>` | GET | `imagem` | Entrega uma imagem guardada no banco |
| `/mapas` | GET | `mapas` | Lista de locais |
| `/mapas/<id>` | GET | `detalhe_local` | Mapa, clima, culto e capítulos do local |
| `/mapas/novo` | GET, POST | `novo_local` | Cadastra um local (com upload do mapa) |
| `/mapas/<id>/editar` | GET, POST | `editar_local` | Edita um local (pode trocar o mapa) |
| `/mapas/<id>/deletar` | POST | `deletar_local` | Remove um local sem capítulos |
| `/personagens?tipo=` | GET | `personagens` | Lista, com filtro opcional por tipo |
| `/personagens/<id>` | GET | `detalhe_personagem` | Ficha completa |
| `/personagens/novo` | GET, POST | `novo_personagem` | Cadastra um personagem (com avatar) |
| `/personagens/<id>/editar` | GET, POST | `editar_personagem` | Edita a ficha |
| `/personagens/<id>/deletar` | POST | `deletar_personagem` | Remove o personagem, suas habilidades e o avatar |
| `/personagens/<id>/habilidades` | POST | `nova_habilidade` | Adiciona uma habilidade à ficha |
| `/habilidades/<id>/deletar` | POST | `deletar_habilidade` | Remove uma habilidade |
| `/sessoes?capitulo=` | GET | `sessoes` | Capítulos e sessões (abre o capítulo indicado) |
| `/sessoes/<id>` | GET | `detalhe_sessao` | Resumo completo da sessão |
| `/sessoes/nova?capitulo=` | GET, POST | `nova_sessao` | Registra uma sessão |
| `/sessoes/<id>/editar` | GET, POST | `editar_sessao` | Edita uma sessão |
| `/sessoes/<id>/deletar` | POST | `deletar_sessao` | Remove uma sessão |
| `/capitulos/novo?local=` | GET, POST | `novo_capitulo` | Cria um capítulo |
| `/capitulos/<id>/deletar` | POST | `deletar_capitulo` | Remove o capítulo e suas sessões |
| `/busca?q=` | GET | `busca` | Busca em personagens, locais e sessões |

Tratadores de erro: **404** (página não encontrada, registrada como WARNING), **413** (upload acima de 2 MB) e **500** (erro interno, registrado com o traceback).

### Logging

`logs.py` adiciona ao `app.logger` um `RotatingFileHandler` que grava em `logs/app.log` (até 100 KB por arquivo, 3 arquivos antigos guardados), no formato `data hora NÍVEL [app] mensagem`. O nível vem de `LOG_LEVEL`.

| Nível | O que é registrado |
|---|---|
| `DEBUG` | buscas realizadas e formulários de habilidade inválidos |
| `INFO` | aplicação iniciada, banco populado, criações e edições (com id e nome) |
| `WARNING` | remoções, remoção de local bloqueada, 404 e 413 |
| `ERROR` | falhas ao gravar no banco (com `rollback()`) e erros 500, com traceback |

```bash
tail -n 30 logs/app.log      # últimas linhas
tail -f logs/app.log         # acompanha em tempo real
grep -n ERROR logs/app.log   # só os erros
```

---

## Guia do usuário

A navegação fica na barra superior: **Início**, **Campanha** (Crônicas & Capítulos, Investigadores & Figuras), **Mundo** (Mapas & Locações, Linha do Tempo) e o campo de **busca**. Não há login: qualquer visitante pode consultar e alterar o conteúdo. Toda ação de cadastro, edição ou remoção mostra uma mensagem de confirmação no topo da página, e toda remoção pede confirmação antes de ser enviada.

### Início

- **Próxima Sessão:** contagem regressiva (dias, horas, minutos e segundos) até a próxima sessão com data futura cadastrada. O título da sessão leva ao resumo dela. Se não houver sessão futura, aparece "Nenhuma sessão agendada".
- **Destaques do Mundo:** o último capítulo jogado, um investigador em destaque e a próxima locação, cada um com um link para a página correspondente.
- **Rolador de Dados:** escolha o dado (d4 a d20) e a quantidade (1 a 20) e clique em **Rolar**. O resultado e as 10 últimas rolagens aparecem abaixo.

### Crônicas & Capítulos

- Os capítulos aparecem em um accordion, na ordem da campanha. O contador ao lado do título mostra quantas sessões têm data.
- Cada sessão mostra a data (ou "Data a confirmar") e o início do resumo. **Ler resumo completo** abre a página da sessão.
- **Nova sessão:** preencha título, data e hora (opcional), capítulo e resumo. Separe os parágrafos do resumo com uma linha em branco. Uma sessão com data futura passa a alimentar a contagem regressiva do Início.
- **Sessão neste capítulo:** abre o formulário com o capítulo já selecionado.
- Na página da sessão, use **Editar** ou **Remover**.
- **Novo capítulo:** informe título, local e ordem. **Remover capítulo** apaga o capítulo e todas as suas sessões.

### Investigadores & Figuras

- Use os filtros **Todos**, **Protagonistas (PJ)**, **Aliados (PNJ)** e **Antagonistas**. O filtro fica na URL (`/personagens?tipo=PJ`) e pode ser compartilhado.
- Clique em um card para abrir a ficha: biografia, Sanidade, PV, PM, tabela de atributos (valor, metade e 1/5) e habilidades.
- **Novo personagem:** preencha identificação, biografias, atributos (0 a 100), Sanidade (0 a 99), PV e PM e, opcionalmente, envie um avatar (PNG, JPG ou WEBP, até 2 MB).
- Na ficha, use **Editar** (enviar um novo avatar substitui o anterior) ou **Remover** (apaga também as habilidades e o avatar).
- **Habilidades:** no fim da ficha, informe nome e valor (0 a 99) e clique em **Adicionar**. O **×** ao lado de cada habilidade a remove.

### Mapas & Locações

- A lista mostra cada país com mapa, cidade, descrição e clima. **Ver locação** abre o detalhe com o mapa ampliado (clique nele para abrir em tamanho real), o culto residente e os capítulos ambientados ali.
- **Nova locação:** preencha país, cidade, ícone (nome de um [Bootstrap Icon](https://icons.getbootstrap.com/), por exemplo `bi-compass`), descrição, clima, culto e, opcionalmente, o mapa.
- No detalhe, use **Editar**, **Remover** ou **Novo capítulo aqui**. Um local que ainda tem capítulos não pode ser removido: remova antes os capítulos em Crônicas.

### Busca

Digite pelo menos 2 caracteres no campo da barra superior. A busca procura o termo no nome e na ocupação dos personagens, no país e na cidade dos locais e no título e no resumo das sessões, e agrupa os resultados por tipo.

---

## Implantação no PythonAnywhere

1. **Preparar e enviar o código:** confirme que `git status` não lista `.env`, `venv/`, `instance/` nem `logs/` e faça `git push`.
2. **Baixar o código** (Dashboard > Consoles > Bash):
   ```bash
   git clone https://github.com/AlexPortoNascimento/site-mascaras-nyarlathotep.git
   cd site-mascaras-nyarlathotep
   ```
3. **Criar o virtualenv e instalar as dependências:**
   ```bash
   mkvirtualenv --python=/usr/bin/python3.13 venv
   pip install -r requirements.txt
   ```
4. **Criar o web app:** aba Web > *Add a new web app* > **Manual configuration** > Python 3.13.
5. **Caminhos na aba Web** (troque `seuusuario` pelo seu usuário):
   - Source code e Working directory: `/home/seuusuario/site-mascaras-nyarlathotep`
   - Virtualenv: `/home/seuusuario/.virtualenvs/venv`
6. **Arquivo WSGI** (link *WSGI configuration file*): apague o conteúdo de exemplo e escreva:
   ```python
   import os
   import sys

   pasta = "/home/seuusuario/site-mascaras-nyarlathotep"
   if pasta not in sys.path:
       sys.path.insert(0, pasta)

   from dotenv import load_dotenv
   load_dotenv(os.path.join(pasta, ".env"))

   from app import app as application
   ```
7. **Criar o `.env` no servidor** (ele não vem do Git):
   ```bash
   cd ~/site-mascaras-nyarlathotep
   nano .env
   ```
   ```
   APP_ENV=production
   SECRET_KEY=cole-aqui-uma-chave-gerada
   LOG_LEVEL=INFO
   ```
8. **Arquivos estáticos** (aba Web > Static files): URL `/static/` → Directory `/home/seuusuario/site-mascaras-nyarlathotep/static`.
9. **Reload:** clique em *Reload* e acesse `https://seuusuario.pythonanywhere.com`. O banco `instance/portal.db` é criado e populado no primeiro acesso.

**Atualizar a aplicação:** `git pull` no console Bash (e `pip install -r requirements.txt` se as dependências mudarem), depois *Reload*.

**Onde ver erros:** aba Web > *Error log* (por exemplo, "Something went wrong") e `logs/app.log` na pasta do projeto.

---

## Personalização visual

As cores, fontes e imagens de fundo ficam em `static/css/variables.css`. Para usar uma imagem de fundo, coloque o arquivo em `static/img/backgrounds/` e troque `none` na variável correspondente (`--bg-hero`, `--bg-page-header`, `--bg-navbar`, `--bg-footer`, `--bg-textura-global`):

```css
--bg-hero: url('../img/backgrounds/hero.jpg');
```

---

## Créditos

- *Chamado de Cthulhu* e *Máscaras de Nyarlathotep* são marcas registradas da **Chaosium Inc.**
- H. P. Lovecraft (1890–1937), criador dos Mitos de Cthulhu.
- Campanha original escrita por Larry DiTillio e Lynn Willis.
