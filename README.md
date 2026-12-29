# MainTech

Sistema de gestao de manutencao industrial para acompanhar maquinas, equipamentos, falhas operacionais e indicadores em painel.

O projeto e dividido em duas partes:

- `Back`: API REST em Flask com banco SQLite.
- `front`: interface React com Vite, React Router e graficos com Recharts.

## Funcionalidades

- Cadastro, listagem, busca e exclusao de maquinas.
- Cadastro, listagem, busca e exclusao de equipamentos.
- Registro de falhas vinculadas a uma maquina ou a um equipamento.
- Edicao de falhas com descricao, tipo, gravidade, data e status.
- Historico de falhas resolvidas ou canceladas.
- Painel de controle com totais, status de maquinas/equipamentos e tendencia mensal de falhas.
- Atualizacao automatica de status para `PARADA` quando existe falha ativa em `ANALISE` ou `MANUTENCAO`.

## Telas

### Pagina inicial

![Pagina inicial](front/prints/home.jpg)

### Painel de controle

![Painel de controle](front/prints/painel-controle.jpg)

### Maquinas

![Lista de maquinas](front/prints/maquinas.jpg)

![Cadastro de maquina](front/prints/nova-maquina.jpg)

### Equipamentos

![Lista de equipamentos](front/prints/equipamentos.jpg)

![Cadastro de equipamento](front/prints/novo-equipamento.jpg)

### Falhas

![Lista de falhas](front/prints/falhas.jpg)

## Tecnologias

### Backend

- Python
- Flask
- Flask-CORS
- SQLite

### Frontend

- React
- Vite
- React Router DOM
- Recharts
- ESLint

## Estrutura

```text
MainTech-API/
|-- Back/
|   |-- main.py
|   |-- requirements.txt
|   `-- app/
|       |-- routes.py
|       |-- maquinas.py
|       |-- equipamentos.py
|       |-- falhas.py
|       |-- seed_maquinas.py
|       |-- seed_equipamentos.py
|       `-- dataBase/
|           |-- db.py
|           `-- app.db
`-- front/
    |-- package.json
    |-- vite.config.js
    |-- src/
    |   |-- App.jsx
    |   |-- main.jsx
    |   `-- pages/
    |-- css/
    |-- public/
    `-- prints/
```

## Requisitos

- Python 3.11 ou superior
- Node.js 20 ou superior
- npm

## Como Rodar

### 1. Backend

Entre na pasta do backend:

```bash
cd Back
```

Crie e ative um ambiente virtual:

```bash
python -m venv .venv
```

No Windows:

```bash
.\.venv\Scripts\activate
```

No Linux/macOS:

```bash
source .venv/bin/activate
```

Instale as dependencias:

```bash
pip install -r requirements.txt
```

O banco SQLite e as tabelas sao criados automaticamente na primeira execucao.

Opcionalmente, carregue dados iniciais:

```bash
python -m app.seed_maquinas
python -m app.seed_equipamentos
```

Inicie a API:

```bash
python main.py
```

A API ficara disponivel em:

```text
http://localhost:5000
```

### 2. Frontend

Em outro terminal, entre na pasta do frontend:

```bash
cd front
```

Instale as dependencias:

```bash
npm ci
```

Inicie o servidor de desenvolvimento:

```bash
npm run dev
```

Abra a URL exibida pelo Vite, geralmente:

```text
http://localhost:5173
```

## Rotas da Interface

| Rota | Descricao |
| --- | --- |
| `/` | Pagina inicial |
| `/controle` | Painel de controle e indicadores |
| `/maquinas` | Lista de maquinas |
| `/maquinas/nova` | Cadastro de maquina |
| `/equipamentos` | Lista de equipamentos |
| `/equipamentos/novo` | Cadastro de equipamento |
| `/falhas` | Lista de falhas ativas |
| `/falhas/nova` | Cadastro de falha |
| `/falhas/editar/:id` | Edicao de falha |
| `/falhas/historico` | Historico de falhas resolvidas/canceladas |

## Endpoints da API

### Maquinas

| Metodo | Endpoint | Descricao |
| --- | --- | --- |
| `GET` | `/maquinas` | Lista todas as maquinas |
| `POST` | `/maquinas` | Cadastra uma maquina |
| `DELETE` | `/maquinas/<id>` | Exclui uma maquina |

Exemplo de cadastro:

```json
{
  "nome": "Injetora Plastica 120T",
  "setor": "Injecao",
  "tipo": "Maquina",
  "status": "DISPONIVEL"
}
```

### Equipamentos

| Metodo | Endpoint | Descricao |
| --- | --- | --- |
| `GET` | `/equipamentos` | Lista todos os equipamentos |
| `POST` | `/equipamentos` | Cadastra um equipamento |
| `DELETE` | `/equipamentos/<id>` | Exclui um equipamento |

Exemplo de cadastro:

```json
{
  "nome": "Multimetro Digital",
  "setor": "Eletrica",
  "tipo": "Instrumento de Medicao",
  "status": "DISPONIVEL"
}
```

### Falhas

| Metodo | Endpoint | Descricao |
| --- | --- | --- |
| `GET` | `/falhas` | Lista falhas ativas |
| `GET` | `/falhas/historico` | Lista falhas resolvidas ou canceladas |
| `GET` | `/falhas/<id>` | Busca uma falha pelo ID |
| `POST` | `/falhas` | Cadastra uma falha |
| `PUT` | `/falhas/<id>` | Atualiza dados de uma falha |
| `PATCH` | `/falhas/<id>/status` | Atualiza apenas o status da falha |
| `DELETE` | `/falhas/<id>` | Remove uma falha |

Exemplo de cadastro vinculado a uma maquina:

```json
{
  "descricao": "Motor com aquecimento acima do normal",
  "tipo": "Mecanica",
  "gravidade": "Alta",
  "data_ocorrencia": "2026-05-31",
  "status": "ANALISE",
  "maquina_id": 1,
  "equipamento_id": null
}
```

Exemplo de cadastro vinculado a um equipamento:

```json
{
  "descricao": "Equipamento sem leitura no display",
  "tipo": "Eletrica",
  "gravidade": "Media",
  "data_ocorrencia": "2026-05-31",
  "status": "ANALISE",
  "maquina_id": null,
  "equipamento_id": 1
}
```

## Regras de Status

### Falhas

Status aceitos:

- `ANALISE`
- `MANUTENCAO`
- `RESOLVIDA`
- `CANCELADA`

Transicoes controladas pela rota `PATCH /falhas/<id>/status`:

- `ANALISE` pode ir para `MANUTENCAO`, `RESOLVIDA` ou `CANCELADA`.
- `MANUTENCAO` pode ir para `RESOLVIDA` ou `CANCELADA`.
- `RESOLVIDA` e `CANCELADA` sao estados finais.

### Maquinas

Status aceitos:

- `DISPONIVEL`
- `EM_USO`
- `PARADA`

Quando uma maquina possui falha ativa em `ANALISE` ou `MANUTENCAO`, o status dela e atualizado para `PARADA`. Quando nao existem falhas ativas, o status volta para `DISPONIVEL`.

### Equipamentos

Os equipamentos tambem ficam `PARADA` quando possuem falha ativa em `ANALISE` ou `MANUTENCAO`. Sem falhas ativas, voltam para `DISPONIVEL`.

## Banco de Dados

O banco usado pelo projeto e SQLite. As tabelas principais sao:

- `maquinas`
- `equipamentos`
- `falhas`

O arquivo do banco fica em:

```text
Back/app/dataBase/app.db
```

As tabelas sao criadas automaticamente ao iniciar a API (sem apagar dados existentes). O arquivo `app.db` nao e versionado: use os seeds para popular dados de exemplo. Para usar outro arquivo, defina `MAINTECH_DB_PATH`.

## Observacoes

- O frontend chama a API em `http://localhost:5000` por padrao (definido em `front/src/api.js`).
- Para usar outra URL de API, defina `VITE_API_URL` (veja `front/.env.example`). Variaveis do backend (`FLASK_DEBUG`, `FLASK_HOST`, `FLASK_PORT`, `CORS_ORIGINS`, `MAINTECH_DB_PATH`) estao em `Back/.env.example`; o CORS aceita apenas `http://localhost:5173` por padrao e o debug vem desligado.
- A API nao possui autenticacao: use apenas em ambiente local.
- Os scripts de seed ignoram tabelas que ja possuem dados.
- O backend possui testes automatizados com pytest (veja a secao Testes). O frontend ainda nao tem testes; o CI roda lint e build.

## Testes

Os testes do backend usam um banco SQLite temporario e nao alteram o seu `app.db`:

```bash
cd Back
pip install -r requirements-dev.txt
pytest
```

O workflow em `.github/workflows/ci.yml` executa os testes do backend e o lint/build do frontend a cada push ou pull request para `main`.

## Scripts Uteis

No frontend:

```bash
npm run dev
npm run build
npm run lint
npm run preview
```

No backend:

```bash
python main.py
pytest
python -m app.seed_maquinas
python -m app.seed_equipamentos
```
