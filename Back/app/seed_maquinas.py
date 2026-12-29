from app.maquinas import inserir_maquina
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


def seed_maquinas():

    if tabela_tem_dados("maquinas"):

        print("Seed ignorada: tabela 'maquinas' já possui dados.")

        return

    maquinas = [
        {"nome":"Injetora Plástica 120T","setor":"Injeção","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Injetora Plástica 300T","setor":"Injeção","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Injetora Plástica 500T","setor":"Injeção","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Extrusora de Filme 75mm","setor":"Extrusão","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Extrusora Monoscrew 90mm","setor":"Extrusão","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Extrusora Duplo Parafuso 120mm","setor":"Extrusão","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Torno CNC Ø500","setor":"Usinagem","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Centro de Usinagem 3 Eixos","setor":"Usinagem","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Centro de Usinagem 5 Eixos","setor":"Usinagem","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Fresadora Universal","setor":"Usinagem","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Retífica Cilíndrica","setor":"Usinagem","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Robot Paletizador 6 Eixos","setor":"Automação","tipo":"Sistema","status":"DISPONIVEL"},
        {"nome":"Linha Automática de Montagem","setor":"Automação","tipo":"Sistema","status":"DISPONIVEL"},
        {"nome":"Estação de Visão Industrial","setor":"Automação","tipo":"Equipamento","status":"DISPONIVEL"},
        {"nome":"Transportador de Correia 10m","setor":"Movimentação","tipo":"Equipamento","status":"DISPONIVEL"},
        {"nome":"Empilhadeira Elétrica 2T","setor":"Movimentação","tipo":"Veículo","status":"DISPONIVEL"},
        {"nome":"Pórtico Giratório 180°","setor":"Movimentação","tipo":"Equipamento","status":"DISPONIVEL"},
        {"nome":"Guindaste Monoviga 5T","setor":"Movimentação","tipo":"Equipamento","status":"DISPONIVEL"},
        {"nome":"Prensa Hidráulica 200T","setor":"Usinagem","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Calandra de Laminação 3 Rolos","setor":"Usinagem","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Sopradora de Garrafas 4 Cabeças","setor":"Sopro","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Sopradora PET 8 Cabeças","setor":"Sopro","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Sopradora de Jarras 2L","setor":"Sopro","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Torquímetro Automatizado","setor":"Automação","tipo":"Equipamento","status":"DISPONIVEL"},
        {"nome":"Transportador de Rolo 15m","setor":"Movimentação","tipo":"Equipamento","status":"DISPONIVEL"},
        {"nome":"Mesa Rotativa Indexadora","setor":"Automação","tipo":"Equipamento","status":"DISPONIVEL"},
        {"nome":"Separador Magnético Industrial","setor":"Automação","tipo":"Equipamento","status":"DISPONIVEL"},
        {"nome":"Cortadora a Laser 4000W","setor":"Usinagem","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Laser de Corte e Gravação","setor":"Usinagem","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Cabine de Pintura Automatizada","setor":"Automação","tipo":"Sistema","status":"DISPONIVEL"},
        {"nome":"Sistema de Visão 3D","setor":"Automação","tipo":"Equipamento","status":"DISPONIVEL"},
        {"nome":"Extrusora de Tubos 150mm","setor":"Extrusão","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Injetora Vertical 80T","setor":"Injeção","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Injetora Horizontal 250T","setor":"Injeção","tipo":"Máquina","status":"DISPONIVEL"},
        {"nome":"Elevador de Paletes","setor":"Movimentação","tipo":"Equipamento","status":"DISPONIVEL"},
        {"nome":"Braço Robótico Pick & Place","setor":"Automação","tipo":"Sistema","status":"DISPONIVEL"},
        {"nome":"Prensa Excêntrica 100T","setor":"Usinagem","tipo":"Máquina","status":"DISPONIVEL"}
    ]

    inseridos = 0

    for maquina in maquinas:

        resp = inserir_maquina(**maquina)

        if isinstance(resp, int):

            inseridos += 1

        else:

            print(resp)

    print(f"{inseridos} máquinas inseridas com sucesso.")


if __name__ == "__main__":
    init_db()
    seed_maquinas()
