# tests/bdd/test_owners_bdd.py
from pytest_bdd import scenario, when, then, parsers

# Importe o OWNER de onde o test_owners.py o pega


@scenario(
    "owners.feature",          # <- é aqui que você ajusta o caminho
    "Cadastrar dono com nome e sobrenome com valor limite mínimo",
)
def test_cadastrar_dono_valor_limite_minimo():
    pass


@when(
    parsers.parse('envia POST para "{caminho}" com os dados'),
    target_fixture="response",
)
def envia_post(api, owners_to_delete, ler_corpo, datatable, caminho):
    # datatable é uma lista de linhas; a primeira é o cabeçalho
    cabecalho, *linhas = datatable
    dados = dict(zip(cabecalho, linhas[0]))

    # A tabela do CT_15 não tem "city", que é obrigatório: completa com o dono padrão
    payload = dados

    # Seu cliente já usa "/owners", então tiramos o prefixo "/api" do texto do feature
    response = api.post(caminho.removeprefix("/api"), json=payload)

    body = ler_corpo(response)
    if "id" in body:
        owners_to_delete.append(body["id"])  # limpeza no fim
    return response


@then(parsers.parse("a resposta deve ser {status:d}"))
def resposta_deve_ser(response, status):
    assert response.status_code == status, (
        f"esperava {status}, respondeu {response.status_code}: {response.text}"
    )


@then(
    parsers.parse(
        'GET do id devolvido responde dono com os dados cadastrados '
        'nome "{nome}" e sobrenome "{sobrenome}"'
    )
)
def get_do_id_devolvido(api, response, ler_corpo, nome, sobrenome):
    dono_id = ler_corpo(response)["id"]
    get = api.get(f"/owners/{dono_id}")
    corpo = ler_corpo(get)

    assert get.status_code == 200
    assert corpo["firstName"] == nome
    assert corpo["lastName"] == sobrenome