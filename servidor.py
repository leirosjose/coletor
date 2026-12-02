from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def inicio():
        return {"mensagem": "servidor no ar"}

ultimas = {}

@app.post("/metricas")
def receber(dados: dict):
    ultimas[dados["maquina"]] = dados
    return {"ok": True}

@app.get("/maquinas")
def listar():
    return ultimas