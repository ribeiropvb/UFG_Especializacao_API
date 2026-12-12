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
- Uma chave da API do [Groq](https://console.groq.com/keys) (gratuita)

## Instalação

```bash
git clone https://github.com/ribeiropvb/UFG_Especializacao_API.git
cd UFG_Especializacao_API
uv sync
```

O `uv sync` cria o `.venv` e instala as dependências travadas no `uv.lock`.

## Configuração: crie o `.env`

A API lê token e chaves de um arquivo `.env`, que **não vem no repositório**: ele guarda segredos e está no `.gitignore`. Crie o seu a partir do modelo:

```bash
cp .env.sample .env      # Windows: copy .env.sample .env
```

E preencha:

```ini
API_TOKEN=123                     # obrigatório: sem ele a API não sobe
GROQ_API_KEY=gsk_...              # sua chave do Groq
GROQ_MODEL=openai/gpt-oss-120b    # opcional
```

| Variável | Se faltar |
|---|---|
| `API_TOKEN` | A API não inicia (`RuntimeError`) |
| `GROQ_API_KEY` | Só `/v1/gerar_historia` falha (503). O resto funciona |
| `GROQ_MODEL` | Usa `openai/gpt-oss-120b` |

> O `.env` só é lido quando o servidor sobe. Depois de editá-lo, pare o servidor (Ctrl+C) e inicie de novo; o reload automático não basta.

## Execução

O projeto tem duas aplicações independentes. Rode a que quiser:

```bash
uv run fastapi dev main.py          # API da aula
uv run fastapi dev calculadora.py   # Atividade prática: calculadora
```

Documentação interativa em http://localhost:8000/docs.

## Autenticação

Todas as rotas exigem o cabeçalho `X-API-Token` com o valor de `API_TOKEN`. No `/docs`, ele aparece em **Parameters** de cada rota.

O token vai no cabeçalho, e não na URL, porque URLs ficam gravadas em logs de acesso e no histórico do navegador.

## Endpoints

| Método | Rota | Entrada |
|---|---|---|
| GET | `/teste` | — |
| POST | `/soma/v1/{numero1}/{numero2}` | path *(depreciado)* |
| POST | `/soma/v2` | query: `numero1`, `numero2` |
| POST | `/soma/v3` | body: `{"numero1": int, "numero2": int}` |
| POST | `/v1/divisao` | body |
| POST | `/v1/operacao_matematica` | body + query `operacao` (`soma`, `subtracao`, `multiplicacao`, `divisao`) |
| POST | `/v1/gerar_historia` | body: `{"tema": str}` (3 a 200 caracteres) |

As três versões da soma fazem a mesma conta; muda só a forma de enviar os parâmetros. As operações matemáticas respondem `{"resultado": <int|float>}`.

### Gerar história

Monta um prompt com o tema, envia ao Groq e devolve a história gerada.

```bash
curl -X POST "http://localhost:8000/v1/gerar_historia" \
     -H "X-API-Token: 123" \
     -H "Content-Type: application/json" \
     -d '{"tema": "um robô que aprende a cozinhar"}'
```

```json
{
  "tema": "um robô que aprende a cozinhar",
  "historia": "Era uma vez...",
  "modelo": "openai/gpt-oss-120b"
}
```

## Atividade prática: calculadora

Arquivo [calculadora.py](calculadora.py). Um único endpoint, `POST /v1/calculadora`, que recebe a operação e os dois números no body:

```bash
curl -X POST "http://localhost:8000/v1/calculadora" \
     -H "X-API-Token: 123" \
     -H "Content-Type: application/json" \
     -d '{"operacao": "divisao", "numero1": 10, "numero2": 4}'
```

```json
{ "operacao": "divisao", "numero1": 10.0, "numero2": 4.0, "resultado": 2.5 }
```

| Requisito | Como foi feito |
|---|---|
| Pydantic e Enum | `CalculoEntrada` valida o body; `Operacao(str, Enum)` limita a `soma`, `subtracao`, `multiplicacao`, `divisao` (outro valor → 422) |
| Erro 400 na divisão por zero | `HTTPException(status_code=400)` |
| Token no header | Dependência `verificar_token` lê `X-API-Token` e compara com `API_TOKEN` do `.env` |
| Documentação | `summary`, `description`, `tags` e `responses` no decorador |
| Log de cada requisição | Middleware HTTP registra método, rota, status e tempo de todas as requisições, inclusive as rejeitadas |

Exemplo de log:

```
INFO - Cálculo solicitado: divisao(10.0, 0.0)
ERROR - Divisão por zero: numero1=10.0
INFO - POST /v1/calculadora -> 400 (2.1 ms)
```

## Erros

| Status | Causa |
|---|---|
| 400 | Divisão por zero |
| 401 | `X-API-Token` inválido |
| 422 | `X-API-Token` ausente ou entrada inválida |
| 429 | Limite de requisições do Groq atingido |
| 502 | Falha no Groq, como modelo inexistente (detalhes no log do servidor) |
| 503 | `GROQ_API_KEY` ausente ou inválida |

## Logs

Os logs saem no console. Cada endpoint registra a entrada e o resultado em `INFO`. Rota depreciada e token inválido saem em `WARNING`; divisão por zero e falhas do Groq, em `ERROR`.
