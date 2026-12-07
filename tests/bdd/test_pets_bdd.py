import pytest
from pytest_bdd import scenarios, given, when, then, parsers

from datetime import datetime, timedelta, timezone

# Caminho relativo a bdd_features_base_dir (tests/bdd/features), definido no pytest.ini.
scenarios("pets.feature")

# Consulta usada só por este arquivo.
SELECT_PET_BY_OWNER_AND_NAME = """
SELECT p.id, p.name, p.birth_date, t.name
FROM pets p JOIN types t ON t.id = p.type_id
WHERE p.owner_id = %s AND p.name = %s;
"""
SELECT_PET_ROW = """
SELECT id, name, birth_date, type_id, owner_id FROM pets WHERE id = %s;
"""
SELECT_TYPE_NAME = "SELECT name FROM types WHERE id = %s;"
SELECT_MAX_OWNER_ID = "SELECT MAX(id) FROM owners;"

SELECT_OWNER_ROW = "SELECT * FROM owners WHERE id = %s;"

@pytest.fixture
def contexto():
    """Passa dados entre os steps do mesmo cenário."""
    return {}


# ---------------------------------------------------------------------------
# Funções auxiliares
# ---------------------------------------------------------------------------

def _enviar_pet(api, pets_to_delete, ler_corpo, contexto, caminho, corpo):
    """Envia o POST do pet, guarda o enviado e a resposta e registra o pet criado para a limpeza."""
    contexto["enviado"] = corpo
    resposta = api.post(caminho.format(ownerId=contexto["owner_id"]), json=corpo)
    contexto["resposta"] = resposta
    pet_id = ler_corpo(resposta).get("id")
    if pet_id is not None:
        pets_to_delete.append(pet_id)   # limpeza por SQL no fim do teste


def _pet_padrao(contexto):
    return {
        "name": "Meg",
        "birthDate": "2020-05-10",
        "type": {"id": contexto["type_id"], "name": "chinchila"},  # igual a PREPARED_PET_TYPE_NAME
    }

# O Gherkin não guarda valor vazio nem só espaços numa célula; por isso o .feature usa um nome
# e o Python traduz para o valor real.
NOMES_ESPECIAIS = {"vazio": "", "três espaços": "   "}

def _hoje_utc():
    # O documento define "hoje" em UTC. A data local do Brasil pode ser um dia antes ou depois.
    return datetime.now(timezone.utc).date()


DATAS_RELATIVAS = {
    "hoje": lambda: _hoje_utc(),
    "amanhã": lambda: _hoje_utc() + timedelta(days=1),
}

def _anos_atras(anos):
    hoje = _hoje_utc()
    try:
        return hoje.replace(year=hoje.year - anos)
    except ValueError:                     # hoje é 29/02 e o ano de destino não é bissexto
        return hoje.replace(year=hoje.year - anos, day=28)


DATAS_RELATIVAS = {
    "hoje": lambda: _hoje_utc(),
    "amanhã": lambda: _hoje_utc() + timedelta(days=1),
    "50anosAtrás": lambda: _anos_atras(50),
    "50anosE1diaAtrás": lambda: _anos_atras(50) - timedelta(days=1),
}

def _resolver_data(texto):
    if texto in DATAS_RELATIVAS:
        return DATAS_RELATIVAS[texto]().isoformat()
    return texto   # data literal, como "2099-01-01"

# ---------------------------------------------------------------------------
# Given
# ---------------------------------------------------------------------------

@given("que existe um dono válido cadastrado")
def dono_valido(prepared_owner, pets_to_delete, contexto):
    # Pedir pets_to_delete aqui garante que o pet seja apagado ANTES do dono.
    contexto["owner_id"] = prepared_owner


@given("que existe um dono sem pets e um tipo de pet")
def dono_e_tipo(prepared_owner, prepared_pet_type, pets_to_delete, contexto):
    contexto["owner_id"] = prepared_owner
    contexto["type_id"] = prepared_pet_type

@given("que existe um dono válido com um pet no banco")
def dono_com_pet(db, owner_with_pet, contexto):
    contexto["owner_id"] = owner_with_pet["owner_id"]
    contexto["pet_id"] = owner_with_pet["pet_id"]
    # A linha de antes é lida do banco e é o valor esperado no fim.
    contexto["linha_antes"] = db.execute(SELECT_PET_ROW, (contexto["pet_id"],)).fetchone()

@given("que existe um dono válido com um pet no banco")
def dono_com_pet(db, owner_with_pet, contexto):
    contexto["owner_id"] = owner_with_pet["owner_id"]
    contexto["pet_id"] = owner_with_pet["pet_id"]
    contexto["linha_antes"] = db.execute(SELECT_PET_ROW, (contexto["pet_id"],)).fetchone()
    contexto["dono_antes"] = db.execute(SELECT_OWNER_ROW, (contexto["owner_id"],)).fetchone()   # novo    

# ---------------------------------------------------------------------------
# When
# ---------------------------------------------------------------------------

@when(parsers.parse('enviar POST para "{caminho}" com o pet padrão com o nome "{descricao}"'))
def post_com_nome(api, pets_to_delete, ler_corpo, contexto, caminho, descricao):
    corpo = _pet_padrao(contexto)
    corpo["name"] = NOMES_ESPECIAIS[descricao]
    _enviar_pet(api, pets_to_delete, ler_corpo, contexto, caminho, corpo)

@when(parsers.parse('enviar POST para "{caminho}" com os dados:'))
def post_pet(api, pets_to_delete, ler_corpo, contexto, caminho, datatable):
    cabecalho, linha = datatable[0], datatable[1]
    dados = dict(zip(cabecalho, linha))
    corpo = {
        "name": dados["name"],
        "birthDate": dados["birthDate"],
        "type": {"id": int(dados["typeId"]), "name": dados["typeName"]},
    }
    _enviar_pet(api, pets_to_delete, ler_corpo, contexto, caminho, corpo)


@when(parsers.parse('enviar POST para "{caminho}" com o pet padrão sem o campo "{campo}"'))
def post_sem_campo(api, pets_to_delete, ler_corpo, contexto, caminho, campo):
    corpo = _pet_padrao(contexto)
    corpo.pop(campo)
    _enviar_pet(api, pets_to_delete, ler_corpo, contexto, caminho, corpo)

@when(parsers.parse('enviar POST para "{caminho}" com o pet padrão com o nome "{descricao}"'))
def post_com_nome(api, pets_to_delete, ler_corpo, contexto, caminho, descricao):
    corpo = _pet_padrao(contexto)
    corpo["name"] = NOMES_ESPECIAIS.get(descricao, descricao)
    _enviar_pet(api, pets_to_delete, ler_corpo, contexto, caminho, corpo)

@when(parsers.parse('enviar POST para "{caminho}" com o pet padrão com a data de nascimento "{data}"'))
def post_com_data(api, pets_to_delete, ler_corpo, contexto, caminho, data):
    corpo = _pet_padrao(contexto)
    corpo["birthDate"] = _resolver_data(data)
    _enviar_pet(api, pets_to_delete, ler_corpo, contexto, caminho, corpo)

@when(parsers.parse('enviar POST para "{caminho}" com o pet padrão com tipo "{tipo}"'))
def post_com_tipo(api, db, pets_to_delete, ler_corpo, contexto, caminho, tipo):
    if tipo == "maxIdType+1":
        # Id que não existe: o maior id de types + 1, lido do banco na hora.
        tipo_id = db.execute("SELECT MAX(id) FROM types;").fetchone()[0] + 1
    else:
        tipo_id = int(tipo)
    corpo = {
        "name": "Meg",
        "birthDate": "2020-05-10",
        "type": {"id": tipo_id, "name": "tipoInexistente"},
    }
    _enviar_pet(api, pets_to_delete, ler_corpo, contexto, caminho, corpo)

@when(parsers.parse('enviar PUT para "{caminho}" com um dono inexistente e os dados do pet'))
def put_dono_inexistente(api, db, contexto, caminho):
    dono_inexistente = db.execute(SELECT_MAX_OWNER_ID).fetchone()[0] + 1   # <- definida aqui
    ...
    contexto["resposta"] = api.put(
        caminho.format(ownerId=dono_inexistente, petId=contexto["pet_id"]), json=corpo   # <- usada aqui
    )

@when(parsers.parse('enviar PUT para "{caminho}" com um dono inexistente e os dados do pet'))
def put_dono_inexistente(api, db, contexto, caminho):
    dono_inexistente = db.execute(SELECT_MAX_OWNER_ID).fetchone()[0] + 1
    _, nome, nascimento, type_id, _ = contexto["linha_antes"]
    nome_tipo = db.execute(SELECT_TYPE_NAME, (type_id,)).fetchone()[0]
    corpo = {
        "name": nome,
        "birthDate": nascimento.isoformat(),
        "type": {"id": type_id, "name": nome_tipo},
    }
    contexto["enviado"] = corpo
    contexto["resposta"] = api.put(
        caminho.format(ownerId=dono_inexistente, petId=contexto["pet_id"]), json=corpo
    )

@when(parsers.parse('enviar DELETE para "{caminho}"'))
def apaga_pet(api, contexto, caminho):
    # {ownerId} sobra na URL deste caso, e o format ignora o que não é usado.
    contexto["resposta"] = api.delete(
        caminho.format(ownerId=contexto["owner_id"], petId=contexto["pet_id"])
    )
# ---------------------------------------------------------------------------
# Then
# ---------------------------------------------------------------------------

@then(parsers.parse("deve responder {status:d}"))
def checa_status(contexto, status):
    resposta = contexto["resposta"]
    assert resposta.status_code == status, resposta.text


@then(parsers.parse(
    'o corpo da resposta deve conter o nome "{nome}", a data de nascimento "{data}" e o tipo "{tipo}"'
))
def checa_corpo(contexto, ler_corpo, nome, data, tipo):
    corpo = ler_corpo(contexto["resposta"])
    assert corpo["name"] == nome
    assert corpo["birthDate"] == data
    assert corpo["type"]["name"] == tipo


@then(parsers.parse('o pet "{nome}" deve estar gravado no banco para esse dono'))
def pet_no_banco(db, contexto, nome):
    linha = db.execute(SELECT_PET_BY_OWNER_AND_NAME, (contexto["owner_id"], nome)).fetchone()
    assert linha is not None, f"Pet {nome} não encontrado no banco"
    _, nome_db, nascimento, tipo = linha
    enviado = contexto["enviado"]
    assert str(nascimento) == enviado["birthDate"]
    assert tipo == enviado["type"]["name"]


@then("o dono não deve ter pets no banco")
def dono_sem_pets(db, contexto):
    total = db.execute(
        "SELECT COUNT(*) FROM pets WHERE owner_id = %s;", (contexto["owner_id"],)
    ).fetchone()[0]
    assert total == 0

@then("o dono deve ter um pet com o mesmo nome cadastrado no banco")
def pet_com_mesmo_nome_no_banco(db, contexto):
    nome = contexto["enviado"]["name"]
    linha = db.execute(SELECT_PET_BY_OWNER_AND_NAME, (contexto["owner_id"], nome)).fetchone()
    assert linha is not None, f"Pet {nome!r} não encontrado no banco"

@then("o dono deve ter um pet cadastrado com a data de nascimento enviada")
def pet_com_data_no_banco(db, contexto):
    enviado = contexto["enviado"]
    linha = db.execute(
        SELECT_PET_BY_OWNER_AND_NAME, (contexto["owner_id"], enviado["name"])
    ).fetchone()
    assert linha is not None, f"Pet {enviado['name']!r} não encontrado no banco"
    assert str(linha[2]) == enviado["birthDate"]

@then("deve responder 400 ou 404")
def checa_erro_do_cliente(contexto):
    resposta = contexto["resposta"]
    # Um 500 aqui indica que a validação ficou para o banco.
    assert resposta.status_code in (400, 404), resposta.text

@then("a linha do pet deve continuar a mesma de antes")
def linha_igual_a_de_antes(db, contexto):
    depois = db.execute(SELECT_PET_ROW, (contexto["pet_id"],)).fetchone()
    assert depois == contexto["linha_antes"], f"antes={contexto['linha_antes']} depois={depois}"

@then("o pet não deve existir no banco")
def pet_nao_existe(db, contexto):
    linha = db.execute("SELECT 1 FROM pets WHERE id = %s;", (contexto["pet_id"],)).fetchone()
    assert linha is None, f"Pet {contexto['pet_id']} ainda existe"


@then("o dono deve continuar como antes no banco")
def dono_continua_igual(db, contexto):
    depois = db.execute(SELECT_OWNER_ROW, (contexto["owner_id"],)).fetchone()
    assert depois == contexto["dono_antes"], f"antes={contexto['dono_antes']} depois={depois}"
    