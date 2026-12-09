import uuid

import pytest
from pytest_bdd import scenarios, given, when, then, parsers

scenarios("visits.feature")

SELECT_VISIT_ROW = "SELECT pet_id, visit_date, description FROM visits WHERE id = %s;"


@pytest.fixture
def contexto():
    """Passa dados entre os steps do mesmo cenário."""
    return {}


def _resolver_caminho(caminho, contexto):
    """No .feature, "/visits" é um atalho para o endpoint de criação, que fica aninhado no pet."""
    if caminho == "/visits":
        return f"/owners/{contexto['owner_id']}/pets/{contexto['pet_id']}/visits"
    return caminho.format(ownerId=contexto["owner_id"], petId=contexto["pet_id"])


@given("que existe um dono válido com um pet no banco")
def dono_com_pet(owner_with_pet, visits_to_delete, contexto):
    # Pedir visits_to_delete aqui garante que a visita seja apagada ANTES do pet.
    contexto["owner_id"] = owner_with_pet["owner_id"]
    contexto["pet_id"] = owner_with_pet["pet_id"]


@when(parsers.parse('enviar POST para "{caminho}" com a data "{data}" e uma descrição única'))
def post_visita(api, visits_to_delete, ler_corpo, contexto, caminho, data):
    corpo = {"date": data, "description": f"Consulta {uuid.uuid4().hex[:8]}"}
    contexto["enviado"] = corpo
    resposta = api.post(_resolver_caminho(caminho, contexto), json=corpo)
    contexto["resposta"] = resposta
    visit_id = ler_corpo(resposta).get("id")
    if visit_id is not None:
        contexto["visit_id"] = visit_id
        visits_to_delete.append(visit_id)   # limpeza por SQL no fim do teste


@then(parsers.parse("deve responder {status:d}"))
def checa_status(contexto, status):
    resposta = contexto["resposta"]
    assert resposta.status_code == status, resposta.text


@then("a visita deve estar gravada no banco para o pet com a data e a descrição enviadas")
def visita_no_banco(db, contexto):
    assert "visit_id" in contexto, "A resposta não devolveu o id da visita"
    linha = db.execute(SELECT_VISIT_ROW, (contexto["visit_id"],)).fetchone()
    assert linha is not None, f"Visita {contexto['visit_id']} não encontrada no banco"
    pet_id, data, descricao = linha
    enviado = contexto["enviado"]
    assert pet_id == contexto["pet_id"]
    assert str(data) == enviado["date"]
    assert descricao == enviado["description"]