import logging
import os
import secrets
from enum import Enum
from typing import Annotated

import groq
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Configuração
# ---------------------------------------------------------------------------
load_dotenv()

API_TOKEN = os.getenv("API_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

if not API_TOKEN:
    raise RuntimeError("Defina API_TOKEN no arquivo .env (veja .env.sample)")

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# O cliente só é criado se a chave existir; sem ela, o resto da API continua funcionando.
groq_client = groq.Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None
if groq_client is None:
    logger.warning(
        "GROQ_API_KEY não definida: o endpoint /v1/gerar_historia ficará indisponível"
    )


# ---------------------------------------------------------------------------
# Autenticação
# ---------------------------------------------------------------------------
# O token vai no cabeçalho, e não na URL, para não aparecer em logs de acesso e
# histórico do navegador. Por ser uma dependência global, o parâmetro de cabeçalho
# aparece em "Parameters" de todos os endpoints no /docs.
def verificar_token(
    api_token: Annotated[
        str, Header(alias="X-API-Token", description="Token de acesso à API")
    ],
) -> str:
    # compare_digest evita ataques de tempo (timing attacks) na comparação
    if not secrets.compare_digest(api_token, API_TOKEN):
        logger.warning("Tentativa de acesso com token inválido")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de autenticação inválido",
        )
    return api_token


app = FastAPI(
    title="API da aula",
    summary="API desenvolvida na disciplina de Construção de APIs para IA",
    version="0.2",
    contact={
        "name": "Rogério Rodrigues Carvalho",
        "url": "https://github.com/rogerior/",
        "email": "rogerior@ufg.br",
    },
    license_info={
        "name": "Apache 2.0",
        "url": "https://www.apache.org/licenses/LICENSE-2.0.html",
    },
    dependencies=[Depends(verificar_token)],
)


# ---------------------------------------------------------------------------
# Modelos
# ---------------------------------------------------------------------------
class Numeros(BaseModel):
    numero1: int = Field(examples=[7])
    numero2: int = Field(examples=[2])


class Resultado(BaseModel):
    resultado: int | float


class TipoOperacao(str, Enum):
    soma = "soma"
    subtracao = "subtracao"
    multiplicacao = "multiplicacao"
    divisao = "divisao"


class HistoriaInput(BaseModel):
    tema: str = Field(
        min_length=3,
        max_length=200,
        description="Tema da história",
        examples=["um robô que aprende a cozinhar"],
    )


class HistoriaOutput(BaseModel):
    tema: str
    historia: str
    modelo: str


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@app.get("/teste", tags=["Utilitários"])
def hello_world():
    logger.info("Endpoint /teste acessado")
    return {"mensagem": "Hello World"}


# Soma - Formato 1: parâmetros no path
# POST http://localhost:8000/soma/v1/4/3
@app.post(
    "/soma/v1/{numero1}/{numero2}",
    response_model=Resultado,
    summary="Soma de dois números",
    description="Soma dois números inteiros passados como parâmetros na URL.",
    tags=["Operações Matemáticas"],
    deprecated=True,
)
def soma(numero1: int, numero2: int):
    logger.warning("Endpoint depreciado /soma/v1 utilizado; prefira /soma/v3")
    logger.info(f"Soma v1 solicitada: numero1={numero1}, numero2={numero2}")
    total = numero1 + numero2
    logger.info(f"Soma v1 concluída: resultado={total}")
    return {"resultado": total}


# Soma - Formato 2: parâmetros na query string
# POST http://localhost:8000/soma/v2?numero1=3&numero2=3
@app.post("/soma/v2", response_model=Resultado, tags=["Operações Matemáticas"])
def soma_formato2(numero1: int, numero2: int):
    logger.info(f"Soma v2 solicitada: numero1={numero1}, numero2={numero2}")
    total = numero1 + numero2
    logger.info(f"Soma v2 concluída: resultado={total}")
    return {"resultado": total}


# Soma - Formato 3: parâmetros no corpo (JSON)
@app.post("/soma/v3", response_model=Resultado, tags=["Operações Matemáticas"])
def soma_formato3(numeros: Numeros):
    logger.info(
        f"Soma v3 solicitada: numero1={numeros.numero1}, numero2={numeros.numero2}"
    )
    total = numeros.numero1 + numeros.numero2
    logger.info(f"Soma v3 concluída: resultado={total}")
    return {"resultado": total}


@app.post("/v1/divisao", response_model=Resultado, tags=["Operações Matemáticas"])
def divisao(numeros: Numeros):
    logger.info(
        f"Divisão solicitada: numero1={numeros.numero1}, numero2={numeros.numero2}"
    )

    if numeros.numero2 == 0:
        logger.error(f"Tentativa de divisão por zero: numero1={numeros.numero1}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Não é permitido realizar divisão por zero",
        )

    resultado = numeros.numero1 / numeros.numero2
    logger.info(f"Divisão concluída: resultado={resultado}")
    return {"resultado": resultado}


@app.post(
    "/v1/operacao_matematica", response_model=Resultado, tags=["Operações Matemáticas"]
)
def operacao_matematica(numeros: Numeros, operacao: TipoOperacao):
    logger.info(
        f"Operação matemática solicitada: operacao={operacao.value}, "
        f"numero1={numeros.numero1}, numero2={numeros.numero2}"
    )

    match operacao:
        case TipoOperacao.soma:
            resultado = soma_formato3(numeros)["resultado"]
        case TipoOperacao.subtracao:
            resultado = numeros.numero1 - numeros.numero2
        case TipoOperacao.multiplicacao:
            resultado = numeros.numero1 * numeros.numero2
        case TipoOperacao.divisao:
            resultado = divisao(numeros)["resultado"]

    logger.info(f"Operação {operacao.value} concluída: resultado={resultado}")
    return {"resultado": resultado}


PROMPT_SISTEMA = (
    "Você é um contador de histórias criativo. Escreva histórias curtas em português do Brasil, "
    "com início, meio e fim, em no máximo 4 parágrafos. Responda apenas com a história, "
    "sem título e sem comentários adicionais."
)


@app.post(
    "/v1/gerar_historia",
    response_model=HistoriaOutput,
    summary="Gera uma história curta com IA",
    description=f"Gera uma história curta sobre o tema informado usando o modelo `{GROQ_MODEL}` via Groq.",
    tags=["IA"],
)
def gerar_historia(entrada: HistoriaInput):
    logger.info(f"Gerando história com o tema: {entrada.tema}")

    if groq_client is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Serviço de IA não configurado (GROQ_API_KEY ausente)",
        )

    try:
        resposta = groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": PROMPT_SISTEMA},
                {
                    "role": "user",
                    "content": f"Escreva uma história sobre: {entrada.tema}",
                },
            ],
            temperature=0.9,
            # gpt-oss é um modelo de raciocínio: parte dos tokens vai para o "pensamento"
            max_tokens=2048,
        )
    except groq.RateLimitError:
        logger.warning("Limite de requisições do Groq atingido")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Limite de requisições ao serviço de IA atingido. Tente novamente em instantes.",
        )
    except groq.AuthenticationError:
        logger.error("GROQ_API_KEY inválida")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Serviço de IA com credenciais inválidas",
        )
    except groq.APIError as erro:
        # Inclui falhas de conexão, timeout e erros 5xx do Groq
        logger.error(f"Erro ao chamar o Groq: {erro}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Falha ao gerar a história no serviço de IA",
        )

    historia = (resposta.choices[0].message.content or "").strip()
    if not historia:
        logger.error("Groq retornou uma resposta vazia")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="O serviço de IA retornou uma resposta vazia",
        )

    tokens = resposta.usage.total_tokens if resposta.usage else "?"
    logger.info(f"História gerada: {len(historia)} caracteres, {tokens} tokens")
    return HistoriaOutput(tema=entrada.tema, historia=historia, modelo=GROQ_MODEL)
