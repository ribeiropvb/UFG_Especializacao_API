"""Atividade prática: calculadora com FastAPI.

Executar: uv run fastapi dev calculadora.py
"""

import logging
import time
from enum import Enum

from fastapi import FastAPI, HTTPException, Request, status
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Configuração
# ---------------------------------------------------------------------------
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
# inclusive as que falham na validação.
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
        "ou `divisao`) e retorna o resultado. Divisão por zero retorna **400**."
    ),
    tags=["Calculadora"],
    responses={400: {"description": "Divisão por zero"}},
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
