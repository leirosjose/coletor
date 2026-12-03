import psutil
import socket
import time
import json
import requests
import threading
import queue
import os
SERVIDOR = os.environ.get("SERVIDOR", "http://localhost:8000/metricas")
fila = queue.Queue()
from datetime import datetime

def coletar():
    processos = []

    for processo in psutil.process_iter(
        ["pid", "name", "memory_info"]
    ):
        try:
            info = processo.info
            if info["memory_info"] is None:
                continue

            processos.append({
                "pid": info["pid"],
                "nome": info["name"],
                "memoria_mb": round(
                    info["memory_info"].rss / 1024**2, 2
                )
            })

        except (psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess):
            continue

    processos.sort(
            key=lambda p: p["memoria_mb"],
            reverse=True
        )

    return {
            "maquina": socket.gethostname(),
            "horario": datetime.now().astimezone().isoformat(),
            "cpu": psutil.cpu_percent(interval=1),
            "memoria": psutil.virtual_memory().percent,
            "disco": psutil.disk_usage("/").percent,
            "processos": processos[:5]
        }



def laco_coleta():
    while True:
        fila.put(coletar())
        time.sleep(5)


def laco_envio():
    while True:
        dados = fila.get()
        while True:
            try:
                resposta = requests.post(SERVIDOR, json=dados, timeout=5)
                print(dados["horario"], "enviado, status", resposta.status_code, "| na fila:", fila.qsize())
                break
            except requests.exceptions.RequestException:
                print(dados["horario"], "falhou, nova tentativa em 5s | na fila:", fila.qsize())
                time.sleep(5)    

if __name__ == "__main__":
    print("Agente de monitoramento iniciado.")

    threading.Thread(target=laco_coleta, daemon=True).start()
    threading.Thread(target=laco_envio, daemon=True).start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nAgente encerrado.")    