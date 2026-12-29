import sqlite3

import pytest

from app import create_app
from app.dataBase.db import init_db

ORIGEM_PERMITIDA = "http://localhost:5173"

MAQUINA = {"nome": "Injetora 120T", "setor": "Injecao", "tipo": "Maquina", "status": "DISPONIVEL"}
EQUIPAMENTO = {"nome": "Multimetro", "setor": "Eletrica", "tipo": "Instrumento", "status": "DISPONIVEL"}
FALHA = {
    "descricao": "Motor aquecendo",
    "tipo": "Mecanica",
    "gravidade": "Alta",
    "data_ocorrencia": "2026-05-31",
    "status": "ANALISE",
}


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    caminho = tmp_path / "teste.db"
    monkeypatch.setenv("MAINTECH_DB_PATH", str(caminho))
    monkeypatch.delenv("CORS_ORIGINS", raising=False)
    monkeypatch.delenv("FLASK_DEBUG", raising=False)
    return caminho


@pytest.fixture
def app(db_path):
    return create_app()


@pytest.fixture
def client(app):
    return app.test_client()


def criar_maquina(client, **extra):
    resp = client.post("/maquinas", json={**MAQUINA, **extra})
    assert resp.status_code == 201
    return client.get("/maquinas").get_json()[-1]["id"]


def criar_falha(client, **extra):
    resp = client.post("/falhas", json={**FALHA, **extra})
    assert resp.status_code == 201, resp.get_json()
    return resp.get_json()["id"]


def status_maquina(client, maquina_id):
    return next(m["status"] for m in client.get("/maquinas").get_json() if m["id"] == maquina_id)


# ---------- Banco ----------

def test_init_db_cria_tabelas_e_nao_apaga_dados(client, db_path):
    criar_maquina(client)

    init_db()  # segunda execução não pode apagar nada

    with sqlite3.connect(db_path) as conn:
        tabelas = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        assert {"maquinas", "equipamentos", "falhas"} <= tabelas
        assert conn.execute("SELECT COUNT(*) FROM maquinas").fetchone()[0] == 1


# ---------- Máquinas e equipamentos ----------

def test_maquina_crud_basico(client):
    maquina_id = criar_maquina(client)

    assert client.get("/maquinas").get_json()[0]["nome"] == MAQUINA["nome"]
    assert client.delete(f"/maquinas/{maquina_id}").status_code == 200
    assert client.delete(f"/maquinas/{maquina_id}").status_code == 404
    assert client.get("/maquinas").get_json() == []


def test_maquina_duplicada_retorna_409(client):
    criar_maquina(client)
    assert client.post("/maquinas", json=MAQUINA).status_code == 409


def test_equipamento_crud_basico(client):
    assert client.post("/equipamentos", json=EQUIPAMENTO).status_code == 201

    lista = client.get("/equipamentos").get_json()
    assert len(lista) == 1 and lista[0]["status"] == "DISPONIVEL"

    assert client.delete(f"/equipamentos/{lista[0]['id']}").status_code == 200
    assert client.get("/equipamentos").get_json() == []


@pytest.mark.parametrize("payload", [
    {**MAQUINA, "nome": ""},                    # obrigatório
    {**MAQUINA, "nome": "x" * 101},             # limite de tamanho
    {**MAQUINA, "setor": 123},                  # tipo errado
    {**MAQUINA, "status": "INVALIDO"},          # status fora da lista
])
def test_maquina_validacao_rejeita_entrada_invalida(client, payload):
    resp = client.post("/maquinas", json=payload)
    assert resp.status_code == 400
    assert "erro" in resp.get_json()


def test_equipamento_rejeita_status_invalido_e_campo_ausente(client):
    assert client.post("/equipamentos", json={**EQUIPAMENTO, "status": "XXX"}).status_code == 400

    sem_tipo = {k: v for k, v in EQUIPAMENTO.items() if k != "tipo"}
    assert client.post("/equipamentos", json=sem_tipo).status_code == 400


@pytest.mark.parametrize("corpo", ["{malformado", "[1, 2, 3]", "null"])
def test_corpo_json_invalido_retorna_400(client, corpo):
    resp = client.post("/maquinas", data=corpo, content_type="application/json")
    assert resp.status_code == 400
    assert "erro" in resp.get_json()


# ---------- Falhas: validação ----------

@pytest.mark.parametrize("extra", [
    {"data_ocorrencia": "31/05/2026"},   # formato errado
    {"data_ocorrencia": "2026-02-30"},   # data inexistente
    {"descricao": "x" * 501},            # limite de tamanho
    {"gravidade": "   "},                # só espaços
])
def test_falha_validacao_rejeita_entrada_invalida(client, extra):
    maquina_id = criar_maquina(client)
    resp = client.post("/falhas", json={**FALHA, "maquina_id": maquina_id, **extra})
    assert resp.status_code == 400


def test_falha_exige_exatamente_um_vinculo_inteiro_e_existente(client):
    maquina_id = criar_maquina(client)

    assert client.post("/falhas", json=FALHA).status_code == 400                                   # nenhum
    assert client.post("/falhas", json={**FALHA, "maquina_id": maquina_id,
                                        "equipamento_id": 1}).status_code == 400                    # ambos
    assert client.post("/falhas", json={**FALHA, "maquina_id": str(maquina_id)}).status_code == 400 # string
    assert client.post("/falhas", json={**FALHA, "maquina_id": True}).status_code == 400            # bool
    assert client.post("/falhas", json={**FALHA, "maquina_id": 9999}).status_code == 400            # inexistente


def test_falha_put_valida_campos(client):
    falha_id = criar_falha(client, maquina_id=criar_maquina(client))

    assert client.put(f"/falhas/{falha_id}", json={"descricao": "  "}).status_code == 400
    assert client.put(f"/falhas/{falha_id}", json={"data_ocorrencia": "abc"}).status_code == 400
    assert client.put(f"/falhas/{falha_id}", json={"maquina_id": 1}).status_code == 400

    resp = client.put(f"/falhas/{falha_id}", json={"descricao": " Novo texto "})
    assert resp.status_code == 200
    assert resp.get_json()["descricao"] == "Novo texto"


# ---------- Máquina de estados e regra de negócio ----------

def test_transicao_valida_e_invalida_de_status(client):
    falha_id = criar_falha(client, maquina_id=criar_maquina(client))

    ok = client.patch(f"/falhas/{falha_id}/status", json={"status": "MANUTENCAO"})
    assert ok.status_code == 200 and ok.get_json()["status"] == "MANUTENCAO"

    client.patch(f"/falhas/{falha_id}/status", json={"status": "RESOLVIDA"})

    invalida = client.patch(f"/falhas/{falha_id}/status", json={"status": "ANALISE"})
    assert invalida.status_code == 400
    assert "Transição inválida" in invalida.get_json()["erro"]

    assert client.patch(f"/falhas/{falha_id}/status", json={"status": "NADA"}).status_code == 400
    assert client.patch("/falhas/9999/status", json={"status": "RESOLVIDA"}).status_code == 404


def test_maquina_fica_parada_com_falha_ativa_e_volta_ao_resolver(client):
    maquina_id = criar_maquina(client)
    assert status_maquina(client, maquina_id) == "DISPONIVEL"

    falha_id = criar_falha(client, maquina_id=maquina_id)
    assert status_maquina(client, maquina_id) == "PARADA"
    assert len(client.get("/falhas").get_json()) == 1

    client.patch(f"/falhas/{falha_id}/status", json={"status": "RESOLVIDA"})
    assert status_maquina(client, maquina_id) == "DISPONIVEL"
    assert client.get("/falhas").get_json() == []
    assert len(client.get("/falhas/historico").get_json()) == 1


def test_equipamento_com_falha_ativa_fica_parado_e_cancelar_libera(client):
    client.post("/equipamentos", json=EQUIPAMENTO)
    equipamento_id = client.get("/equipamentos").get_json()[0]["id"]

    falha_id = criar_falha(client, equipamento_id=equipamento_id)
    assert client.get("/equipamentos").get_json()[0]["status"] == "PARADA"

    client.patch(f"/falhas/{falha_id}/status", json={"status": "CANCELADA"})
    assert client.get("/equipamentos").get_json()[0]["status"] == "DISPONIVEL"


# ---------- Erros globais ----------

def test_rota_inexistente_retorna_404_em_json(client):
    resp = client.get("/nao-existe")
    assert resp.status_code == 404
    assert resp.is_json and "erro" in resp.get_json()


def test_erro_interno_retorna_500_json_sem_vazar_detalhes(app):
    @app.route("/boom")
    def boom():
        raise RuntimeError("segredo-interno")

    resp = app.test_client().get("/boom")

    assert resp.status_code == 500
    assert resp.get_json() == {"erro": "Erro interno do servidor"}
    corpo = resp.get_data(as_text=True)
    assert "segredo-interno" not in corpo and "Traceback" not in corpo


# ---------- CORS ----------

def test_cors_aceita_origem_padrao_e_rejeita_desconhecida(client):
    ok = client.get("/maquinas", headers={"Origin": ORIGEM_PERMITIDA})
    assert ok.headers.get("Access-Control-Allow-Origin") == ORIGEM_PERMITIDA

    negada = client.get("/maquinas", headers={"Origin": "http://evil.example"})
    assert "Access-Control-Allow-Origin" not in negada.headers
