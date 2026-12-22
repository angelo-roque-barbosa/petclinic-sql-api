import pytest
from pytest_bdd import scenarios, given, when, then, parsers

scenarios("pet_types.feature")

COUNT_TYPES_BY_NAME = "SELECT COUNT(*) FROM types WHERE name = %s;"
SELECT_TYPE_NAME_BY_ID = "SELECT name FROM types WHERE id = %s;"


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