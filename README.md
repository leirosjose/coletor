# coletor

Agente que coleta métricas do sistema operacional e envia para um servidor central por REST.

## Arquitetura

    agente (Python)  --POST /metricas-->  servidor (FastAPI)  -->  PostgreSQL (Docker)
                                                ^
                     navegador  --GET /maquinas-+

- **agent.py**: lê CPU, memória, disco e os 5 processos que mais usam memória (psutil). Uma thread coleta a cada 5 segundos e outra envia, ligadas por uma fila. Se o servidor cair, as leituras ficam na fila e são reenviadas quando ele voltar.
- **servidor.py**: recebe as leituras, grava no PostgreSQL e devolve a leitura mais recente de cada máquina.
- **deploy/coletor-agente.service**: roda o agente como serviço do systemd numa VM Linux, com início no boot e reinício automático.

## Como rodar

    docker compose up -d
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    uvicorn servidor:app --host 0.0.0.0 --port 8000

Em outro terminal:

    python agent.py

Para enviar a outro servidor, defina a variável `SERVIDOR`:

    SERVIDOR=http://IP_DO_SERVIDOR:8000/metricas python agent.py

Leituras em `http://localhost:8000/maquinas`.

## Testes de falha feitos

- Servidor desligado por 30 segundos: a fila do agente chegou a 6 leituras e nenhuma se perdeu.
- Processo do agente morto com `kill -9`: o systemd reiniciou em 5 segundos.
- VM reiniciada: o agente subiu sozinho no boot.

## Limitações

- A fila fica em memória: se o agente morrer, as leituras pendentes se perdem.
- Sem autenticação nem TLS entre agente e servidor.