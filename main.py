from fastapi import FastAPI, status, HTTPException
from pydantic import BaseModel

class Numeros(BaseModel):
    numero1: int
    numero2: int

class Resultado(BaseModel):
    resultado: int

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
)

@app.get("/teste")
def hello_world():
    return {"mensagem": "Hello World"}

# Soma formato 01
#@app.post("/soma/{numero1}/{numero2}")
@app.get(
    path="/v1/soma/{numero1}/{numero2}",
    summary="Soma dois números inteiros",
    description="Recebe dois números inteiros e retorna a soma",
    tags=["Operações matemáticas"],
    status_code=status.HTTP_200_OK,
    deprecated=True
)
def soma(numero1: int, numero2: int):
    total = numero1 + numero2
    return {"resultado": total}

# Soma formato 02
## Passando o número 1 e 2 no corpo da requisição
@app.post(
    "/v2/soma",
    tags=["Operações matemáticas"],
    status_code=status.HTTP_200_OK
)
def soma_formato2(numero1: int, numero2: int) -> Resultado:
    total = numero1 + numero2
    return {"resultado": total}

# Soma formato 03
## Passando o número 1 e 2 no corpo da requisição
@app.post(
    "/v3/soma",
    response_model=Resultado,
    tags=["Operações matemáticas"],
    status_code=status.HTTP_200_OK
)
def soma_formato3(numeros: Numeros):
    total = numeros.numero1 + numeros.numero2
    return {"resultado": total} 
