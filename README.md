# UFG_Especializacao_API

API de estudo em FastAPI da disciplina **INF0412 - Construção de APIs para Inteligência Artificial** (Especialização UFG - Sistemas e Agentes Inteligentes).

## Pré-requisitos

- [Git](https://git-scm.com/)
- [Python](https://www.python.org/downloads/) 3.13+
- [uv](https://docs.astral.sh/uv/getting-started/installation/), gerenciador de pacotes e ambientes Python:

  ```bash
  # Linux/macOS
  curl -LsSf https://astral.sh/uv/install.sh | sh

  # Windows (PowerShell)
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```

  Reinicie o terminal depois da instalação para o `uv` entrar no PATH.

## Instalação

```bash
git clone https://github.com/ribeiropvb/UFG_Especializacao_API.git
cd UFG_Especializacao_API
uv sync
```

O `uv sync` cria o `.venv` e instala as dependências travadas no `uv.lock`.

## Execução

```bash
uv run fastapi dev main.py
```

Documentação interativa em http://localhost:8000/docs.

## Autenticação

Todas as rotas exigem o parâmetro de query `api_token`, com o valor de `API_TOKEN` em [main.py](main.py) (padrão: `123`). A verificação é uma dependência global, declarada em `FastAPI(dependencies=[...])`.

## Endpoints

As três versões da soma fazem a mesma conta. O que muda é a forma de enviar os parâmetros:

| Método | Rota | Entrada |
|---|---|---|
| GET | `/teste` | — |
| POST | `/soma/v1/{numero1}/{numero2}` | path *(depreciado)* |
| POST | `/soma/v2` | query: `numero1`, `numero2` |
| POST | `/soma/v3` | body: `{"numero1": int, "numero2": int}` |
| POST | `/v1/divisao` | body |
| POST | `/v1/operacao_matematica` | body + query `operacao` (`soma`, `subtracao`, `multiplicacao`, `divisao`) |

As operações respondem `{"resultado": <int|float>}`.

```bash
curl -X POST "http://localhost:8000/v1/operacao_matematica?operacao=divisao&api_token=123" \
     -H "Content-Type: application/json" \
     -d '{"numero1": 7, "numero2": 2}'
# {"resultado":3.5}
```

## Erros

| Status | Causa |
|---|---|
| 400 | Divisão por zero |
| 401 | `api_token` inválido |
| 422 | `api_token` ausente ou entrada inválida (validação do Pydantic) |

## Logs

Os logs usam o módulo `logging` e saem no console. Cada endpoint registra a entrada e o resultado em `INFO`. Uso de rota depreciada e token inválido saem em `WARNING`; divisão por zero sai em `ERROR`.
