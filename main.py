from fastapi import FastAPI, status, HTTPException, Header, Depends
from pydantic import BaseModel
from enum import Enum
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("fastapi")

logger.info('Mensagem informativa')
logger.warning('Mensagem de alerta')
logger.error('Mensagem de erro')
logger.critical('Mensagem crítica')

API_TOKEN = "123"

def common_api_token(api_token: str):
    
    if api_token != API_TOKEN:
        logger.warning("Tentativa de acesso com token inválido")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Token de autenticação inválido"
        )
    
    return {"api_token": api_token}


app = FastAPI(
    title="API da aula",
    summary="API desenvolvida na disciplina de Construção de APIs para IA",
    version="0.1",
    contact={
        "name": "Rogério Rodrigues Carvalho",
        "url": "https://github.com/rogerior/",
        "email": "rogerior@ufg.br",
    },
    license_info={
        "name": "Apache 2.0",
        "url": "https://www.apache.org/licenses/LICENSE-2.0.html",
    },
    dependencies=[Depends(common_api_token)]
)



class Numeros(BaseModel):
    numero1: int
    numero2: int


class Resultado(BaseModel):
    resultado: int | float


@app.get("/teste")
def hello_world():
    logger.info("Endpoint /teste acessado")
    return {"mensagem": "Hello World"}


# Soma - Formato 1
# http://localhost:8000/soma/v1/4/3
@app.post("/soma/v1/{numero1}/{numero2}", 
          response_model=Resultado,
          summary="Soma de dois números",
          description="Esta rota realiza a soma de dois números inteiros passados como parâmetros na URL.",
          tags=["Operações Matemáticas"],
          status_code=status.HTTP_200_OK,
          deprecated=True)
def soma(numero1: int, numero2: int):
    logger.warning("Endpoint depreciado /soma/v1 utilizado; prefira /soma/v3")
    logger.info(f"Soma v1 solicitada: numero1={numero1}, numero2={numero2}")
    total = numero1 + numero2
    logger.info(f"Soma v1 concluída: resultado={total}")
    return {"resultado": total}


# Soma - Formato 2
# http://localhost:8000/soma/v2?numero1=3&numero2=3
@app.post("/soma/v2", tags=["Operações Matemáticas"], status_code=status.HTTP_200_OK)
def soma_formato2(numero1: int, numero2: int) -> Resultado:
    logger.info(f"Soma v2 solicitada: numero1={numero1}, numero2={numero2}")
    total = numero1 + numero2
    logger.info(f"Soma v2 concluída: resultado={total}")
    return {"resultado": total}


# Soma - Formato 3
@app.post(
    "/soma/v3", 
    response_model=Resultado, 
    tags=["Operações Matemáticas"], 
    status_code=status.HTTP_200_OK
)
def soma_formato3(
        numeros: Numeros
    ):
    logger.info(f"Soma v3 solicitada: numero1={numeros.numero1}, numero2={numeros.numero2}")
    total = numeros.numero1 + numeros.numero2
    logger.info(f"Soma v3 concluída: resultado={total}")
    return {"resultado": total}


@app.post(
    "/v1/divisao",
    tags=["Operações Matemáticas"],
    status_code=status.HTTP_200_OK,
    response_model=Resultado
)
def divisao(numeros: Numeros):
    logger.info(f"Divisão solicitada: numero1={numeros.numero1}, numero2={numeros.numero2}")

    if numeros.numero2 == 0:
        logger.error(f"Tentativa de divisão por zero: numero1={numeros.numero1}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Não é permitido realizar divisão por zero")

    resultado = numeros.numero1 / numeros.numero2
    logger.info(f"Divisão concluída: resultado={resultado}")
    return {"resultado": resultado}

from enum import Enum
class TipoOperacao(str, Enum):
    soma = "soma"
    subtracao = "subtracao"
    multiplicacao = "multiplicacao"
    divisao = "divisao"

@app.post(
    "/v1/operacao_matematica",
    tags=["Operações Matemáticas"],
    status_code=status.HTTP_200_OK,
    response_model=Resultado
)
def operacao_matematica(numeros: Numeros, operacao: TipoOperacao):
    logger.info(
        f"Operação matemática solicitada: operacao={operacao.value}, "
        f"numero1={numeros.numero1}, numero2={numeros.numero2}"
    )

    if operacao == TipoOperacao.soma:
        resultado = soma_formato3(numeros)["resultado"]

    elif operacao == TipoOperacao.subtracao:
        resultado = numeros.numero1 - numeros.numero2

    elif operacao == TipoOperacao.multiplicacao:
        resultado = numeros.numero1 * numeros.numero2

    elif operacao == TipoOperacao.divisao:
        resultado = divisao(numeros)["resultado"]

    logger.info(f"Operação {operacao.value} concluída: resultado={resultado}")
    return {"resultado": resultado}
