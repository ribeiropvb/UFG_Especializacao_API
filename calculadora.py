"""Atividade prática: calculadora com FastAPI.

Executar: uv run fastapi dev calculadora.py
"""

import logging
import os
import secrets
import time
from enum import Enum
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Configuração
# ---------------------------------------------------------------------------
load_dotenv()

API_TOKEN = os.getenv("API_TOKEN")
if not API_TOKEN:
    raise RuntimeError("Defina API_TOKEN no arquivo .env (veja .env.sample)")

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Calculadora",
    summary="Atividade prática: calculadora com FastAPI, Pydantic e Enum",
    version="1.0",
)


# ---------------------------------------------------------------------------
# Log de cada requisição
# ---------------------------------------------------------------------------
# O middleware envolve todas as requisições: registra método, rota, status e tempo,
# inclusive as que falham na autenticação ou na validação.
@app.middleware("http")
async def registrar_requisicao(request: Request, call_next):
    inicio = time.perf_counter()
    resposta = await call_next(request)
    duracao_ms = (time.perf_counter() - inicio) * 1000
    logger.info(
        f"{request.method} {request.url.path} -> {resposta.status_code} ({duracao_ms:.1f} ms)"
    )
    return resposta


# ---------------------------------------------------------------------------
# Autenticação
# ---------------------------------------------------------------------------
def verificar_token(
    api_token: Annotated[
        str, Header(alias="X-API-Token", description="Token de acesso à API")
    ],
) -> None:
    # compare_digest evita ataques de tempo (timing attacks) na comparação
    if not secrets.compare_digest(api_token, API_TOKEN):
        logger.warning("Tentativa de acesso com token inválido")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de autenticação inválido",
        )


# ---------------------------------------------------------------------------
# Modelos
# ---------------------------------------------------------------------------
class Operacao(str, Enum):
    soma = "soma"
    subtracao = "subtracao"
    multiplicacao = "multiplicacao"
    divisao = "divisao"


class CalculoEntrada(BaseModel):
    operacao: Operacao = Field(description="Operação a realizar")
    numero1: float = Field(description="Primeiro operando", examples=[10])
    numero2: float = Field(description="Segundo operando", examples=[4])


class CalculoSaida(BaseModel):
    operacao: Operacao
    numero1: float
    numero2: float
    resultado: float


# ---------------------------------------------------------------------------
# Endpoint
# ---------------------------------------------------------------------------
@app.post(
    "/v1/calculadora",
    response_model=CalculoSaida,
    summary="Realiza uma operação matemática",
    description=(
        "Recebe dois números e uma operação (`soma`, `subtracao`, `multiplicacao` "
        "ou `divisao`) e retorna o resultado. Divisão por zero retorna **400**. "
        "Requer o cabeçalho `X-API-Token`."
    ),
    tags=["Calculadora"],
    dependencies=[Depends(verificar_token)],
    responses={
        400: {"description": "Divisão por zero"},
        401: {"description": "Token inválido"},
    },
)
def calcular(entrada: CalculoEntrada) -> CalculoSaida:
    logger.info(
        f"Cálculo solicitado: {entrada.operacao.value}({entrada.numero1}, {entrada.numero2})"
    )

    match entrada.operacao:
        case Operacao.soma:
            resultado = entrada.numero1 + entrada.numero2
        case Operacao.subtracao:
            resultado = entrada.numero1 - entrada.numero2
        case Operacao.multiplicacao:
            resultado = entrada.numero1 * entrada.numero2
        case Operacao.divisao:
            if entrada.numero2 == 0:
                logger.error(f"Divisão por zero: numero1={entrada.numero1}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Não é permitido realizar divisão por zero",
                )
            resultado = entrada.numero1 / entrada.numero2

    logger.info(f"Resultado: {resultado}")
    return CalculoSaida(**entrada.model_dump(), resultado=resultado)
