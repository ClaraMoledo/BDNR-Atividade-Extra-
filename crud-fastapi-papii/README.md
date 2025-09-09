
# FastAPI + MongoDB (Motor) Cadastro de Pessoas


## Como executar o projeto (Docker Compose)

1. **Clone este repositório:**
   ```bash
   git clone git@github.com:ClaraMoledo/BDNR-Atividade-Extra-.git
   cd api-crud-fastapi
   ```

2. **Inicie os serviços (API + MongoDB):**
   ```bash
   docker compose up --build
   ```

3. **Acesse a interface interativa (Swagger):**
   - http://localhost:8000/docs

> Para rodar localmente (sem Docker), ative seu ambiente virtual, instale as dependências (`pip install -r requirements.txt`) e execute:
> ```bash
> uvicorn main:app --reload
> ```


## Endpoints

### POST /pessoas
Adiciona uma nova pessoa.

**Exemplo de requisição:**
```json
{
   "apelido": "Ana",
   "contato": "ana@email.com",
   "idade": 22,
   "ativo": true
}
```
**Respostas:**
- 201: Pessoa cadastrada
- 409: Contato já registrado
- 400: Dados inválidos

### GET /pessoas
Lista pessoas com filtros e paginação.

**Parâmetros opcionais:**
- `busca`: busca por apelido
- `idade_min`, `idade_max`: filtra por idade
- `ativo`: true/false
- `pagina`: página (padrão 1)
- `limite`: itens por página (padrão 10)

**Exemplo:**
```
GET /pessoas?busca=ana&idade_min=18&ativo=true&pagina=1&limite=5
```

### GET /pessoas/{identificador}
Busca pessoa pelo identificador.
- 404: Não localizada
- 400: ID inválido

### PUT /users/{id}
Atualiza usuário.
- 409: E-mail já cadastrado
- 404: Não encontrado
- 400: Dados inválidos

### DELETE /users/{id}
Remove usuário.
- 204: Sucesso
- 404: Não encontrado
- 400: ID inválido

## Exemplos de uso com curl

**Criar usuário:**
```bash
curl -X POST http://localhost:8000/users -H "Content-Type: application/json" -d '{"name":"Ana","email":"ana@email.com","age":22,"is_active":true}'
```

**Listar usuários:**
```bash
curl http://localhost:8000/users
```

**Buscar por nome e idade:**
```bash
curl "http://localhost:8000/users?q=ana&min_age=18"
```

**Buscar por id:**
```bash
curl http://localhost:8000/users/<id>
```

**Atualizar usuário:**
```bash
curl -X PUT http://localhost:8000/users/<id> -H "Content-Type: application/json" -d '{"name":"Ana Paula"}'
```

**Deletar usuário:**
```bash
curl -X DELETE http://localhost:8000/users/<id>
```

## Observações
- O campo `_id` sempre retorna como string.
- O campo `email` é único.
- Todos os endpoints podem ser testados no Swagger (http://localhost:8000/docs) ou Insomnia/Postman.
