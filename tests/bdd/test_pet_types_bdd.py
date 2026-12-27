import pytest
from pytest_bdd import scenarios, given, when, then, parsers

scenarios("pet_types.feature")

COUNT_TYPES_BY_NAME = "SELECT COUNT(*) FROM types WHERE name = %s;"
SELECT_TYPE_NAME_BY_ID = "SELECT name FROM types WHERE id = %s;"

COUNT_ALL_TYPES = "SELECT COUNT(*) FROM types;"

SELECT_TYPE_ROW = "SELECT id, name FROM types WHERE id = %s;"

# O Gherkin não guarda valor vazio nem só espaços numa célula, e não tem como omitir uma chave;
# por isso o .feature usa um nome e o Python traduz para o corpo real.
CORPOS_INVALIDOS = {
    "sem o campo name": {},
    "name nulo": {"name": None},
    "name vazio": {"name": ""},
    "name com três espaços": {"name": "   "},
}


@pytest.fixture
def contexto():
    """Passa dados entre os steps do mesmo cenário."""
    return {}


# ---------------------------------------------------------------------------
# GIVEN
# ---------------------------------------------------------------------------


@given(parsers.parse('que não existe um tipo de pet com o nome "{nome}" no banco'))
def tipo_nao_existe(db, contexto, nome):
    total = db.execute(COUNT_TYPES_BY_NAME, (nome,)).fetchone()[0]
    assert total == 0, f"Pré-condição falhou: já existe um tipo de pet '{nome}' no banco"


@given("que o total de tipos de pet no banco foi guardado")
def guarda_total_tipos(db, contexto):
    contexto["total_antes"] = db.execute(COUNT_ALL_TYPES).fetchone()[0]


@given("existem dois tipos de pet no banco, o segundo é só de controle")
def dois_tipos(db, prepared_pet_type, second_pet_type, contexto):
    contexto["type_id"] = prepared_pet_type
    contexto["controle_id"] = second_pet_type
    # A linha de antes é lida do banco e é o valor esperado no fim.
    contexto["controle_antes"] = db.execute(SELECT_TYPE_ROW, (second_pet_type,)).fetchone()


# ---------------------------------------------------------------------------
# WHEN
# ---------------------------------------------------------------------------


@when(parsers.parse('enviar POST para "{caminho}" com o nome "{nome}"'))
def post_tipo(api, pet_types_to_delete, ler_corpo, contexto, caminho, nome):
    corpo = {"name": nome}
    contexto["enviado"] = corpo
    resposta = api.post(caminho, json=corpo)
    contexto["resposta"] = resposta
    type_id = ler_corpo(resposta).get("id")
    if type_id is not None:
        contexto["type_id"] = type_id
        pet_types_to_delete.append(type_id)   # limpeza por SQL no fim do teste


@when(parsers.parse('enviar POST para "{caminho}" com o corpo "{descricao}"'))
def post_tipo_com_corpo(api, pet_types_to_delete, ler_corpo, contexto, caminho, descricao):
    corpo = CORPOS_INVALIDOS[descricao]
    contexto["enviado"] = corpo
    resposta = api.post(caminho, json=corpo)
    contexto["resposta"] = resposta
    type_id = ler_corpo(resposta).get("id")
    if type_id is not None:
        pet_types_to_delete.append(type_id)   # só entra se a API gravar, o que seria um bug


@when(parsers.parse('enviar PUT para "{caminho}" com o id do tipo e o nome "{nome}"'))
def put_tipo(api, contexto, caminho, nome):
    corpo = {"id": contexto["type_id"], "name": nome}
    contexto["enviado"] = corpo
    contexto["resposta"] = api.put(caminho.format(typeId=contexto["type_id"]), json=corpo)


@when(parsers.parse('enviar DELETE para "{caminho}" com o id do tipo'))
def apaga_tipo(api, contexto, caminho):
    contexto["resposta"] = api.delete(caminho.format(typeId=contexto["type_id"]))


# ---------------------------------------------------------------------------
# THEN
# ---------------------------------------------------------------------------


@then(parsers.parse("deve responder {status:d}"))
def checa_status(contexto, status):
    resposta = contexto["resposta"]
    assert resposta.status_code == status, resposta.text


@then("o tipo de pet deve estar gravado no banco com o nome enviado")
def tipo_no_banco(db, contexto):
    assert "type_id" in contexto, "A resposta não devolveu o id do tipo"
    linha = db.execute(SELECT_TYPE_NAME_BY_ID, (contexto["type_id"],)).fetchone()
    assert linha is not None, f"Tipo {contexto['type_id']} não encontrado no banco"
    assert linha[0] == contexto["enviado"]["name"]


@then("o total de tipos de pet no banco deve continuar o mesmo")
def total_tipos_igual(db, contexto):
    depois = db.execute(COUNT_ALL_TYPES).fetchone()[0]
    antes = contexto["total_antes"]
    assert depois == antes, f"types: {antes} -> {depois}"


@then("o tipo deve ter o novo nome no banco, no mesmo id")
def tipo_renomeado(db, contexto):
    linha = db.execute(SELECT_TYPE_ROW, (contexto["type_id"],)).fetchone()
    assert linha is not None, f"Tipo {contexto['type_id']} não encontrado no banco"
    assert linha[1] == contexto["enviado"]["name"], f"nome gravado: {linha[1]!r}"


@then("o tipo de controle deve continuar o mesmo no banco")
def controle_igual(db, contexto):
    depois = db.execute(SELECT_TYPE_ROW, (contexto["controle_id"],)).fetchone()
    assert depois == contexto["controle_antes"], f"antes={contexto['controle_antes']} depois={depois}"


@then("o tipo do mesmo id não deve existir no banco")
def tipo_nao_existe_mais(db, contexto):
    linha = db.execute(SELECT_TYPE_ROW, (contexto["type_id"],)).fetchone()
    assert linha is None, f"Tipo {contexto['type_id']} ainda existe: {linha}"