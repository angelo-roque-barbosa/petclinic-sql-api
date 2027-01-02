import pytest
from pytest_bdd import scenarios, given, when, then, parsers

scenarios("specialties.feature")

COUNT_SPECIALTIES_BY_NAME = "SELECT COUNT(*) FROM specialties WHERE name = %s;"
SELECT_SPECIALTY_NAME_BY_ID = "SELECT name FROM specialties WHERE id = %s;"

COUNT_ALL_SPECIALTIES = "SELECT COUNT(*) FROM specialties;"

COUNT_VET_SPECIALTIES = "SELECT COUNT(*) FROM vet_specialties;"

SELECT_SPECIALTY_ROW = "SELECT id, name FROM specialties WHERE id = %s;"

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

@given(parsers.parse('que não existe uma especialidade com o nome "{nome}" no banco'))
def especialidade_nao_existe(db, contexto, nome):
    total = db.execute(COUNT_SPECIALTIES_BY_NAME, (nome,)).fetchone()[0]
    assert total == 0, f"Pré-condição falhou: já existe uma especialidade '{nome}' no banco"

@given("que o total de especialidades no banco foi guardado")
def guarda_total_especialidades(db, contexto):
    contexto["total_antes"] = db.execute(COUNT_ALL_SPECIALTIES).fetchone()[0]

@given("existem duas especialidades no banco, a segunda é só de controle")
def duas_especialidades(db, prepared_specialty, second_specialty, contexto):
    contexto["specialty_id"] = prepared_specialty
    contexto["controle_id"] = second_specialty
    # A linha de antes é lida do banco e é o valor esperado no fim.
    contexto["controle_antes"] = db.execute(SELECT_SPECIALTY_ROW, (second_specialty,)).fetchone()    

@given("o total de ligações entre veterinários e especialidades foi guardado")
def guarda_total_ligacoes(db, contexto):
    contexto["ligacoes_antes"] = db.execute(COUNT_VET_SPECIALTIES).fetchone()[0]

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

@when(parsers.parse('enviar POST para "{caminho}" com o corpo "{descricao}"'))
def post_especialidade_com_corpo(api, specialties_to_delete, ler_corpo, contexto, caminho, descricao):
    corpo = CORPOS_INVALIDOS[descricao]
    contexto["enviado"] = corpo
    resposta = api.post(caminho, json=corpo)
    contexto["resposta"] = resposta
    specialty_id = ler_corpo(resposta).get("id")
    if specialty_id is not None:
        specialties_to_delete.append(specialty_id)   # só entra se a API gravar, o que seria um bug        

@when(parsers.parse('enviar PUT para "{caminho}" com o nome "{nome}"'))
def put_especialidade(api, contexto, caminho, nome):
    corpo = {"name": nome}   # o id vai na URL; no corpo ele é readOnly
    contexto["enviado"] = corpo
    contexto["resposta"] = api.put(caminho.format(specialtyId=contexto["specialty_id"]), json=corpo)

@when(parsers.parse('enviar DELETE para "{caminho}"'))
def apaga_especialidade(api, contexto, caminho):
    contexto["resposta"] = api.delete(caminho.format(specialtyId=contexto["specialty_id"]))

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

@then("o total de especialidades no banco deve continuar o mesmo")
def total_especialidades_igual(db, contexto):
    depois = db.execute(COUNT_ALL_SPECIALTIES).fetchone()[0]
    antes = contexto["total_antes"]
    assert depois == antes, f"specialties: {antes} -> {depois}"

@then("a especialidade deve ter o novo nome no banco, no mesmo id")
def especialidade_renomeada(db, contexto):
    linha = db.execute(SELECT_SPECIALTY_ROW, (contexto["specialty_id"],)).fetchone()
    assert linha is not None, f"Especialidade {contexto['specialty_id']} não encontrada no banco"
    assert linha[1] == contexto["enviado"]["name"], f"nome gravado: {linha[1]!r}"


@then("a especialidade de controle deve continuar a mesma no banco")
def controle_igual(db, contexto):
    depois = db.execute(SELECT_SPECIALTY_ROW, (contexto["controle_id"],)).fetchone()
    assert depois == contexto["controle_antes"], f"antes={contexto['controle_antes']} depois={depois}"

@then("a especialidade não deve existir no banco")
def especialidade_nao_existe_mais(db, contexto):
    linha = db.execute(SELECT_SPECIALTY_ROW, (contexto["specialty_id"],)).fetchone()
    assert linha is None, f"Especialidade {contexto['specialty_id']} ainda existe: {linha}"


@then("o total de ligações entre veterinários e especialidades deve continuar o mesmo")
def ligacoes_iguais(db, contexto):
    depois = db.execute(COUNT_VET_SPECIALTIES).fetchone()[0]
    antes = contexto["ligacoes_antes"]
    assert depois == antes, f"vet_specialties: {antes} -> {depois}"
    