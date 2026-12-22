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

SELECT_VISIT_IDS_BY_CONTENT = """
SELECT id FROM visits WHERE pet_id = %s AND visit_date = %s AND description = %s ORDER BY id;
"""

COUNT_ALL_VISITS = "SELECT COUNT(*) FROM visits;"
SELECT_MAX_PET_ID = "SELECT MAX(id) FROM pets;"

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

@given("que existe um dono válido com um pet e uma visita no banco")
def dono_com_pet_e_visita(db, owner_with_pet_and_visit, visits_to_delete, contexto):
    contexto["owner_id"] = owner_with_pet_and_visit["owner_id"]
    contexto["pet_id"] = owner_with_pet_and_visit["pet_id"]
    contexto["primeira_visita_id"] = owner_with_pet_and_visit["visit_id"]
    # A linha de antes é lida do banco e é o valor esperado no fim.
    contexto["primeira_antes"] = db.execute(
        SELECT_VISIT_ROW, (contexto["primeira_visita_id"],)
    ).fetchone()

@given("que existe um dono válido com um pet e duas visitas no banco")
def dono_com_pet_e_duas_visitas(pet_with_two_visits, contexto):
    contexto["owner_id"] = pet_with_two_visits["owner_id"]
    contexto["pet_id"] = pet_with_two_visits["pet_id"]
    contexto["visit_id"] = pet_with_two_visits["visit_id"]                 # a que será apagada
    contexto["second_visit_id"] = pet_with_two_visits["second_visit_id"]   # o controle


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

@when(parsers.parse('enviar POST para "{caminho}" com as mesmas informações da visita já registrada'))
def post_visita_duplicada(api, visits_to_delete, ler_corpo, contexto, caminho):
    _, data, descricao = contexto["primeira_antes"]
    corpo = {"date": data.isoformat(), "description": descricao}
    _enviar_visita(api, visits_to_delete, ler_corpo, contexto, caminho, corpo)

@when(parsers.parse('enviar POST para "{caminho}" com um pet inexistente e uma descrição única'))
def post_visita_pet_inexistente(api, db, visits_to_delete, ler_corpo, contexto, caminho):
    contexto["total_visitas_antes"] = db.execute(COUNT_ALL_VISITS).fetchone()[0]
    pet_inexistente = db.execute(SELECT_MAX_PET_ID).fetchone()[0] + 1
    corpo = _visita_padrao()
    contexto["enviado"] = corpo
    # O contexto continua com o pet real (o controle); só a URL usa o id inexistente.
    url = _resolver_caminho(caminho, {**contexto, "pet_id": pet_inexistente})
    resposta = api.post(url, json=corpo)
    contexto["resposta"] = resposta
    visit_id = ler_corpo(resposta).get("id")
    if visit_id is not None:
        contexto["visit_id"] = visit_id
        visits_to_delete.append(visit_id)   # só entra se a API gravar, o que seria um bug

@when(parsers.parse('enviar DELETE para "{caminho}"'))
def apaga_visita(api, contexto, caminho):
    contexto["resposta"] = api.delete(caminho.format(visitId=contexto["visit_id"]))        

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

@then("o pet deve ter duas visitas iguais no banco, uma de cada envio")
def duas_visitas_iguais(db, contexto):
    assert "visit_id" in contexto, "A resposta do segundo envio não devolveu o id da visita"
    enviado = contexto["enviado"]
    linhas = db.execute(
        SELECT_VISIT_IDS_BY_CONTENT, (contexto["pet_id"], enviado["date"], enviado["description"])
    ).fetchall()
    ids = [linha[0] for linha in linhas]
    assert len(ids) == 2, f"Esperava 2 visitas iguais, achei {len(ids)}: {ids}"
    assert contexto["primeira_visita_id"] in ids
    assert contexto["visit_id"] in ids
    assert contexto["visit_id"] != contexto["primeira_visita_id"]


@then("a primeira visita deve continuar a mesma de antes")
def primeira_visita_igual(db, contexto):
    depois = db.execute(SELECT_VISIT_ROW, (contexto["primeira_visita_id"],)).fetchone()
    assert depois == contexto["primeira_antes"], f"antes={contexto['primeira_antes']} depois={depois}"

@then("o total de visitas no banco deve continuar o mesmo")
def total_visitas_igual(db, contexto):
    depois = db.execute(COUNT_ALL_VISITS).fetchone()[0]
    antes = contexto["total_visitas_antes"]
    assert depois == antes, f"visitas: {antes} -> {depois}"

@then("a visita não deve existir no banco")
def visita_nao_existe(db, contexto):
    linha = db.execute("SELECT 1 FROM visits WHERE id = %s;", (contexto["visit_id"],)).fetchone()
    assert linha is None, f"Visita {contexto['visit_id']} ainda existe"


@then("a outra visita do pet deve continuar no banco")
def outra_visita_continua(db, contexto):
    linha = db.execute("SELECT 1 FROM visits WHERE id = %s;", (contexto["second_visit_id"],)).fetchone()
    assert linha is not None, f"A visita de controle {contexto['second_visit_id']} sumiu"


@then("o dono e o pet devem continuar no banco")
def dono_e_pet_continuam(db, contexto):
    assert db.execute("SELECT 1 FROM owners WHERE id = %s;", (contexto["owner_id"],)).fetchone() is not None
    assert db.execute("SELECT 1 FROM pets WHERE id = %s;", (contexto["pet_id"],)).fetchone() is not None