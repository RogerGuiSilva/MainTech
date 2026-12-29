<div align="center">

# MAINTECH

**Painel industrial para gestão de manutenção: máquinas, equipamentos e falhas operacionais.**

[![CI](https://github.com/RogerGuiSilva/MainTech/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/RogerGuiSilva/MainTech/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-7-646CFF?logo=vite&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)

![Página inicial do MainTech](front/prints/home.jpg)

</div>

## Problema e solução

Em um ambiente industrial, saber **quais ativos estão parados, por quê e há quanto tempo** costuma depender de planilhas e mensagens soltas. O MainTech centraliza esse controle:

- cada **falha** é registrada e vinculada a uma máquina **ou** a um equipamento;
- o ciclo de vida da falha segue uma **máquina de estados** (análise, manutenção, resolvida, cancelada);
- o **status do ativo é derivado das falhas ativas**: ele fica `PARADA` enquanto houver falha aberta e volta a `DISPONIVEL` quando todas forem encerradas;
- um **painel de controle** resume totais, status e a tendência mensal de falhas.

## Funcionalidades

- Cadastro, listagem, busca e exclusão de máquinas e de equipamentos.
- Registro, edição e exclusão de falhas, com tipo, gravidade, data de ocorrência e status.
- Histórico de falhas resolvidas ou canceladas.
- Atualização automática do status do ativo conforme as falhas ativas.
- Painel de controle com indicadores, gráficos de status e tendência mensal (Recharts).
- API REST com validação de entrada e erros padronizados em JSON.

## Capturas de tela

| Painel de controle | Falhas ativas |
| :---: | :---: |
| ![Painel de controle](front/prints/painel-controle.jpg) | ![Lista de falhas](front/prints/falhas.jpg) |

| Máquinas | Equipamentos |
| :---: | :---: |
| ![Lista de máquinas](front/prints/maquinas.jpg) | ![Lista de equipamentos](front/prints/equipamentos.jpg) |

| Nova máquina | Novo equipamento |
| :---: | :---: |
| ![Cadastro de máquina](front/prints/nova-maquina.jpg) | ![Cadastro de equipamento](front/prints/novo-equipamento.jpg) |

## Arquitetura

```mermaid
flowchart LR
    U["Navegador"] --> F

    subgraph F["Frontend: React 19 + Vite (porta 5173)"]
        direction TB
        P["Páginas (React Router)"] --> A["api.js: apiFetch (VITE_API_URL)"]
    end

    A -- "HTTP / JSON" --> S

    subgraph S["Backend: Flask (porta 5000)"]
        direction TB
        C["create_app: CORS, handlers de erro, init_db"] --> R["routes.py: rotas, validação e regras de status"]
        R --> M["maquinas.py, equipamentos.py, falhas.py: inserções"]
        R --> D["dataBase/db.py: get_connection"]
        M --> D
    end

    D --> DB[("SQLite: app.db")]
    SEED["seed_maquinas.py, seed_equipamentos.py"] -.-> M
```

- O `create_app()` configura o CORS, registra os *handlers* de erro (respostas JSON), fecha as conexões SQLite ao fim de cada requisição e cria as tabelas na inicialização, sem apagar dados.
- As regras de status ficam em `routes.py`. Os módulos `maquinas.py`, `equipamentos.py` e `falhas.py` fazem as inserções, e os *seeds* os reutilizam.
- O frontend acessa a API somente por `front/src/api.js`.

## Tecnologias

| Camada | Tecnologias |
| --- | --- |
| Backend | Python 3.11, Flask, Flask-CORS, SQLite (`sqlite3`) |
| Frontend | React 19, Vite, React Router, Recharts, ESLint |
| Qualidade | pytest, GitHub Actions |

## Instalação e execução

**Requisitos:** Python 3.11+, Node.js 20.19+ ou 22.12+ (exigência do Vite) e npm.

### Backend

```bash
cd Back
python -m venv .venv
```

Ative o ambiente virtual: no Windows, `.\.venv\Scripts\activate`; no Linux/macOS, `source .venv/bin/activate`. Depois:

```bash
pip install -r requirements.txt
python -m app.seed_maquinas        # opcional: dados de exemplo
python -m app.seed_equipamentos    # opcional: dados de exemplo
python main.py
```

A API fica em `http://localhost:5000`. O banco `Back/app/dataBase/app.db` é criado automaticamente na primeira execução e não é versionado.

### Frontend

Em outro terminal:

```bash
cd front
npm ci
npm run dev
```

Abra `http://localhost:5173`.

### Configuração (opcional)

| Variável | Onde | Padrão | Função |
| --- | --- | --- | --- |
| `FLASK_DEBUG` | Backend | `false` | Ativa o modo debug do Flask (somente uso local). |
| `FLASK_HOST` / `FLASK_PORT` | Backend | `127.0.0.1` / `5000` | Endereço da API. |
| `CORS_ORIGINS` | Backend | `http://localhost:5173` | Origens permitidas, separadas por vírgula. |
| `MAINTECH_DB_PATH` | Backend | `Back/app/dataBase/app.db` | Caminho do arquivo SQLite. |
| `VITE_API_URL` | Frontend | `http://localhost:5000` | URL base da API. |

Os exemplos estão em `Back/.env.example` e `front/.env.example`. O Flask não lê arquivos `.env` automaticamente: exporte as variáveis no terminal.

## Regras de negócio

### Falhas

Status: `ANALISE`, `MANUTENCAO`, `RESOLVIDA` e `CANCELADA`.

```mermaid
stateDiagram-v2
    [*] --> ANALISE
    ANALISE --> MANUTENCAO
    ANALISE --> RESOLVIDA
    ANALISE --> CANCELADA
    MANUTENCAO --> RESOLVIDA
    MANUTENCAO --> CANCELADA
    RESOLVIDA --> [*]
    CANCELADA --> [*]
```

- `RESOLVIDA` e `CANCELADA` são estados finais.
- A mesma regra vale para `PATCH /falhas/<id>/status` e para `PUT /falhas/<id>` (quando o `status` muda). Uma transição inválida retorna `400` com a lista de status permitidos e **nada é gravado**, nem os outros campos enviados no mesmo `PUT`. Editar os demais campos não exige alterar o status.
- A tela de edição mostra somente os status permitidos a partir do status atual.
- Toda falha pertence a **exatamente uma** máquina **ou** um equipamento. O vínculo não pode ser alterado depois do cadastro.
- Falhas em `ANALISE` ou `MANUTENCAO` são **ativas** (`GET /falhas`). As demais aparecem em `GET /falhas/historico`.

### Status dos ativos

- **Máquinas** aceitam `DISPONIVEL`, `EM_USO` e `PARADA`. Com falha ativa ficam `PARADA`; sem falhas ativas voltam a `DISPONIVEL`.
- **Equipamentos** usam a mesma regra, calculada na listagem a partir das falhas ativas.
- Ao excluir uma máquina ou um equipamento, as falhas dele são **mantidas**, sem vínculo (veja Limitações).

### Validação de entrada

| Campo | Regra |
| --- | --- |
| Corpo da requisição | Deve ser um objeto JSON. |
| `nome` | Texto obrigatório, até 100 caracteres. Único entre máquinas e entre equipamentos (409 se repetido). |
| `setor`, `tipo` | Texto obrigatório, até 50 caracteres. |
| `gravidade` | Texto obrigatório, até 30 caracteres. |
| `descricao` | Texto obrigatório, até 500 caracteres. |
| `data_ocorrencia` | Data válida no formato `AAAA-MM-DD`. |
| `maquina_id` / `equipamento_id` | Inteiro de um registro existente; informe apenas um dos dois. |
| `status` | Um dos valores aceitos para a entidade. |

Textos recebem `strip`. Erros retornam `{"erro": "mensagem"}` com os códigos 400, 404, 405, 409 ou 500. O erro 500 nunca expõe detalhes internos fora do modo debug.

## API

### Máquinas e equipamentos

| Método | Endpoint | Descrição |
| --- | --- | --- |
| `GET` | `/maquinas`, `/equipamentos` | Lista os registros. |
| `POST` | `/maquinas`, `/equipamentos` | Cadastra (`nome`, `setor`, `tipo`, `status`). |
| `DELETE` | `/maquinas/<id>`, `/equipamentos/<id>` | Exclui o registro. |

### Falhas

| Método | Endpoint | Descrição |
| --- | --- | --- |
| `GET` | `/falhas` | Lista as falhas ativas. |
| `GET` | `/falhas/historico` | Lista as falhas resolvidas ou canceladas. |
| `GET` | `/falhas/<id>` | Busca uma falha. |
| `POST` | `/falhas` | Cadastra uma falha. |
| `PUT` | `/falhas/<id>` | Atualiza `descricao`, `tipo`, `gravidade`, `data_ocorrencia` e `status` (respeitando as transições). |
| `PATCH` | `/falhas/<id>/status` | Altera o status aplicando a máquina de estados. |
| `DELETE` | `/falhas/<id>` | Remove a falha. |

Exemplo de `POST /falhas`:

```json
{
  "descricao": "Motor com aquecimento acima do normal",
  "tipo": "Mecânica",
  "gravidade": "Alta",
  "data_ocorrencia": "2026-05-31",
  "status": "ANALISE",
  "maquina_id": 1
}
```

## Rotas da interface

| Rota | Tela |
| --- | --- |
| `/` | Página inicial |
| `/controle` | Painel de controle |
| `/maquinas`, `/maquinas/nova` | Lista e cadastro de máquinas |
| `/equipamentos`, `/equipamentos/novo` | Lista e cadastro de equipamentos |
| `/falhas`, `/falhas/nova`, `/falhas/editar/:id` | Falhas ativas, cadastro e edição |
| `/falhas/historico` | Histórico de falhas |

## Testes e integração contínua

```bash
cd Back
pip install -r requirements-dev.txt
pytest
```

A suíte do backend tem **42 testes** (13 deles cobrem a consistência entre `PUT` e `PATCH`) com o *test client* do Flask e um SQLite temporário em cada teste (o seu `app.db` não é tocado). Ela cobre inicialização do banco, validação de entrada, a máquina de estados, a regra de status dos ativos, integridade com chaves estrangeiras, tratamento de erros em JSON e CORS.

O frontend **não possui testes funcionais**. No CI ele passa por verificação estática (ESLint) e por compilação (`npm run build`), o que garante apenas que o código é válido e compila.

O workflow [`ci.yml`](.github/workflows/ci.yml) roda em push e pull request para a `main`, em duas jobs independentes:

| Job | Etapas |
| --- | --- |
| Backend (Ubuntu, Python 3.11) | `pip install -r requirements-dev.txt`, `pip check`, `pytest` |
| Frontend (Ubuntu, Node 22) | `npm ci`, `npm run lint`, `npm run build` |

**Execução confirmada:** a [execução 52552522025](https://github.com/RogerGuiSilva/MainTech/actions/runs/52552522025), no commit `5511a7d`, concluiu com sucesso nas duas jobs, sem avisos de depreciação do Node 20 e com as ações em `@v6`. No backend, o `pip check` e o `pytest` passaram (a suíte tem 42 testes). No frontend, o `npm ci`, o ESLint e o *build* do React passaram. Na execução anterior ([52455046298](https://github.com/RogerGuiSilva/MainTech/actions/runs/52455046298), commit `7cafd90`) a suíte tinha 24 testes.

## Limitações

- **A API não tem autenticação nem autorização.** Ela foi feita para **uso local** e não deve ser exposta na internet.
- O banco é um único arquivo SQLite, sem migrações versionadas.
- **Falhas órfãs:** excluir uma máquina ou um equipamento mantém as falhas dele, mas sem vínculo. Isso preserva o histórico, porém uma falha ainda ativa deixa de pertencer a qualquer ativo e continua listada em `/falhas`.
- **`EM_USO`:** nenhuma tela ou rota atribui esse status depois do cadastro, e o status da máquina é recalculado a partir das falhas. Quando uma máquina não tem falhas ativas, o recálculo grava `DISPONIVEL`, inclusive sobre `EM_USO` definido diretamente pela API.
- `tipo` e `gravidade` são texto livre.
- A API não tem paginação.
- O frontend usa `alert()` para mensagens e não possui testes funcionais.

## Estrutura do repositório

```text
MainTech/
├── .github/workflows/ci.yml
├── Back/
│   ├── main.py
│   ├── requirements.txt / requirements-dev.txt
│   ├── pytest.ini
│   ├── tests/test_api.py
│   └── app/
│       ├── __init__.py          # create_app, CORS, handlers de erro
│       ├── routes.py            # rotas, validação e regras de status
│       ├── maquinas.py / equipamentos.py / falhas.py
│       ├── seed_maquinas.py / seed_equipamentos.py
│       └── dataBase/db.py       # conexão e criação das tabelas
└── front/
    ├── package.json / vite.config.js
    ├── css/style.css
    ├── prints/                  # capturas de tela
    └── src/
        ├── api.js
        ├── App.jsx / main.jsx
        └── pages/
```
