import pytest
from pytest_bdd import scenarios, given, when, then, parsers

scenarios("specialties.feature")

COUNT_SPECIALTIES_BY_NAME = "SELECT COUNT(*) FROM specialties WHERE name = %s;"
SELECT_SPECIALTY_NAME_BY_ID = "SELECT name FROM specialties WHERE id = %s;"


@pytest.fixture
def contexto():
    """Passa dados entre os steps do mesmo cenário."""
    return {}


# ---------------------------------------------------------------------------
# GIVEN
# ---------------------------------------------------------------------------

@given(parsers.parse('que não existe uma especialidade com o nome "{nome}" no banco'))
def especialidade_nao_existe(db, contexto, nome):
    total = db.execute(COUNT_SPECIALTIES_BY_NAME, (nome,)).fetchone()[0]
    assert total == 0, f"Pré-condição falhou: já existe uma especialidade '{nome}' no banco"


# ---------------------------------------------------------------------------
# WHEN
# ---------------------------------------------------------------------------

@when(parsers.parse('enviar POST para "{caminho}" com o nome "{nome}"'))
def post_especialidade(api, specialties_to_delete, ler_corpo, contexto, caminho, nome):
    corpo = {"name": nome}
    contexto["enviado"] = corpo
    resposta = api.post(caminho, json=corpo)
    contexto["resposta"] = resposta
    specialty_id = ler_corpo(resposta).get("id")
    if specialty_id is not None:
        contexto["specialty_id"] = specialty_id
        specialties_to_delete.append(specialty_id)   # limpeza por SQL no fim do teste


# ---------------------------------------------------------------------------
# THEN
# ---------------------------------------------------------------------------

@then(parsers.parse("deve responder {status:d}"))
def checa_status(contexto, status):
    resposta = contexto["resposta"]
    assert resposta.status_code == status, resposta.text


@then("a especialidade deve estar gravada no banco com o nome enviado")
def especialidade_no_banco(db, contexto):
    assert "specialty_id" in contexto, "A resposta não devolveu o id da especialidade"
    linha = db.execute(SELECT_SPECIALTY_NAME_BY_ID, (contexto["specialty_id"],)).fetchone()
    assert linha is not None, f"Especialidade {contexto['specialty_id']} não encontrada no banco"
    assert linha[0] == contexto["enviado"]["name"]