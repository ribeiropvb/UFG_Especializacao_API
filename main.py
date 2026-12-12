from fastapi import FastAPI
from pydantic import BaseModel

class Numeros(BaseModel):
    numero1: int
    numero2: int

app = FastAPI()

@app.get("/teste")
def hello_world():
    return {"mensagem": "Hello World"}

# Soma formato 01
@app.post("/soma/{numero1}/{numero2}")
def soma(numero1: int, numero2: int):
    total = numero1 + numero2
    return {"resultado": total}

# Soma formato 02
## Passando o número 1 e 2 no corpo da requisição
@app.post("/soma_formato2")
def soma_formato2(numero1: int, numero2: int):
    total = numero1 + numero2
    return {"resultado": total}

# Soma formato 03
## Passando o número 1 e 2 no corpo da requisição

@app.post("/soma_formato3")
def soma_formato3(numeros: Numeros):
    total = numeros.numero1 + numeros.numero2
    return {"resultado": total} 
