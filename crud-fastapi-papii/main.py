

from fastapi import FastAPI, HTTPException, Query, status
from fastapi.responses import JSONResponse
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, EmailStr, Field, ValidationError
from typing import Optional, List
from bson import ObjectId

app = FastAPI()

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)
    @classmethod
    def __modify_schema__(cls, field_schema):
        field_schema.update(type="string")

class PessoaBase(BaseModel):
    apelido: str = Field(..., min_length=2, max_length=80)
    contato: EmailStr
    idade: int = Field(..., ge=0)
    ativo: bool = True

class PessoaNova(PessoaBase):
    pass

class PessoaAlteracao(BaseModel):
    apelido: Optional[str] = Field(None, min_length=2, max_length=80)
    contato: Optional[EmailStr] = None
    idade: Optional[int] = Field(None, ge=0)
    ativo: Optional[bool] = None

class PessoaSaida(PessoaBase):
    identificador: str = Field(alias="_id")

@app.on_event("startup")
async def inicializar_banco():
    global client, db, pessoas_colecao
    client = AsyncIOMotorClient("mongodb://root:root@mongodb:27017")
    db = client["atividade_extra"]
    pessoas_colecao = db["pessoas"]
    # Índice único para contato
    await pessoas_colecao.create_index("contato", unique=True)

def pessoa_dict(pessoa) -> dict:
    pessoa["_id"] = str(pessoa["_id"])
    return pessoa

# POST /pessoas
@app.post("/pessoas", response_model=PessoaSaida, status_code=201)
async def adicionar_pessoa(pessoa: PessoaNova):
    try:
        resultado = await pessoas_colecao.insert_one(pessoa.dict())
        nova_pessoa = await pessoas_colecao.find_one({"_id": resultado.inserted_id})
        return pessoa_dict(nova_pessoa)
    except Exception as e:
        if "duplicate key error" in str(e):
            raise HTTPException(status_code=409, detail="Contato já registrado.")
        raise HTTPException(status_code=400, detail="Falha ao adicionar pessoa.")

# GET /pessoas
@app.get("/pessoas", response_model=List[PessoaSaida])
async def buscar_pessoas(
    busca: Optional[str] = Query(None, description="Busca por apelido"),
    idade_min: Optional[int] = Query(None, ge=0),
    idade_max: Optional[int] = Query(None, ge=0),
    ativo: Optional[bool] = None,
    pagina: int = Query(1, ge=1),
    limite: int = Query(10, ge=1, le=100)
):
    consulta = {}
    if busca:
        consulta["apelido"] = {"$regex": busca, "$options": "i"}
    if idade_min is not None or idade_max is not None:
        consulta["idade"] = {}
        if idade_min is not None:
            consulta["idade"]["$gte"] = idade_min
        if idade_max is not None:
            consulta["idade"]["$lte"] = idade_max
    if ativo is not None:
        consulta["ativo"] = ativo
    pular = (pagina - 1) * limite
    pessoas = await pessoas_colecao.find(consulta).sort("apelido", 1).skip(pular).limit(limite).to_list(length=limite)
    return [pessoa_dict(p) for p in pessoas]

# GET /pessoas/{identificador}
@app.get("/pessoas/{identificador}", response_model=PessoaSaida)
async def obter_pessoa(identificador: str):
    if not ObjectId.is_valid(identificador):
        raise HTTPException(status_code=400, detail="Identificador inválido.")
    pessoa = await pessoas_colecao.find_one({"_id": ObjectId(identificador)})
    if not pessoa:
        raise HTTPException(status_code=404, detail="Pessoa não localizada.")
    return pessoa_dict(pessoa)

# PUT /pessoas/{identificador}
@app.put("/pessoas/{identificador}", response_model=PessoaSaida)
async def modificar_pessoa(identificador: str, pessoa: PessoaAlteracao):
    if not ObjectId.is_valid(identificador):
        raise HTTPException(status_code=400, detail="Identificador inválido.")
    dados = {k: v for k, v in pessoa.dict().items() if v is not None}
    if not dados:
        raise HTTPException(status_code=400, detail="Nada para modificar.")
    try:
        resultado = await pessoas_colecao.update_one({"_id": ObjectId(identificador)}, {"$set": dados})
        if resultado.matched_count == 0:
            raise HTTPException(status_code=404, detail="Pessoa não localizada.")
        alterada = await pessoas_colecao.find_one({"_id": ObjectId(identificador)})
        return pessoa_dict(alterada)
    except Exception as e:
        if "duplicate key error" in str(e):
            raise HTTPException(status_code=409, detail="Contato já registrado.")
        raise HTTPException(status_code=400, detail="Falha ao modificar pessoa.")

# DELETE /pessoas/{identificador}
@app.delete("/pessoas/{identificador}", status_code=204)
async def remover_pessoa(identificador: str):
    if not ObjectId.is_valid(identificador):
        raise HTTPException(status_code=400, detail="Identificador inválido.")
    resultado = await pessoas_colecao.delete_one({"_id": ObjectId(identificador)})
    if resultado.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Pessoa não localizada.")
    return JSONResponse(status_code=204, content=None)
