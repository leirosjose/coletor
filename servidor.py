import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from fastapi import FastAPI

BANCO = "postgresql://coletor:coletor@localhost:5433/coletor"

app = FastAPI()


def conectar():
    return psycopg.connect(BANCO, row_factory=dict_row)


with conectar() as conexao:
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS leituras (
            id SERIAL PRIMARY KEY,
            maquina TEXT NOT NULL,
            horario TIMESTAMPTZ NOT NULL,
            cpu REAL,
            memoria REAL,
            disco REAL,
            processos JSONB
        )
    """)


@app.get("/")
def inicio():
    return {"mensagem": "servidor no ar"}


@app.post("/metricas")
def receber(dados: dict):
    with conectar() as conexao:
        conexao.execute(
            """
            INSERT INTO leituras (maquina, horario, cpu, memoria, disco, processos)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                dados["maquina"],
                dados["horario"],
                dados["cpu"],
                dados["memoria"],
                dados["disco"],
                Jsonb(dados["processos"]),
            ),
        )
    return {"ok": True}


@app.get("/maquinas")
def listar():
    with conectar() as conexao:
        return conexao.execute(
            """
            SELECT DISTINCT ON (maquina) maquina, horario, cpu, memoria, disco, processos
            FROM leituras
            ORDER BY maquina, horario DESC
            """
        ).fetchall()