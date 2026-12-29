# app/seed_equipamentos.py
from app.equipamentos import inserir_equipamento
from app.dataBase.db import get_connection, init_db

TABELAS_PERMITIDAS = {"maquinas", "equipamentos"}

def tabela_tem_dados(nome_tabela: str) -> bool:
    if nome_tabela not in TABELAS_PERMITIDAS:
        raise ValueError(f"Tabela inválida: {nome_tabela}")

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {nome_tabela}")
        return cursor.fetchone()[0] > 0
    finally:
        conn.close()

def seed_equipamentos():
    if tabela_tem_dados("equipamentos"):
        print("já tem dados.")
        return

    equipamentos = [

  {"nome":"Chave de Fenda Isolada","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Chave Phillips Isolada","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Chave Torx","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Chave Combinada","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Chave Allen","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Chave Ajustável","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Martelo de Aço","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Martelo de Borracha","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Alicate Universal","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Alicate de Corte","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Alicate de Ponta","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Alicate Crimpador","setor":"Elétrica","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Serra Copo","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Lima Manual","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Soprador Térmico","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  
  {"nome":"Furadeira Elétrica","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Parafusadeira Elétrica","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Chave de Impacto","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Esmerilhadeira","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},
  {"nome":"Serra Mármore","setor":"Manutenção","tipo":"Ferramenta","status":"DISPONIVEL"},

  {"nome":"Multímetro Digital","setor":"Elétrica","tipo":"Instrumento de Medição","status":"DISPONIVEL"},
  {"nome":"Alicate Amperímetro","setor":"Elétrica","tipo":"Instrumento de Medição","status":"DISPONIVEL"},
  {"nome":"Detector de Tensão","setor":"Elétrica","tipo":"Instrumento de Medição","status":"DISPONIVEL"},
  {"nome":"Megômetro","setor":"Elétrica","tipo":"Instrumento de Medição","status":"DISPONIVEL"},
  {"nome":"Testador de Continuidade","setor":"Elétrica","tipo":"Instrumento de Medição","status":"DISPONIVEL"},
  {"nome":"Osciloscópio","setor":"Elétrica","tipo":"Instrumento de Medição","status":"DISPONIVEL"},
  {"nome":"Medidor de Temperatura","setor":"Elétrica","tipo":"Instrumento de Medição","status":"DISPONIVEL"},

  {"nome":"Fonte de Alimentação Ajustável","setor":"Elétrica","tipo":"Equipamento","status":"DISPONIVEL"},
  {"nome":"Estabilizador","setor":"Elétrica","tipo":"Equipamento","status":"DISPONIVEL"},
  {"nome":"Nobreak","setor":"Elétrica","tipo":"Equipamento","status":"DISPONIVEL"},
  {"nome":"Extensão Elétrica","setor":"Manutenção","tipo":"Equipamento","status":"DISPONIVEL"},
  {"nome":"Fita Isolante","setor":"Elétrica","tipo":"Equipamento","status":"DISPONIVEL"},
  {"nome":"Luvas Isolantes","setor":"Elétrica","tipo":"Equipamento","status":"DISPONIVEL"},
  {"nome":"Suporte de Ferramentas","setor":"Manutenção","tipo":"Equipamento","status":"DISPONIVEL"}

    ]
    for e in equipamentos:
        inserir_equipamento(**e)

    print("Seed de equipamentos concluído.")

if __name__ == "__main__":
    init_db()
    seed_equipamentos()
