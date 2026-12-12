# UFG_Especializacao_API

Este repositório é para a matéria **INF0412 - Construção de APIs para Inteligência Artificial (API)** da Especialização da UFG - Sistemas e Agentes Inteligentes.

É uma API de estudo feita com [FastAPI](https://fastapi.tiangolo.com/). Ela mostra rotas com parâmetros na URL, na query string e no corpo da requisição, validação com Pydantic, autenticação por token, tratamento de erros e logging.

## Requisitos

- Python 3.13 ou superior
- [uv](https://docs.astral.sh/uv/), o gerenciador de pacotes e ambientes Python

Para instalar o uv no Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

No Linux/macOS:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Depois de instalar, feche e abra o terminal (no VS Code, reinicie o editor) para o comando `uv` passar a ser reconhecido.

## Como executar

```bash
# 1. Clone o repositório
git clone <url-do-repositorio>
cd UFG_Especializacao_API

# 2. Crie o ambiente virtual e instale as dependências
uv sync

# 3. Inicie o servidor em modo de desenvolvimento (recarrega ao salvar)
uv run fastapi dev main.py
```

A API fica disponível em `http://localhost:8000`. A documentação interativa é gerada automaticamente:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Autenticação

**Todas as rotas** exigem o parâmetro de query `api_token`. O valor aceito está definido em `API_TOKEN` no [main.py](main.py) (padrão: `123`).

```
http://localhost:8000/teste?api_token=123
```

Sem o token, a API responde `422`. Com um token errado, responde `401 - Token de autenticação inválido`.

> Esse token fixo no código é só para fins didáticos. Em um projeto real, ele viria de uma variável de ambiente ou de um serviço de autenticação.

## Endpoints

| Método | Rota | Entrada | Descrição |
|---|---|---|---|
| GET | `/teste` | — | Retorna `{"mensagem": "Hello World"}` |
| POST | `/soma/v1/{numero1}/{numero2}` | parâmetros na URL | Soma dois inteiros (**depreciado**) |
| POST | `/soma/v2` | `numero1` e `numero2` na query | Soma dois inteiros |
| POST | `/soma/v3` | JSON `{"numero1", "numero2"}` | Soma dois inteiros |
| POST | `/v1/divisao` | JSON `{"numero1", "numero2"}` | Divide `numero1` por `numero2` |
| POST | `/v1/operacao_matematica` | JSON + `operacao` na query | Faz `soma`, `subtracao`, `multiplicacao` ou `divisao` |

Todas as operações matemáticas respondem no formato:

```json
{ "resultado": 9 }
```

### Exemplos

O jeito mais simples de testar é pelo Swagger em `/docs`. Pela linha de comando (no PowerShell, use `curl.exe` em vez de `curl`):

```bash
# Soma com parâmetros na URL
curl -X POST "http://localhost:8000/soma/v1/4/3?api_token=123"

# Soma com parâmetros na query
curl -X POST "http://localhost:8000/soma/v2?numero1=3&numero2=3&api_token=123"

# Soma com corpo JSON
curl -X POST "http://localhost:8000/soma/v3?api_token=123" \
     -H "Content-Type: application/json" \
     -d '{"numero1": 7, "numero2": 2}'

# Operação escolhida pela query
curl -X POST "http://localhost:8000/v1/operacao_matematica?operacao=divisao&api_token=123" \
     -H "Content-Type: application/json" \
     -d '{"numero1": 7, "numero2": 2}'
# {"resultado": 3.5}
```

### Erros

| Situação | Status | Resposta |
|---|---|---|
| Token ausente | 422 | erro de validação do FastAPI |
| Token inválido | 401 | `Token de autenticação inválido` |
| Divisão por zero | 400 | `Não é permitido realizar divisão por zero` |
| Número não inteiro ou campo faltando | 422 | erro de validação do Pydantic |

## Logs

A aplicação usa o módulo `logging` do Python, no formato:

```
2026-12-12 16:16:19,971 - INFO - Divisão solicitada: numero1=10, numero2=2
```

Cada endpoint registra a requisição recebida e o resultado. Também são registrados:

- `WARNING`: uso do endpoint depreciado `/soma/v1` e tentativas de acesso com token inválido
- `ERROR`: tentativas de divisão por zero

## Estrutura do projeto

```
.
├── main.py          # aplicação FastAPI (rotas, modelos, autenticação, logs)
├── pyproject.toml   # metadados e dependências do projeto
├── uv.lock          # versões exatas das dependências
└── .python-version  # versão do Python usada pelo uv
```

## Problemas comuns

**`uv` não é reconhecido como comando**: o terminal ainda está com o PATH antigo. Reinicie o terminal, ou rode no PowerShell:

```powershell
$env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
```

**"a execução de scripts foi desabilitada neste sistema"** ao ativar o `.venv`: libere scripts locais para o seu usuário:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Você também pode não ativar o ambiente e usar `uv run`, que já roda tudo dentro do `.venv`.
