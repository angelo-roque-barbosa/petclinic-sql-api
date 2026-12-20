import uuid

import pytest
from pytest_bdd import scenarios, given, when, then, parsers

import re
from datetime import datetime, timedelta, timezone

from datetime import date, datetime, timedelta, timezone
from conftest import INSERT_PET, DELETE_PET

scenarios("visits.feature")

SELECT_VISIT_ROW = "SELECT pet_id, visit_date, description FROM visits WHERE id = %s;"
COUNT_VISITS_OF_PET = "SELECT COUNT(*) FROM visits WHERE pet_id = %s;"
SELECT_PET_BIRTH_DATE = "SELECT birth_date FROM pets WHERE id = %s;"

# ---------------------------------------------------------------------------
# Funções
# ---------------------------------------------------------------------------

@pytest.fixture
def contexto():
    """Passa dados entre os steps do mesmo cenário."""
    return {}

@pytest.fixture
def pet_born_before_2020(db, prepared_owner, prepared_pet_type):
    """Pet nascido em 2019-01-15, para a visita de 29/02/2020 não cair antes do nascimento (BUG-12)."""
    pet_id = db.execute(
        INSERT_PET, ("Bidu", date(2019, 1, 15), prepared_pet_type, prepared_owner)
    ).fetchone()[0]
    yield pet_id
    db.execute("DELETE FROM visits WHERE pet_id = %s;", (pet_id,))   # a visita antes do pet
    db.execute(DELETE_PET, (pet_id,))


def _resolver_caminho(caminho, contexto):
    """No .feature, "/visits" é um atalho para o endpoint de criação, que fica aninhado no pet."""
    if caminho == "/visits":
        return f"/owners/{contexto['owner_id']}/pets/{contexto['pet_id']}/visits"
    return caminho.format(ownerId=contexto["owner_id"], petId=contexto["pet_id"])

def _visita_padrao():
    # Data entre o nascimento do pet da fixture (2020-05-10) e hoje.
    return {"date": "2026-11-15", "description": f"Consulta {uuid.uuid4().hex[:8]}"}

# O Gherkin não guarda valor vazio nem só espaços numa célula; por isso o .feature usa um nome
# e o Python traduz para o valor real.
DESCRICOES_ESPECIAIS = {"vazio": "", "três espaços": "   "}


def _enviar_visita(api, visits_to_delete, ler_corpo, contexto, caminho, corpo):
    contexto["enviado"] = corpo
    resposta = api.post(_resolver_caminho(caminho, contexto), json=corpo)
    contexto["resposta"] = resposta
    visit_id = ler_corpo(resposta).get("id")
    if visit_id is not None:
        contexto["visit_id"] = visit_id
        visits_to_delete.append(visit_id)   # limpeza por SQL no fim do teste

def _hoje_utc():
    # O documento define "hoje" em UTC. A data local do Brasil pode ser um dia antes ou depois.
    return datetime.now(timezone.utc).date()


def _resolver_data(data, db, contexto):
    """Traduz nomes em datas: "dataDeNascimentoDoPet" (lida do banco) e "hoje+Ndias" (em UTC)."""
    if data == "dataDeNascimentoDoPet":
        return db.execute(SELECT_PET_BIRTH_DATE, (contexto["pet_id"],)).fetchone()[0].isoformat()
    futuro = re.fullmatch(r"hoje\+(\d+)dias", data)
    if futuro:
        return (_hoje_utc() + timedelta(days=int(futuro.group(1)))).isoformat()
    return data   # data literal, como "2026-11-15"     

# ---------------------------------------------------------------------------
# GIVEN
# ---------------------------------------------------------------------------

@given("que existe um dono válido com um pet no banco")
def dono_com_pet(owner_with_pet, visits_to_delete, contexto):
    # Pedir visits_to_delete aqui garante que a visita seja apagada ANTES do pet.
    contexto["owner_id"] = owner_with_pet["owner_id"]
    contexto["pet_id"] = owner_with_pet["pet_id"]

@given("que existe um dono válido com um pet nascido em 2019")
def dono_com_pet_de_2019(prepared_owner, pet_born_before_2020, contexto):
    contexto["owner_id"] = prepared_owner
    contexto["pet_id"] = pet_born_before_2020    

# ---------------------------------------------------------------------------
# WHEN
# ---------------------------------------------------------------------------    

@when(parsers.parse('enviar POST para "{caminho}" com a visita padrão sem o campo "{campo}"'))
def post_visita_sem_campo(api, visits_to_delete, ler_corpo, contexto, caminho, campo):
    corpo = _visita_padrao()
    corpo.pop(campo)
    contexto["enviado"] = corpo
    resposta = api.post(_resolver_caminho(caminho, contexto), json=corpo)
    contexto["resposta"] = resposta
    visit_id = ler_corpo(resposta).get("id")
    if visit_id is not None:
        contexto["visit_id"] = visit_id
        visits_to_delete.append(visit_id)   # limpeza por SQL no fim do teste

@when(parsers.parse('enviar POST para "{caminho}" com a visita padrão com a descrição "{descricao}"'))
def post_visita_com_descricao(api, visits_to_delete, ler_corpo, contexto, caminho, descricao):
    corpo = _visita_padrao()
    corpo["description"] = DESCRICOES_ESPECIAIS.get(descricao, descricao)
    _enviar_visita(api, visits_to_delete, ler_corpo, contexto, caminho, corpo)        

@when(parsers.parse('enviar POST para "{caminho}" com a data "{data}" e uma descrição única'))
def post_visita(api, db, visits_to_delete, ler_corpo, contexto, caminho, data):
    corpo = {"date": _resolver_data(data, db, contexto), "description": f"Consulta {uuid.uuid4().hex[:8]}"}
    _enviar_visita(api, visits_to_delete, ler_corpo, contexto, caminho, corpo)
    
# ---------------------------------------------------------------------------
# THEN
# ---------------------------------------------------------------------------        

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

@then("o pet não deve ter visitas no banco")
def pet_sem_visitas(db, contexto):
    total = db.execute(COUNT_VISITS_OF_PET, (contexto["pet_id"],)).fetchone()[0]
    assert total == 0, f"O pet tem {total} visita(s) no banco"    