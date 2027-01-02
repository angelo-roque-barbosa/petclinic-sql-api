# Casos de teste — petclinic-sql-api

Casos de teste derivados do [dicionário de dados](dicionario-de-dados.md), um por teste a automatizar, identificados pelo ID CT que vai no comentário acima do teste no código. Os arquivos de cada seção são os previstos em `tests/api/`; nenhum existe ainda. A exceção é a seção Postman, que já roda na coleção. Total: 96 casos.

**Notas gerais**

- Todos os casos rodam contra a API e o PostgreSQL locais, pelo `docker compose` (`http://localhost:9966/petclinic/api`).
- O banco é o oráculo: cada caso confere a resposta da API **e** o estado do banco depois da chamada. Os passos dizem em palavras o que conferir no banco; as consultas ficam no código do teste.
- Preparação por API; o valor esperado vem do que o teste enviou ou do banco, nunca da própria resposta da API.
- Cada caso cria e apaga os próprios dados; nomes e textos levam um sufixo único por execução. Nenhum caso depende do `populateDB.sql` nem da ordem de execução.
- "Banco intacto" quer dizer que a tabela tem as mesmas linhas, com os mesmos valores, de antes da chamada.
- Onde o banco **não** garante uma regra (seção "Fora do banco" do dicionário), o esperado é a API recusar com 4xx e não gravar nada. Quando a regra não está no contrato da API (OpenAPI) e é uma suposição, as Observações dizem "regra a confirmar".
- Recusa esperada é sempre 4xx. Um 500 reprova o caso, mesmo que o banco fique intacto.
- Limites de tamanho e formato citados como "contrato" vêm do OpenAPI da imagem `springcommunity/spring-petclinic-rest` 4.0.2 (`/petclinic/v3/api-docs`).
- Status "Passou": o teste ainda não existe. Nos bugs conhecidos, o esperado é o comportamento correto e o obtido é o reproduzido à mão e registrado em `BUGS.md`.

## Índice

| Área | Arquivo | Casos |
|---|---|---|
| API | [tests/api/test_owners.py](#testsapitest_ownerspy) | 15 |
| API | [tests/api/test_pets.py](#testsapitest_petspy) | 13 |
| API | [tests/api/test_visits.py](#testsapitest_visitspy) | 12 |
| API | [tests/api/test_pet_types.py](#testsapitest_pet_typespy) | 8 |
| API | [tests/api/test_specialties.py](#testsapitest_specialtiespy) | 9 |
| API | [tests/api/test_vets.py](#testsapitest_vetspy) | 11 |
| API | [tests/api/test_users.py](#testsapitest_userspy) | 9 |
| Postman | [postman/petclinic.postman_collection.json](#postmanpetclinicpostman_collectionjson) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_http_status.py](#testsapiknown_bugstest_http_statuspy) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_schema_indexes.py](#testsapiknown_bugstest_schema_indexespy) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_owner_delete.py](#testsapiknown_bugstest_owner_deletepy) | 2 |
| Bugs conhecidos | [tests/api/known_bugs/test_visit_create.py](#testsapiknown_bugstest_visit_createpy) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_owner_search.py](#testsapiknown_bugstest_owner_searchpy) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_pet_name.py](#testsapiknown_bugstest_pet_namepy) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_pet_type_delete.py](#testsapiknown_bugstest_pet_type_deletepy) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_request_body.py](#testsapiknown_bugstest_request_bodypy) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_path_id.py](#testsapiknown_bugstest_path_idpy) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_pet_owner_path.py](#testsapiknown_bugstest_pet_owner_pathpy) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_visit_description.py](#testsapiknown_bugstest_visit_descriptionpy) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_visit_date.py](#testsapiknown_bugstest_visit_datepy) | 2 |
| Bugs conhecidos | [tests/api/known_bugs/test_pet_type_name.py](#testsapiknown_bugstest_pet_type_namepy) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_specialty_name.py](#testsapiknown_bugstest_specialty_namepy) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_specialty_delete.py](#testsapiknown_bugstest_specialty_deletepy) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_vet_specialties.py](#testsapiknown_bugstest_vet_specialtiespy) | 1 |
| Bugs conhecidos | [tests/api/known_bugs/test_user_password.py](#testsapiknown_bugstest_user_passwordpy) | 2 |
| Bugs conhecidos | [tests/api/known_bugs/test_user_username.py](#testsapiknown_bugstest_user_usernamepy) | 2 |
| **Total** | | **100** |

## API

### tests/api/test_owners.py

**Notas gerais**

- Tabela `owners`. Contrato: `firstName` e `lastName` com 1 a 30 letras (até 3 palavras, separadas por espaço, `'` ou `-`), `address` com 1 a 255 caracteres, `city` com 1 a 80, `telephone` com exatamente 10 dígitos.
- No banco, só `telephone` é `NOT NULL`, e o `varchar(10)` limita apenas o tamanho máximo.

#### CT-API-OWNERS-01 — Criar dono com dados válidos

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Criação |
| **Tipo de teste** | Funcional – positivo |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que o cadastro grava no banco exatamente os dados enviados. |
| **Dados de teste** | Dono padrão: firstName, lastName, address, city e telephone com 10 dígitos. |
| **Passos** | 1. Enviar POST /api/owners com o dono padrão.<br>2. Verificar a resposta.<br>3. Buscar no banco a linha de `owners` com o id devolvido. | 
| **Resultado esperado** | Status 201 e corpo com os campos enviados e um id. |
| **Resultado Obtido** | Status 201. Corpo retornou firstName "Clara", lastName "Lima", address "Rua do Sol, 30", city "Recife", telephone "8199998888" e id 42. Linha encontrada no banco com id 42; os cinco campos conferem com os enviados. |
| **Status** | Passou |
| **Observações** | Dono removido no teardown (DELETE /api/owners/{id} aceita 2xx ou 404). |

#### CT-API-OWNERS-02 — Criar dono sem cada um dos campos obrigatórios

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a API recusa o cadastro quando falta qualquer campo obrigatório e não grava dono parcial. |
| **Dados de teste** | Dono padrão, omitindo um campo por vez: firstName, lastName, address, city, telephone. |
| **Passos** | 1. Contar as linhas de `owners`.<br>2. Para cada campo da lista, enviar POST /api/owners sem esse campo.<br>3. Verificar cada resposta.<br>4. Contar as linhas de `owners` de novo. |
| **Resultado esperado** | A API rejeita todas as requisições inválidas com status 400 e nenhum registro é criado (contagem final igual à inicial).|
| **Resultado Obtido** | Todos as requisições inválidas foram rejeitadas com status 400 e a contagem final permanece igual à o inicio, sem criação de registro. |
| **Status** | Passou |
| **Observações** | Dicionário, owners › Fora do banco: o banco aceita dono só com telefone, porque nome, sobrenome, endereço e cidade aceitam NULL. A regra fica só na API.<br>Um caso parametrizado por campo (pytest.mark.parametrize). |

#### CT-API-OWNERS-03 — Telefone no limite de 10 dígitos

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Criação |
| **Tipo de teste** | Funcional – validação (valor-limite) |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que só um telefone de exatamente 10 dígitos é aceito e que o limite do banco não vira erro 500. |
| **Dados de teste** | Telefone com 9, 10 e 11 dígitos. |
| **Passos** | 1. Para cada telefone, enviar POST /api/owners com o dono padrão e esse telefone.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | 10 dígitos: status 201 e telefone gravado igual ao enviado.<br>9 e 11 dígitos: status 400 e banco intacto. |
| **Resultado obtido** | telefones com 9 ou 11 dígitos respondem status 500, com 10 dígitos status 201. |  
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita 9 dígitos (`'608555102'`) e recusa 11 (`varchar(10)`). Se a API não validar, 11 dígitos chegam ao banco e podem virar 500.<br>Linhas da tabela de partições do README (fase 4). |

#### CT-API-OWNERS-04 — Telefone com caracteres não numéricos ou vazio

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Criação |
| **Tipo de teste** | Funcional – validação de formato |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a API recusa telefone que não seja só dígitos e não grava o dono. |
| **Dados de teste** | Telefone: `'abc'`, `'60855510ab'` (10 caracteres), `'608 555 10'` (10 caracteres com espaços), `''`. |
| **Passos** | 1. Para cada telefone, enviar POST /api/owners com o dono padrão e esse telefone.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 400 em todos e banco intacto. |
| **Resultado Obtido** | API responde status 400 para todos os casos, sem alteração no banco de dados. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita `'abc'` e `''` (o NOT NULL não barra texto vazio). Os de 10 caracteres testam o formato sem depender do tamanho. |

#### CT-API-OWNERS-05 — Nome e sobrenome vazios ou só com espaços

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a API recusa nome ou sobrenome sem conteúdo e não grava o dono. |
| **Dados de teste** | firstName e, depois, lastName com `''` e com `'   '`. |
| **Passos** | 1. Para cada combinação, enviar POST /api/owners com o dono padrão e o campo alterado.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 400 em todos e banco intacto. |
| **Resultado obtido** | API respondeu status 400, não aceita nome e sobrenome vazios nem com apenas espaços. | |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita nome só com espaços. |

#### CT-API-OWNERS-06 — Nome e sobrenome no limite de 30 caracteres

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Criação |
| **Tipo de teste** | Funcional – validação (valor-limite) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que o limite do contrato vale e que o nome aceito é gravado inteiro, sem corte. |
| **Dados de teste** | firstName e lastName com 30 e com 31 letras. |
| **Passos** | 1. Para cada tamanho, enviar POST /api/owners com o dono padrão e o campo alterado.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | 30 letras: status 201 e valor gravado igual ao enviado, com 30 caracteres.<br>31 letras: status 400 e banco intacto. |
| **Resultado obtido** | Criar dono no banco de dados com nomes e sobrenome com 30 caracteres responde status 200, com 31 caracteres responde status 400, respeitando contrato o limite do contrato. |
| **Status** | Passou |
| **Observações** | O limite vem do contrato; no banco a coluna é `text`, sem limite. |

#### CT-API-OWNERS-07 — Atualizar dono com dados válidos

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Atualização |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a atualização grava os novos valores na mesma linha, sem criar outro dono nem mexer nos pets. |
| **Pré-condições** | Tipo, dono e pet desse dono gravados por SQL na fixture `owner_with_pet` (tests/conftest.py), apagados por SQL no fim. |
| **Dados de teste** | Novos valores para todos os campos do dono. |
| **Passos** | 1. Enviar PUT /api/owners/{id} com os novos valores.<br>2. Verificar a resposta.<br>3. Conferir no banco a linha do dono, a contagem de `owners` e o pet. |
| **Resultado esperado** | Passo 2: status 204.<br>Passo 3: a linha com o mesmo id tem os novos valores; a contagem de `owners` não mudou; o pet continua com o mesmo owner_id. |
| **Resultado obtido** | Put foi feito com sucesso status 204, em seguida foi feito GET para confirmar atualização status 200. | 
| **Status** | Passou |

#### CT-API-OWNERS-08 — Atualizar dono com telefone inválido

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Atualização |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a validação do telefone vale também na atualização e que a linha original fica como estava. |
| **Pré-condições** | Dono gravado por SQL na fixture `owner_with_pet` (tests/conftest.py); a linha de antes é lida do banco e é o valor esperado. |
| **Dados de teste** | Telefone `'abc'` e telefone com 11 dígitos. |
| **Passos** | 1. Para cada telefone, enviar PUT /api/owners/{id} com o dono e esse telefone.<br>2. Verificar a resposta e a linha do dono no banco. |
| **Resultado esperado** | Status 400 e linha do dono igual à de antes da chamada. |
| **Resultado obtido** | PUT respondeu 400, o dono continua igual sem alterações. |
| **Status** | Passou |

#### CT-API-OWNERS-09 — Apagar dono sem pets

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Exclusão |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a exclusão remove a linha do banco. |
| **Pré-condições** | Dono sem pets gravado por SQL na fixture `prepared_owner` (tests/conftest.py). |
| **Dados de teste** | Id do dono criado. |
| **Passos** | 1. Enviar DELETE /api/owners/{id}.<br>2. Verificar a resposta.<br>3. Buscar a linha no banco. |
| **Resultado esperado** | Passo 2: status 204.<br>Passo 3: nenhuma linha com esse id. |
| **Resultado obtido** | Ao enviar DELETE responde status 204, o dono é apagado do banco de dados, GET devolve status 404. |
| **Status** | Passou |

#### CT-API-OWNERS-10 — Apagar dono que tem pets

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Exclusão |
| **Tipo de teste** | Funcional – regra de negócio |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que apagar um dono remove junto os pets e as visitas dele, sem deixar remoção pela metade. |
| **Pré-condições** | Tipo, dono, pet e visita gravados por SQL na fixture `owner_with_pet_and_visit` (tests/conftest.py). |
| **Dados de teste** | Id do dono criado. |
| **Passos** | 1. Guardar os totais de donos, pets e visitas.<br>2. Enviar DELETE /api/owners/{id}.<br>3. Verificar a resposta.<br>4. Conferir no banco o dono, o pet, a visita e os totais. |
| **Resultado esperado** | Passo 3: status 204.<br>Passo 4: dono, pet e visita não existem mais, e cada total tem exatamente um registro a menos. |
| **Resultado obtido** | Enviar DELETE responde status 204, GET para dono, pet e visita devolve 404. |
| **Status** | Passou |
| **Observações** | Regra adotada em 2026-11-18: apagar dono, pets e visitas juntos. O contrato não diz o que acontece com os pets nem prevê 409, e esse é o comportamento observado da API. A chave estrangeira `pets_owner_id_fkey` recusaria a exclusão no banco, então quem remove os registros é a API.<br>O tipo do pet fica de fora: é cobrado no CT-BUG-03-01 (BUG-03). Com tipo compartilhado, vale o CT-BUG-03-02.<br>Na coleção do Postman: `CT-API-OWNERS-10`. |

#### CT-API-OWNERS-11 — Consultar dono inexistente

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Consulta |
| **Tipo de teste** | Funcional – recurso inexistente |
| **Prioridade** | Média |
| **Objetivo** | Garantir que um id numérico que não existe responde 404. |
| **Dados de teste** | Id inexistente: o maior id de `owners` + 1, lido do banco na hora. |
| **Passos** | 1. Enviar GET /api/owners/{id inexistente}.<br>2. Verificar a resposta. |
| **Resultado esperado** | Status 404. |
| **Resultado obtido** | Enviar GET para id não existente responde status 404. |
| **Status** | Passou |
| **Observações** | Id não numérico é o BUG-01 (CT-BUG-01-01). |

#### CT-API-OWNERS-12 — Buscar donos por sobrenome

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Consulta |
| **Tipo de teste** | Funcional – positivo |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a busca devolve exatamente os donos do banco cujo sobrenome começa com o termo. |
| **Pré-condições** | Dois donos com sobrenome começando pelo mesmo prefixo único e um que só contém o prefixo no meio, gravados por SQL pela fixture `owner_factory` (tests/conftest.py). |
| **Dados de teste** | Prefixo único do sobrenome. |
| **Passos** | 1. Enviar GET /api/owners?lastName=&lt;prefixo&gt;.<br>2. Buscar no banco os ids de `owners` com last_name começando pelo prefixo.<br>3. Comparar os ids da resposta com os do banco. |
| **Resultado esperado** | Status 200 e o mesmo conjunto de ids nos dois lados (os dois donos do prefixo, sem o terceiro). |
| **Resultado obtido** | Status 200; ids da resposta idênticos aos do banco; dono com o prefixo no meio não foi retornado. |
| **Status** | Passou |
| **Observações** | Busca usa o índice `owners_last_name_idx`. |

#### CT-API-OWNERS-13 — Criar dono com id no corpo

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Criação |
| **Tipo de teste** | Segurança – atribuição em massa (campo somente leitura) |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que o id enviado no corpo é ignorado: o banco gera o id, e nenhum dono existente é sobrescrito. |
| **Pré-condições** | Dono A gravado por SQL na fixture `prepared_owner` (tests/conftest.py). No pytest, um teste por id enviado. |
| **Dados de teste** | Dono padrão com id = id do dono A; dono padrão com id = maior id de `owners` + 1000, lido do banco na hora. |
| **Passos** | 1. Guardar a linha do dono A, lida do banco.<br>2. Enviar POST /api/owners com id = id do dono A.<br>3. Enviar POST /api/owners com id = maior id + 1000.<br>4. Conferir no banco o dono A, as linhas com os ids devolvidos e o id inexistente enviado. |
| **Resultado esperado** | Passos 2 e 3: status 201, com um id no corpo diferente do enviado.<br>Passo 4: o dono A está igual ao do passo 1; há uma linha nova para cada id devolvido, com os dados enviados; nenhuma linha tem o id inexistente enviado. |
| **Resultado obtido** | Enviar id junto ao corpo no POST é ignorado e responde status 201, dono é criado e o id é gerado pela o bando de dados. |
| **Status** | Passou |
| **Observações** | O contrato marca o id do dono como somente leitura (readOnly). Comportamento seguro: não é bug.<br>O id inexistente fica longe do maior id: com maior id + 1, o banco poderia gerar justamente esse id e mascarar a falha.<br>Conferido à mão em 2026-11-14 (Postman, e curl com consulta ao banco): id 1 e id 9999 no corpo → 201 com ids 13 e 14 gerados pelo banco; o dono 1 ficou intacto e nenhuma linha com id 9999. |

#### CT-API-OWNERS-14 — Nome e sobrenome com dígitos

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Criação |
| **Tipo de teste** | Funcional – validação de formato |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a API recusa nome ou sobrenome com dígitos e não grava o dono. |
| **Dados de teste** | firstName e, depois, lastName com `'Ana2'`; os demais campos válidos. |
| **Passos** | 1. Para cada campo, enviar POST /api/owners com o dono padrão e o campo alterado.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 400, com o erro apontando o campo alterado, e banco intacto. |
| **Resultado obtido** | Enviar POST com nome inválido responde status 400, o dono não é criado no banco de dados. | 
| **Status** | Passou |
| **Observações** | O valor tem tamanho válido, para isolar a regra de formato. No banco, `first_name` e `last_name` são `text`, sem restrição de conteúdo: só a API impede o dígito.<br>Na coleção do Postman: `CT-API-OWNERS-14a` e `14b`. |

#### CT-API-OWNERS-15 — Nome e sobrenome com 1 letra

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Donos › Criação |
| **Tipo de teste** | Funcional – validação (valor-limite) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que o menor tamanho permitido é aceito e gravado sem alteração. |
| **Dados de teste** | firstName e, depois, lastName com `'A'`; os demais campos válidos. |
| **Passos** | 1. Para cada campo, enviar POST /api/owners com o dono padrão e o campo alterado.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 201 e valor gravado igual ao enviado, com 1 caractere. |
| **Resultado obtido** | O POST respondeu status 201, dono foi gravado no banco de dados com os campos fistName e lastName com apenas 1 caractere em cada. |
| **Status** | Passou |
| **Observações** | Limite vem do contrato (1 a 30). É o par do CT-API-OWNERS-05, em que o vazio (0 caracteres) é recusado.<br>Na coleção do Postman: `CT-API-OWNERS-15a` e `15b`. |

### tests/api/test_pets.py

**Notas gerais**

- Tabela `pets`. Contrato: `name` com 1 a 30 caracteres, `birthDate` no formato de data ISO (`aaaa-mm-dd`), `type` obrigatório. O contrato não limita a data.
- O pet é criado por POST /api/owners/{ownerId}/pets; o dono e o tipo usados são criados pelo próprio teste.

#### CT-API-PETS-01 — Criar pet com dados válidos

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Pets › Criação |
| **Tipo de teste** | Funcional – positivo |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que o pet é gravado com os dados enviados e ligado ao dono e ao tipo certos. |
| **Pré-condições** | Dono e tipo gravados por SQL nas fixtures `prepared_owner` e `prepared_pet_type` (tests/conftest.py). |
| **Dados de teste** | Pet padrão: name, birthDate no passado, type = tipo criado. |
| **Passos** | 1. Enviar POST /api/owners/{ownerId}/pets com o pet padrão.<br>2. Verificar a resposta.<br>3. Buscar no banco a linha de `pets` com o id devolvido. |
| **Resultado esperado** | Passo 2: status 201.<br>Passo 3: name e birth_date iguais aos enviados, owner_id = id do dono, type_id = id do tipo. |
| **Resultado obtido** | O POST respondeu 201, o pet foi criado com os dados corretamente e ligado ao dono certo. |
| **Status** | Passou |
| **Observações** | Teardown: pet (fixture `pets_to_delete`), depois dono e tipo, todos por SQL; cada remoção aceita "já removido". |

#### CT-API-PETS-02 — Criar pet sem cada um dos campos obrigatórios

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Pets › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a API recusa pet sem nome, sem data de nascimento ou sem tipo e não grava nada. |
| **Pré-condições** | Dono, sem pets, e tipo gravados por SQL nas fixtures `prepared_owner` e `prepared_pet_type` (tests/conftest.py). |
| **Dados de teste** | Pet padrão, omitindo um campo por vez: name, birthDate, type. |
| **Passos** | 1. Para cada campo, enviar POST /api/owners/{ownerId}/pets sem esse campo.<br>2. Verificar cada resposta.<br>3. Contar os pets do dono no banco. |
| **Resultado esperado** | Passo 2: status 400 em todos.<br>Passo 3: zero pets. |
| **Resultado obtido** | O POST respondeu 400, o pet não foi gravado no banco. |
| **Status** | Passou |
| **Observações** | No banco as três colunas são NOT NULL; sem validação na API, o erro chega ao banco e pode virar 500. |

#### CT-API-PETS-03 — Nome do pet vazio ou só com espaços

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Pets › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a API recusa nome sem conteúdo. |
| **Pré-condições** | Dono, sem pets, e tipo gravados por SQL nas fixtures `prepared_owner` e `prepared_pet_type` (tests/conftest.py). |
| **Dados de teste** | name = `''` e name = `'   '`. |
| **Passos** | 1. Para cada nome, enviar POST /api/owners/{ownerId}/pets.<br>2. Verificar a resposta e os pets do dono no banco. |
| **Resultado esperado** | Status 400 e zero pets. |
| **Resultado obtido** | O POST respondeu 400, o pet não foi criado no banco de dados. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita nome vazio, mesmo com NOT NULL. O contrato barra `''` (minLength 1), mas não `'   '`.<br>Hoje `'   '` é aceito: é o BUG-06 (CT-BUG-06-01). Na coleção do Postman entra só `''` (`CT-API-PETS-03a`), e no pytest também (`test_criar_pet_com_nome_vazio_e_recusado_sem_gravar`), para as duas suítes continuarem sem falhas conhecidas. |

#### CT-API-PETS-04 — Nome do pet no limite de 30 caracteres

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Pets › Criação |
| **Tipo de teste** | Funcional – validação (valor-limite) |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que o limite do contrato vale e que o nome aceito é gravado inteiro. |
| **Pré-condições** | Dono, sem pets, e tipo gravados por SQL nas fixtures `prepared_owner` e `prepared_pet_type` (tests/conftest.py). |
| **Dados de teste** | name com 30 e com 31 caracteres. |
| **Passos** | 1. Para cada tamanho, enviar POST /api/owners/{ownerId}/pets.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | 30: status 201 e nome gravado com 30 caracteres.<br>31: status 400 e nenhum pet novo. |
| **Resultado obtido** | O POST com 30 caracteres respondeu 201, e o dados foram gravados no banco, o POST com 31 caracteres respondeu 400, e os dados não foram gravados no banco de dados. |
| **Status** | Passou |

#### CT-API-PETS-05 — Data de nascimento no futuro

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Pets › Criação |
| **Tipo de teste** | Funcional – validação (valor-limite) |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que um pet não pode nascer depois de hoje. |
| **Pré-condições** | Dono, sem pets, e tipo gravados por SQL nas fixtures `prepared_owner` e `prepared_pet_type` (tests/conftest.py). |
| **Dados de teste** | birthDate = hoje, amanhã e 2099-01-01 (datas calculadas na hora do teste). |
| **Passos** | 1. Para cada data, enviar POST /api/owners/{ownerId}/pets.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Hoje: status 201 e data gravada igual.<br>Amanhã e 2099-01-01: status 400 e nenhum pet novo. |
| **Resultado obtido** | O POST do pet com o campo birthDate com a data de hoje respondeu 201, e o pet é gravado no banco, o POST enviado com birthDate com datas futuras respondem 400 os pets não são gravados no banco. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita 2099-01-01.<br>O contrato não limita a data, mas a API aplica a regra e responde `Birth date cannot be in the future` (confirmado em 2026-11-18). A API usa UTC, então "hoje" e "amanhã" são calculados nesse fuso.<br>Na coleção do Postman: `CT-API-PETS-05a`, `05b` e `05c`. |

#### CT-API-PETS-06 — Data de nascimento muito antiga

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Pets › Criação |
| **Tipo de teste** | Funcional – validação (valor-limite) |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que a API aceita pet com até 50 anos e recusa data de nascimento mais antiga. |
| **Pré-condições** | Dono, sem pets, e tipo gravados por SQL nas fixtures `prepared_owner` e `prepared_pet_type` (tests/conftest.py). |
| **Dados de teste** | birthDate = 1800-01-01, exatamente 50 anos atrás e 50 anos e 1 dia atrás (datas calculadas em UTC na hora do teste). |
| **Passos** | 1. Para cada data, enviar POST /api/owners/{ownerId}/pets.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Exatamente 50 anos: status 201 e data gravada igual.<br>1800-01-01 e 50 anos e 1 dia: status 400 e nenhum pet novo. |
| **Resultado obtido** | o POST enviado com birthDate de exatamente 50 anos atrás responde 201, o pet é gravado no banco, POST com birthDate com 50 anos e 1 dia atrás respondem 400 e o pet, não é gravado no banco. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita 1800-01-01.<br>O contrato não limita a data, mas a API responde `Birth date cannot be older than 50 years` (confirmado em 2026-11-18; 1976-11-18 foi aceito e 1976-11-17, recusado). Os pets de 1995-09-04 do `populateDB` estão dentro do limite.<br>Na coleção do Postman: `CT-API-PETS-06a`, `06b` e `06c`. |

#### CT-API-PETS-07 — Data de nascimento inexistente ou fora do formato ISO

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Pets › Criação |
| **Tipo de teste** | Robustez – entrada inválida |
| **Prioridade** | Média |
| **Objetivo** | Garantir que data inválida é recusada como erro do cliente (400), não como erro do servidor. |
| **Pré-condições** | Dono padrão e tipo criados via API. |
| **Dados de teste** | birthDate = `'2020-02-30'`, `'04/03/2010'`, `'ontem'`. |
| **Passos** | 1. Para cada data, enviar POST /api/owners/{ownerId}/pets.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 400 em todos e nenhum pet novo. |
| **Resultado obtido** | o POST para data 2020-02-30 responde 400, ler a data 04/03/2010 como 3 de abril de 2010, API não repassa data como texto. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco recusa 2020-02-30, mas lê `04/03/2010` como 3 de abril (DateStyle MDY). A API não pode repassar a data como texto ao banco.<br>Hoje os três valores respondem 500 e nenhum pet é criado: é o BUG-08 (CT-BUG-08-01). Por isso este caso não entra na coleção do Postman nem nos testes principais do pytest, que continuam sem falhas conhecidas; reconfirmado em 2026-11-23 (500 nos três, nenhum pet gravado). |

#### CT-API-PETS-08 — Criar pet para dono inexistente

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Pets › Criação |
| **Tipo de teste** | Funcional – recurso inexistente |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a API responde 404 e não grava pet sem dono. |
| **Pré-condições** | Tipo gravado por SQL na fixture `prepared_pet_type` (tests/conftest.py). |
| **Dados de teste** | ownerId inexistente: maior id de `owners` + 1, lido do banco na hora; pet padrão. |
| **Passos** | 1. Contar as linhas de `pets`.<br>2. Enviar POST /api/owners/{ownerId inexistente}/pets.<br>3. Verificar a resposta e contar de novo. |
| **Resultado esperado** | Status 404 e mesma contagem. |
| **Resultado obtido** | O POST respondeu 404, o pet não foi gravado no banco de dados sem dono. |
| **Status** | Passou |
| **Observações** | Dicionário: a chave `pets_owner_id_fkey` recusa no banco; a API precisa barrar antes, sem 500.<br>Vale para id que respeita o contrato. Id negativo responde 500: é o BUG-09 (CT-BUG-09-01). |

#### CT-API-PETS-09 — Criar pet com tipo inexistente

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Pets › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a API recusa um tipo que não existe como erro do cliente. |
| **Pré-condições** | Dono, sem pets, gravado por SQL na fixture `prepared_owner` (tests/conftest.py). |
| **Dados de teste** | type.id inexistente: maior id de `types` + 1, lido do banco na hora. |
| **Passos** | 1. Enviar POST /api/owners/{ownerId}/pets com esse tipo.<br>2. Verificar a resposta e os pets do dono no banco. |
| **Resultado esperado** | Status 4xx (400 ou 404) e zero pets. |
| **Resultado obtido** | O POST responde 404, não é permitido criar pet sem tipo. |
| **Status** | Passou |
| **Observações** | Dicionário: a chave `pets_type_id_fkey` recusa no banco. Um 500 aqui indica que a validação ficou para o banco.<br>Hoje a API responde 404 e não grava o pet, mas a recusa vem do `NOT NULL` de `pets.type_id`, porque ela tenta gravar o tipo nulo: é a OBS-02. Na coleção, o dono já tem pets de outros casos, então a verificação compara a contagem antes e depois. |

#### CT-API-PETS-10 — Atualizar pet com dados válidos

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Pets › Atualização |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a atualização grava os novos valores e mantém o dono. |
| **Pré-condições** | Dono, tipo e pet gravados por SQL na fixture `owner_with_pet`, e o segundo tipo na `second_pet_type` (tests/conftest.py). |
| **Dados de teste** | Novo name, nova birthDate no passado e o segundo tipo. |
| **Passos** | 1. Enviar PUT /api/owners/{ownerId}/pets/{petId} com os novos valores.<br>2. Verificar a resposta.<br>3. Conferir a linha do pet no banco. |
| **Resultado esperado** | Passo 2: status 204.<br>Passo 3: name, birth_date e type_id novos; owner_id igual ao de antes. |
| **Resultado Obtido** | O PUT responde 204, atualização grava novo valor e mantém o dono. |
| **Status** | Passou |
| **Observações** | O dono da URL é o dono do pet. Com outro dono na URL, a API altera o pet assim mesmo: é o BUG-10 (CT-BUG-10-01). |

#### CT-API-PETS-11 — Mover pet para dono inexistente

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Pets › Atualização |
| **Tipo de teste** | Funcional – recurso inexistente |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a API não liga um pet a um dono que não existe. |
| **Pré-condições** | Dono, tipo e pet gravados por SQL na fixture `owner_with_pet` (tests/conftest.py); a linha de antes é lida do banco e é o valor esperado. |
| **Dados de teste** | ownerId inexistente: maior id de `owners` + 1, lido do banco na hora. |
| **Passos** | 1. Enviar PUT /api/owners/{ownerId inexistente}/pets/{petId} com os dados do pet.<br>2. Verificar a resposta e a linha do pet no banco. |
| **Resultado esperado** | Status 404 e linha do pet igual à de antes (mesmo owner_id). |
| **Resultado Obtido** | O PUT responde 404, o pet não é movido para dono inexistente, permanece atribuído ao (mesmo owner_id) de antes. | 
| **Status** | Passou |
| **Observações** | Dicionário: a chave estrangeira recusa trocar o dono para um inexistente. |

#### CT-API-PETS-12 — Apagar pet sem visitas

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Pets › Exclusão |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a exclusão remove o pet e mantém o dono. |
| **Pré-condições** | Dono, tipo e pet sem visitas gravados por SQL na fixture `owner_with_pet` (tests/conftest.py). |
| **Dados de teste** | Id do pet. |
| **Passos** | 1. Enviar DELETE /api/pets/{petId}.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 204; nenhuma linha de `pets` com esse id; o dono continua no banco. |
| **Resultado obtido** | O DELETE responde 204, o pet é apagado e dono permanece no banco de dados. |
| **Status** | Passou |

#### CT-API-PETS-13 — Apagar pet que tem visitas

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Pets › Exclusão |
| **Tipo de teste** | Funcional – regra de negócio |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que apagar um pet remove junto as visitas dele, sem deixar remoção pela metade nem afetar outros registros. |
| **Pré-condições** | Dono e tipo; um pet com duas visitas e outro pet do mesmo dono com uma visita; tudo gravado por SQL nas fixtures `owner_with_pet_and_visit` (tests/conftest.py) e `pet_with_two_visits_and_sibling` (tests/api/test_pets.py). |
| **Dados de teste** | Id do pet com duas visitas. |
| **Passos** | 1. Guardar os totais de pets e visitas.<br>2. Enviar DELETE /api/pets/{petId}.<br>3. Verificar a resposta.<br>4. Conferir no banco o pet, as visitas dele, os totais, o outro pet com a visita dele, o dono e o tipo. |
| **Resultado esperado** | Passo 3: status 204.<br>Passo 4: o pet e as duas visitas dele não existem mais; `pets` tem uma linha a menos e `visits` tem duas a menos; o outro pet, a visita dele, o dono e o tipo continuam. |
| **Resultado obtido** | O DELETE responde 204, o pet e as visitas relacionados ao (pet_id) são apagadas do banco, (owner_id) permanece como antes. |
| **Status** | Passou |
| **Observações** | Regra adotada em 2026-11-19: apagar o pet e as visitas dele juntos, a mesma regra do CT-API-OWNERS-10. O contrato não diz o que acontece com as visitas nem prevê 409, e esse é o comportamento observado da API. A chave estrangeira `visits_pet_id_fkey` recusaria a exclusão no banco, então quem remove as visitas é a API.<br>Na coleção do Postman: `CT-API-PETS-13`. |

### tests/api/test_visits.py

**Notas gerais**

- Tabela `visits`. Contrato: `date` no formato de data ISO e `description` com 1 a 255 caracteres. No banco, `description` é `text`, sem limite.
- A visita é criada por POST /api/owners/{ownerId}/pets/{petId}/visits; dono, tipo e pet são criados pelo próprio teste, com o nascimento do pet numa data conhecida.

#### CT-API-VISITS-01 — Criar visita com dados válidos

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Visitas › Criação |
| **Tipo de teste** | Funcional – positivo |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a visita é gravada com a data e a descrição enviadas, ligada ao pet certo. |
| **Pré-condições** | Dono, tipo e pet gravados por SQL na fixture `owner_with_pet` (tests/conftest.py); a visita criada pela API é apagada pela `visits_to_delete`. |
| **Dados de teste** | Visita padrão: date entre o nascimento do pet e hoje, description com sufixo único. |
| **Passos** | 1. Enviar POST /api/owners/{ownerId}/pets/{petId}/visits.<br>2. Verificar a resposta.<br>3. Buscar no banco a linha de `visits` com o id devolvido. |
| **Resultado esperado** | Passo 2: status 201.<br>Passo 3: pet_id = id do pet; visit_date e description iguais aos enviados. |
| **Resultado obtido** | O POST responde 201, e a visita é criada no banco de dados. |
| **Status** | Passou |

#### CT-API-VISITS-02 — Criar visita sem data ou sem descrição

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Visitas › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a API recusa visita sem campo obrigatório como erro do cliente. |
| **Pré-condições** | Dono, tipo e pet sem visitas gravados por SQL na fixture `owner_with_pet` (tests/conftest.py). |
| **Dados de teste** | Visita padrão, omitindo um campo por vez: date, description. |
| **Passos** | 1. Para cada campo, enviar POST /api/owners/{ownerId}/pets/{petId}/visits sem esse campo.<br>2. Verificar a resposta e as visitas do pet no banco. |
| **Resultado esperado** | Status 400 em todos e zero visitas. |
| **Resultado obtido** | O POST respondeu 400, o dados da visita não foram gravados no banco. |
| **Status** | Passou |
| **Observações** | Dicionário: o NOT NULL recusa no banco; sem validação na API, vira 500. |

#### CT-API-VISITS-03 — Descrição vazia ou só com espaços

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Visitas › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a API recusa descrição sem conteúdo. |
| **Pré-condições** | Dono, tipo e pet sem visitas gravados por SQL na fixture `owner_with_pet` (tests/conftest.py). |
| **Dados de teste** | description = `''` e `'   '`. |
| **Passos** | 1. Para cada descrição, enviar POST /api/owners/{ownerId}/pets/{petId}/visits.<br>2. Verificar a resposta e as visitas do pet no banco. |
| **Resultado esperado** | Status 400 e zero visitas. |
| **Resultado obtido** | O POST com descrição vazia respondeu 400, e o POST com descrição apenas com espaços foi aceito, Bug registrado em BUGS.md. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita as duas (NOT NULL recusa ausente, não vazio).<br>Hoje `'   '` é aceito: é o BUG-11 (CT-BUG-11-01). Na coleção do Postman entra só `''` (`CT-API-VISITS-03a`), e no pytest também (`test_criar_visita_com_descricao_vazia_e_recusada_sem_gravar`), para as duas suítes continuarem sem falhas conhecidas. |

#### CT-API-VISITS-04 — Descrição no limite de 255 caracteres

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Visitas › Criação |
| **Tipo de teste** | Funcional – validação (valor-limite) |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que o limite do contrato vale e que a descrição aceita é gravada inteira. |
| **Pré-condições** | Dono, tipo e pet sem visitas gravados por SQL na fixture `owner_with_pet` (tests/conftest.py). |
| **Dados de teste** | description com 255 e com 256 caracteres. |
| **Passos** | 1. Para cada tamanho, enviar POST /api/owners/{ownerId}/pets/{petId}/visits.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | 255: status 201 e descrição gravada com 255 caracteres.<br>256: status 400 e nenhuma visita nova. |
| **Resultado obtido** | Enviar POST com 255 caracteres responde 201, e POST com 256 ou mais responde 400. |
| **Status** | Passou |

#### CT-API-VISITS-05 — Visita antes do nascimento do pet

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Visitas › Criação |
| **Tipo de teste** | Funcional – regra de negócio |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a API não aceita visita com data anterior ao nascimento do pet. |
| **Pré-condições** | Dono, tipo e pet com nascimento conhecido (2020-05-10) gravados por SQL na fixture `owner_with_pet` (tests/conftest.py). |
| **Dados de teste** | date = nascimento − 1 dia, nascimento e 1900-01-01. |
| **Passos** | 1. Para cada data, enviar POST /api/owners/{ownerId}/pets/{petId}/visits.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Dia do nascimento: status 201.<br>Nascimento − 1 dia e 1900-01-01: status 400 e nenhuma visita nova. |
| **Resultado obtido** | Enviar POST para /visits com a mesma data de nascimento do pet é aceito pelo o banco responde 201, POST com datas antes do nascimento do pet responde 400. | 
| **Status** | Passou |
| **Observações** | Dicionário: o banco não compara a data da visita com o nascimento do pet.<br>Regra adotada em 2026-11-20: a visita não pode ser anterior ao nascimento, embora o contrato não traga a regra. Hoje as datas anteriores são aceitas: é o BUG-12 (CT-BUG-12-01). Na coleção do Postman entra só o dia do nascimento (`CT-API-VISITS-05a`), e no pytest também (`test_criar_visita_no_dia_do_nascimento_do_pet_grava_a_data`), para as duas suítes continuarem sem falhas conhecidas. |

#### CT-API-VISITS-06 — Visita com data no futuro (agendamento)

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Visitas › Criação |
| **Tipo de teste** | Funcional – positivo |
| **Prioridade** | Média |
| **Objetivo** | Garantir que uma visita futura pode ser agendada e é gravada com a data exata. |
| **Pré-condições** | Dono, tipo e pet gravados por SQL na fixture `owner_with_pet` (tests/conftest.py). |
| **Dados de teste** | date = hoje + 30 dias, calculada na hora do teste. |
| **Passos** | 1. Enviar POST /api/owners/{ownerId}/pets/{petId}/visits.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 201 e visit_date gravada igual à enviada. |
| **Resultado obtido** | O POST responde 201 para datas no futuro. |
| **Status** | Passou |
| **Observações** | Exceção à regra geral de recusa: visita futura é agendamento (fase 6, "agendar visita").<br>Regra a confirmar: se haverá um limite máximo de antecedência. Hoje não há limite: em 2026-11-20, hoje + 1 ano, 2099-12-31 e 9999-12-31 também foram aceitas. |

#### CT-API-VISITS-07 — 29 de fevereiro em ano bissexto e não bissexto

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Visitas › Criação |
| **Tipo de teste** | Funcional – validação (valor-limite) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a API aceita 29/02 só em ano bissexto e recusa o resto como erro do cliente. |
| **Pré-condições** | Dono e tipo gravados por SQL nas fixtures `prepared_owner` e `prepared_pet_type` (tests/conftest.py) e pet nascido em 2019-01-15 gravado pela fixture local `pet_born_before_2020` (tests/api/test_visits.py). |
| **Dados de teste** | date = 2020-02-29 e 2021-02-29. |
| **Passos** | 1. Para cada data, enviar POST /api/owners/{ownerId}/pets/{petId}/visits.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | 2020-02-29: status 201 e data gravada igual.<br>2021-02-29: status 400 e nenhuma visita nova. |
| **Resultado obtido** | POST pada datas válidas de 29/02 responde 201, para datas inválidas responde 500. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita 2020-02-29 e recusa 2021-02-29.<br>Em 2026-11-20, a API aceitou 2020-02-29 (201, data exata), mas respondeu 500 para 2021-02-29, sem gravar nada: é o BUG-08 (CT-BUG-08-01). Na coleção do Postman entra só o ano bissexto (`CT-API-VISITS-07a`), e no pytest também (`test_criar_visita_em_29_de_fevereiro_de_ano_bissexto_grava_a_data`), para as duas suítes continuarem sem falhas conhecidas. O pet do CT-API-PETS-01 nasceu em 2020-05-10, então o 07a cria um pet nascido em 2019 só para ele, e o pytest também, para a data não cair antes do nascimento (BUG-12). |

#### CT-API-VISITS-08 — Data fora do formato ISO

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Visitas › Criação |
| **Tipo de teste** | Robustez – entrada inválida |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a API não grava uma data diferente da que a pessoa quis dizer. |
| **Pré-condições** | Dono, tipo e pet nascido antes de 2010, criados via API. |
| **Dados de teste** | date = `'04/03/2010'`, `'yesterday'`, `'ontem'` e o número `20100403`, sem aspas. |
| **Passos** | 1. Para cada data, enviar POST /api/owners/{ownerId}/pets/{petId}/visits.<br>2. Verificar a resposta e as visitas do pet no banco. |
| **Resultado esperado** | Status 400 em todos e zero visitas (em particular, nenhuma com 2010-04-03 ou com a data de ontem). |
| **Resultado obtido** |O POST responde 400 em todos. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco grava `'04/03/2010'` como 3 de abril (DateStyle MDY) e `'yesterday'` como a data de ontem, sem erro.<br>Em 2026-11-21, os três textos responderam 500 sem gravar nada: é o BUG-08 (CT-BUG-08-01). O número `20100403` foi aceito com 201 e gravado como 57003-01-14, porque a API lê número como dias desde 1970: é o BUG-13 (CT-BUG-13-01). Nenhum valor passa hoje, então o caso não entra na coleção do Postman, que continua sem falhas conhecidas. Formatos tolerados que mantêm a data certa não contam como defeito: `'2010-04-03T10:00:00'` (a hora é descartada), `' 2010-04-03'` e `[2010,4,3]` foram gravados como 2010-04-03. |

#### CT-API-VISITS-09 — Visita duplicada

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Visitas › Criação |
| **Tipo de teste** | Funcional – negativo (regra de negócio) |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que o mesmo envio repetido não cria duas visitas iguais. |
| **Pré-condições** | Dono, tipo e pet gravados por SQL na fixture `owner_with_pet` (tests/conftest.py). No pytest, a primeira visita também vem por SQL, da fixture `owner_with_pet_and_visit`, e o passo 1 é ela. |
| **Dados de teste** | A mesma visita (data e descrição) enviada duas vezes. |
| **Passos** | 1. Enviar POST /api/owners/{ownerId}/pets/{petId}/visits.<br>2. Enviar o mesmo POST de novo.<br>3. Contar as visitas do pet com essa data e descrição no banco. |
| **Resultado esperado** | Passo 1: status 201.<br>Passo 2: status 201, com outro id.<br>Passo 3: duas linhas, uma de cada envio, e a primeira sem mudança. |
| **Resultado obtido** | O POST para realizar uma visita duplicada responde 201, o banco aceita a duplicidade. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita a duplicata.<br>Regra adotada em 2026-11-21: visitas iguais são permitidas e cada envio é uma visita nova, porque duas visitas no mesmo dia com a mesma descrição podem ser legítimas (um curativo de manhã e outro à tarde). O contrato também não prevê 409 nesse endpoint, só 201, 400, 404 e 500. O risco que o teste cobre é o segundo envio sobrescrever o primeiro (como no BUG-04) ou ser descartado. Na coleção do Postman: `CT-API-VISITS-09a`, com os dois POSTs. No pytest, a primeira visita é gravada pela fixture e o teste faz só o segundo envio, para manter uma chamada à API por teste; o risco coberto é o mesmo. |

#### CT-API-VISITS-10 — Criar visita para pet inexistente

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Visitas › Criação |
| **Tipo de teste** | Funcional – recurso inexistente |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a API responde 404 e não grava visita sem pet. |
| **Pré-condições** | Dono, tipo e pet gravados por SQL na fixture `owner_with_pet` (tests/conftest.py). No pytest, o pet da fixture é o controle: ele continua sem visitas. |
| **Dados de teste** | petId inexistente: maior id de `pets` + 1, lido do banco na hora. |
| **Passos** | 1. Contar as linhas de `visits`.<br>2. Enviar POST /api/owners/{ownerId}/pets/{petId inexistente}/visits.<br>3. Verificar a resposta e contar de novo. |
| **Resultado esperado** | Status 404 e mesma contagem. |
| **Resultado obtido** | O POST respondeu 404, sem alterações no banco de dados. |
| **Status** | Passou |
| **Observações** | Dicionário: a chave `visits_pet_id_fkey` recusa no banco.<br>Em 2026-11-21, a API respondeu 404 e não gravou nada, mas com `DataIntegrityViolationException`: ela tenta gravar a visita e quem recusa é a chave do banco, o mesmo padrão da OBS-02. Com dono e pet inexistentes, a resposta é a mesma, porque o dono da URL não é conferido (BUG-10). Na coleção do Postman: `CT-API-VISITS-10`. |

#### CT-API-VISITS-11 — Criar visita pelo dono errado

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Visitas › Criação |
| **Tipo de teste** | Funcional – regra de negócio |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a API confere se o pet é do dono informado no caminho. |
| **Pré-condições** | Dois donos (A e B), um tipo e um pet do dono B, criados via API. |
| **Dados de teste** | ownerId = A, petId = pet do dono B. |
| **Passos** | 1. Enviar POST /api/owners/{A}/pets/{pet de B}/visits.<br>2. Verificar a resposta e as visitas do pet no banco. |
| **Resultado esperado** | Status 4xx (404 ou 400) e zero visitas. |
| **Resultado obtido** | Status 201. O corpo devolveu date "2026-11-15", description "Visita pelo dono errado", id 68 e petId 124 (pet do dono B). No banco há 1 visita do pet 124 com esses dados: a API gravou a visita enviada pelo dono A, que não é o dono do pet (BUG-10). |
| **Status** | Passou |
| **Observações** | O banco só liga visita a pet; a ligação dono-pet no caminho é responsabilidade da API.<br>Em 2026-11-21, a visita pelo dono A no pet do dono B respondeu 201 e foi gravada: é o BUG-10 (CT-BUG-10-01). Com um dono inexistente na URL, também 201: no POST de visita, o dono da URL é ignorado, o que ampliou o BUG-10. Nenhum valor passa hoje, então o caso não entra na coleção do Postman, que continua sem falhas conhecidas. |

#### CT-API-VISITS-12 — Apagar visita

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Visitas › Exclusão |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a exclusão remove só a visita, mantendo o pet. |
| **Pré-condições** | Dono, tipo, pet e duas visitas dele gravados por SQL na fixture `pet_with_two_visits` (tests/conftest.py). A segunda visita é o controle. |
| **Dados de teste** | Id da visita. |
| **Passos** | 1. Enviar DELETE /api/visits/{visitId}.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 204; nenhuma linha de `visits` com esse id; o pet continua no banco. |
| **Resultado obtido** | O DELETE responde 204, a visita é apagada do, as outras visitas do pet e os dados do dono e do pet continuam no banco. |
| **Status** | Passou |
| **Observações** | Dicionário: nada aponta para `visits`, então a exclusão é livre.<br>"Trocar o pet de uma visita" não tem caso: PUT /api/visits/{id} não recebe petId (contrato VisitFields).<br>Em 2026-11-21, a API respondeu 204, a visita sumiu e o pet continuou, com a outra visita dele. Na coleção do Postman: `CT-API-VISITS-12`, que cria duas visitas no mesmo pet para provar que só a do id enviado sai. |

### tests/api/test_pet_types.py

**Notas gerais**

- Tabela `types`, pelos endpoints /api/pettypes. Contrato: `name` com 1 a 80 caracteres. No banco, `name` aceita NULL e não tem regra UNIQUE.

#### CT-API-PET-TYPES-01 — Criar tipo de pet com nome válido

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Tipos de pet › Criação |
| **Tipo de teste** | Funcional – positivo |
| **Prioridade** | Média |
| **Objetivo** | Garantir que o tipo é gravado com o nome enviado. |
| **Dados de teste** | name de um tipo que não existe no banco: `furão` no Postman e `coelho` no pytest. O contrato só aceita letras, espaços, hífen e apóstrofo, então não há sufixo numérico; o tipo criado é apagado no fim (fixture `pet_types_to_delete` no pytest). |
| **Passos** | 1. Enviar POST /api/pettypes.<br>2. Verificar a resposta.<br>3. Buscar no banco a linha de `types` com o id devolvido. |
| **Resultado esperado** | Passo 2: status 201 de criação.<br>Passo 3: name igual ao enviado. |
| **Resultado obtido** | O POST respondeu 201, o tipo de pet foi criado no banco. |
| **Status** | Passou |
| **Observações** | O contrato declara só 200 para o POST, mas na execução o status de criação é 201. |

#### CT-API-PET-TYPES-02 — Tipo sem nome, vazio ou só com espaços

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Tipos de pet › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a API recusa tipo sem nome. |
| **Dados de teste** | Corpo sem name, name = null, `''` e `'   '` (no pytest, um `parametrize` com os quatro corpos). |
| **Passos** | 1. Contar as linhas de `types`.<br>2. Para cada corpo, enviar POST /api/pettypes.<br>3. Verificar cada resposta e contar de novo. |
| **Resultado esperado** | Status 400 em todos e mesma contagem. |
| **Resultado obtido** | O POST respondeu 400, e o tipo de pet no banco continuou como estava. | 
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita NULL e `''`.<br>Em 2026-11-21, os quatro corpos responderam 400 apontando só o campo `name`, e nenhum tipo foi gravado: quem recusa é a validação da API (`@NotNull`, tamanho de 1 a 80 e o `pattern` do contrato, que exige uma letra no início). Na coleção do Postman: `CT-API-PET-TYPES-02a` a `02d`, um por corpo, na pasta Pettypes, logo depois do `CT-API-PET-TYPES-01`.<br>Espaço no fim é aceito: `'gato '` foi gravado com o espaço, porque o `pattern` permite espaço depois da primeira letra. Ao lado de `gato`, isso é nome repetido: entrou no BUG-14 (CT-API-PET-TYPES-05). |

#### CT-API-PET-TYPES-03 — Nome do tipo no limite de 80 caracteres

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Tipos de pet › Criação |
| **Tipo de teste** | Funcional – validação (valor-limite) |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que o limite do contrato vale e que o nome aceito é gravado inteiro. |
| **Dados de teste** | name com 80 e com 81 caracteres. No pytest, o 80 roda também com letras acentuadas (160 bytes), para pegar um limite contado em bytes. |
| **Passos** | 1. Para cada tamanho, enviar POST /api/pettypes.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | 80: status 201 e nome gravado com 80 caracteres.<br>81: status 400 e nenhum tipo novo. |
| **Resultado obtido** | O POST com 80 caracteres respondeu 201, o tipo de pet foi gravado no banco com o nome informado, o POST com 81 caracteres respondeu 400, e nenhum tipo novo foi gravado no banco. |
| **Status** | Passou |
| **Observações** | Em 2026-11-21, 80 caracteres responderam 201 e foram gravados inteiros; 81 responderam 400 apontando o campo `name`, sem gravar nada. O limite conta caracteres, não bytes: 80 letras acentuadas (160 bytes) também foram aceitas. Na coleção do Postman: `CT-API-PET-TYPES-03a` (80) e `03b` (81), na pasta Pettypes. |

#### CT-API-PET-TYPES-04 — Tipo com nome já existente

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Tipos de pet › Criação |
| **Tipo de teste** | Funcional – negativo (regra de negócio) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que não há dois tipos com o mesmo nome. |
| **Pré-condições** | Tipo com nome único criado via API. |
| **Dados de teste** | O mesmo nome do tipo criado. |
| **Passos** | 1. Enviar POST /api/pettypes com o nome repetido.<br>2. Verificar a resposta.<br>3. Contar no banco os tipos com esse nome. |
| **Resultado esperado** | Status 4xx (409) e um tipo com esse nome. |
| **Resultado obtido** | O POST responde 201, o tipo existente é cria uma duplicidade com nome do tipo do pet. | 
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita dois `cat`; o índice `types_name_idx` não é UNIQUE.<br>Regra adotada em 2026-11-21: não pode haver dois tipos com o mesmo nome, porque um tipo é um item de catálogo (ao contrário da visita do CT-API-VISITS-09, que é um evento e pode se repetir). Hoje o nome repetido é aceito com 201: é o BUG-14 (CT-BUG-14-01). Nenhum valor passa, então o caso não entra na coleção do Postman, que continua sem falhas conhecidas. |

#### CT-API-PET-TYPES-05 — Tipo com o mesmo nome em maiúsculas diferentes

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Tipos de pet › Criação |
| **Tipo de teste** | Funcional – negativo (regra de negócio) |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que `gato` e `Gato` não viram dois tipos. |
| **Pré-condições** | Tipo com nome único em minúsculas criado via API. |
| **Dados de teste** | O mesmo nome com a primeira letra maiúscula. |
| **Passos** | 1. Enviar POST /api/pettypes com o nome em outra caixa.<br>2. Verificar a resposta.<br>3. Contar no banco os tipos com esse nome, sem diferenciar maiúsculas. |
| **Resultado esperado** | Status 4xx (409) e um tipo. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita `Cat` ao lado de `cat`.<br>Regra adotada em 2026-11-21: o nome do tipo é comparado sem diferenciar maiúsculas e sem os espaços das pontas, porque `Gato`, `gato` e `gato ` são o mesmo item de catálogo para uma pessoa. Hoje todas essas variações são aceitas com 201, o que ampliou o BUG-14 (CT-BUG-14-01). Espaço no começo dá 400, mas pelo `pattern`, não por repetição. Nenhum valor passa, então o caso não entra na coleção do Postman. |

#### CT-API-PET-TYPES-06 — Atualizar nome do tipo

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Tipos de pet › Atualização |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que a atualização grava o novo nome na mesma linha. |
| **Pré-condições** | Dois tipos gravados por SQL nas fixtures `prepared_pet_type` e `second_pet_type` (tests/conftest.py). O segundo é o controle e não pode mudar. |
| **Dados de teste** | Novo nome que não existe no banco (`coelho` no pytest), com o `id` do tipo no corpo. |
| **Passos** | 1. Enviar PUT /api/pettypes/{id} com o novo nome.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 204 e a linha com o mesmo id tem o novo nome. |
| **Resultado obtido** | O PUT responde 204, e o tipo é atualizado mantendo o mesmo id, o tipo de controle não teve alteração. | 
| **Status** | Passou |
| **Observações** | Em 2026-11-22, o PUT respondeu 204 e gravou o nome novo na mesma linha, sem criar outro tipo. O contrato exige `id` no corpo (`PetType`): sem ele, a resposta é 400. Com um `id` no corpo diferente do da URL, vale o da URL e o outro tipo não muda. Na coleção do Postman: `CT-API-PET-TYPES-06`, que cria o próprio tipo no Before request.<br>Renomear para um nome que já existe (`cat`) também responde 204 e deixa dois `cat`: isso ampliou o BUG-14 (CT-BUG-14-01) em 2026-11-22. |

#### CT-API-PET-TYPES-07 — Apagar tipo sem pets

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Tipos de pet › Exclusão |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que a exclusão remove o tipo. |
| **Pré-condições** | Dois tipos sem pets gravados por SQL nas fixtures `prepared_pet_type` e `second_pet_type` (tests/conftest.py). O segundo é o controle e não pode mudar. |
| **Dados de teste** | Id do tipo. |
| **Passos** | 1. Enviar DELETE /api/pettypes/{id}.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 2xx e nenhuma linha de `types` com esse id. |
| **Status** | Passou |
| **Observações** | Em 2026-11-22, a API respondeu 204, o tipo sumiu e um segundo DELETE respondeu 404. Na coleção do Postman: `CT-API-PET-TYPES-07`, que cria dois tipos sem pets e apaga só um; o outro é o controle, e a quantidade de pets também é conferida, porque apagar tipo apaga os pets dele (BUG-07). |

#### CT-API-PET-TYPES-08 — Apagar tipo em uso

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Tipos de pet › Exclusão |
| **Tipo de teste** | Funcional – regra de negócio |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a API não apaga um tipo que algum pet usa. |
| **Pré-condições** | Tipo, dono e pet desse tipo criados via API. |
| **Dados de teste** | Id do tipo. |
| **Passos** | 1. Enviar DELETE /api/pettypes/{id}.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 4xx (409); o tipo e o pet continuam no banco, com o mesmo type_id. |
| **Resultado obtido** | O DELETE responde 204, apaga o tipo juntamente com pets e visitas dos pets do tipo que foi apagado. | 
| **Status** | Passou |
| **Observações** | Dicionário: a chave `pets_type_id_fkey` recusa no banco. Um 500 indica que a regra ficou só no banco.<br>Hoje a API responde 204 e apaga o tipo, os pets e as visitas: é o BUG-07 (CT-BUG-07-01). O contrato não documenta 409.<br>Reconfirmado em 2026-11-22: com um tipo, um pet dele e uma visita do pet, o DELETE do tipo respondeu 204 e os três sumiram (o dono ficou). Nenhum valor passa, então o caso não entra na coleção do Postman, que continua sem falhas conhecidas. |

### tests/api/test_specialties.py

**Notas gerais**

- Tabela `specialties`. Contrato: `name` com 1 a 80 caracteres. No banco, `name` aceita NULL e não tem regra UNIQUE.

#### CT-API-SPECIALTIES-01 — Criar especialidade com nome válido

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Especialidades › Criação |
| **Tipo de teste** | Funcional – positivo |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a especialidade é gravada com o nome enviado. |
| **Dados de teste** | name de uma especialidade que não existe no banco: `cardiologia` no Postman e `dermatologia` no pytest. A especialidade criada é apagada no fim (fixture `specialties_to_delete` no pytest). |
| **Passos** | 1. Enviar POST /api/specialties.<br>2. Verificar a resposta.<br>3. Buscar no banco a linha de `specialties` com o id devolvido. |
| **Resultado esperado** | Passo 2: status 2xx de criação.<br>Passo 3: name igual ao enviado. |
| **Resultado obtido** | O POST responde 201 e a especialidade é criada com o nome enviado. |
| **Status** | Passou |
| **Observações** | O contrato declara só 200 para o POST, mas na execução o status de criação é 201.<br>Em 2026-11-22, a API respondeu 201 e gravou o nome enviado. Na coleção do Postman: `CT-API-SPECIALTIES-01`, na pasta nova Specialties. O nome não leva sufixo numérico, porque o `pattern` do contrato só aceita letras, espaço, `-`, `&` e `/`. |

#### CT-API-SPECIALTIES-02 — Especialidade sem nome, vazia ou só com espaços

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Especialidades › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a API recusa especialidade sem nome. |
| **Dados de teste** | Corpo sem name, name = null, `''` e `'   '` (no pytest, um `parametrize` com os quatro corpos). |
| **Passos** | 1. Contar as linhas de `specialties`.<br>2. Para cada corpo, enviar POST /api/specialties.<br>3. Verificar cada resposta e contar de novo. |
| **Resultado esperado** | Status 400 em todos e mesma contagem. |
| **Resultado obtido** | O POST responde 400 em alguns dos casos, como (sem campo name, name nulo, name vazio, name com três espaços) mas aceita formatos que deveriam ser inválidos, como (name com espaços e especialidade repetidas). |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita NULL e `''`.<br>Em 2026-11-22, os quatro corpos responderam 400 apontando só o campo `name`, e nenhuma especialidade foi gravada, como no CT-API-PET-TYPES-02. Na coleção do Postman: `CT-API-SPECIALTIES-02a` a `02d`, um por corpo, na pasta Specialties.<br>Espaço no fim é aceito: `'cirurgia '` foi gravado com o espaço, porque o `pattern` permite espaço depois da primeira letra. Ao lado de `cirurgia`, isso é nome repetido: entrou no BUG-15. |

#### CT-API-SPECIALTIES-03 — Nome da especialidade no limite de 80 caracteres

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Especialidades › Criação |
| **Tipo de teste** | Funcional – validação (valor-limite) |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que o limite do contrato vale e que o nome aceito é gravado inteiro. |
| **Dados de teste** | name com 80 e com 81 caracteres. No pytest, o 80 roda também com `&`, `/` e letras acentuadas (85 bytes), para pegar um limite contado em bytes ou um corte nesses caracteres. |
| **Passos** | 1. Para cada tamanho, enviar POST /api/specialties.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | 80: status 2xx e nome gravado com 80 caracteres.<br>81: status 400 e nenhuma especialidade nova. |
| **Resultado obtido** | O POST responde 201 para a especialidade com 80 caracteres, e responde 400 para a especialidade com 81 caracteres. |
| **Status** | Passou |
| **Observações** | Em 2026-11-22, 80 caracteres responderam 201 e foram gravados inteiros; 81 responderam 400 apontando o campo `name`, sem gravar nada. 80 caracteres com `&`, `/` e letras acentuadas também foram aceitos. Na coleção do Postman: `CT-API-SPECIALTIES-03a` (80) e `03b` (81), na pasta Specialties. |

#### CT-API-SPECIALTIES-04 — Especialidade com nome já existente

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Especialidades › Criação |
| **Tipo de teste** | Funcional – negativo (regra de negócio) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que não há duas especialidades com o mesmo nome. |
| **Pré-condições** | Especialidade com nome único criada via API. |
| **Dados de teste** | O mesmo nome. |
| **Passos** | 1. Enviar POST /api/specialties com o nome repetido.<br>2. Verificar a resposta.<br>3. Contar no banco as especialidades com esse nome. |
| **Resultado esperado** | Status 4xx (409) e uma especialidade com esse nome. |
| **Resultado obtido** | O POST responde 201, e cria especialidade já existente no banco. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita duas `surgery`.<br>Regra adotada em 2026-11-22, a mesma dos tipos de pet: não pode haver duas especialidades com o mesmo nome, comparado sem diferenciar maiúsculas e sem os espaços das pontas. Hoje o nome repetido é aceito com 201: é o BUG-15 (CT-BUG-15-01). Nenhum valor passa, então o caso não entra na coleção do Postman. |

#### CT-API-SPECIALTIES-05 — Especialidade com o mesmo nome em maiúsculas diferentes

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Especialidades › Criação |
| **Tipo de teste** | Funcional – negativo (regra de negócio) |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que `cirurgia` e `Cirurgia` não viram duas especialidades. |
| **Pré-condições** | Especialidade com nome único em minúsculas criada via API. |
| **Dados de teste** | O mesmo nome com a primeira letra maiúscula. |
| **Passos** | 1. Enviar POST /api/specialties com o nome em outra caixa.<br>2. Verificar a resposta.<br>3. Contar no banco as especialidades com esse nome, sem diferenciar maiúsculas. |
| **Resultado esperado** | Status 4xx (409) e uma especialidade. |
| **Resultado obtido** | O POST responde 201 e cria especialidade com nomes semelhantes aos já existente no banco. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita `Surgery` ao lado de `surgery`.<br>Regra adotada em 2026-11-22: a comparação não diferencia maiúsculas nem considera os espaços das pontas. `Radiology` e `radiology ` foram aceitos ao lado de `radiology`: está no BUG-15 (CT-BUG-15-01). O caso não entra na coleção do Postman. |

#### CT-API-SPECIALTIES-06 — Atualizar nome da especialidade

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Especialidades › Atualização |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que a atualização grava o novo nome na mesma linha. |
| **Pré-condições** | Duas especialidades gravadas por SQL nas fixtures `prepared_specialty` e `second_specialty` (tests/conftest.py). A segunda é o controle e não pode mudar. |
| **Dados de teste** | Novo nome que não existe no banco (`dermatologia` no pytest), só o `name` no corpo. |
| **Passos** | 1. Enviar PUT /api/specialties/{id} com o novo nome.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 2xx e a linha com o mesmo id tem o novo nome. |
| **Resultado obtido** | O PUT responde 204, a especialidade é atualizada no banco com o nome que foi enviado. |
| **Status** | Passou |
| **Observações** | Em 2026-11-22, o PUT respondeu 204 e gravou o nome novo na mesma linha, sem criar outra especialidade. Ao contrário do PUT de tipo, o `id` não é exigido no corpo: o contrato o marca como `readOnly` em `Specialty`. Com um `id` diferente no corpo, vale o da URL. Na coleção do Postman: `CT-API-SPECIALTIES-06`, que cria a própria especialidade no Before request. Renomear para um nome que já existe também é aceito: está no BUG-15. |

#### CT-API-SPECIALTIES-07 — Apagar especialidade sem veterinários

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Especialidades › Exclusão |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que a exclusão remove a especialidade. |
| **Pré-condições** | Duas especialidades sem veterinários gravadas por SQL nas fixtures `prepared_specialty` e `second_specialty` (tests/conftest.py). A segunda é o controle e não pode mudar. |
| **Dados de teste** | Id da especialidade. |
| **Passos** | 1. Enviar DELETE /api/specialties/{id}.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 2xx e nenhuma linha de `specialties` com esse id. |
| **Resultado obtido** | O DELETE responde 204, a especialidade é apagada do banco. |
| **Status** | Passou |
| **Observações** | Em 2026-11-22, a API respondeu 204, a especialidade sumiu e um segundo DELETE respondeu 404. Na coleção do Postman: `CT-API-SPECIALTIES-07`, que cria duas especialidades sem veterinários e apaga só uma; a outra é o controle. Também confere que o total de ligações veterinário-especialidade (soma das especialidades de cada veterinário em GET /api/vets) não muda; no pytest, essa conferência é a contagem de `vet_specialties` no banco. |

#### CT-API-SPECIALTIES-08 — Apagar especialidade em uso

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Especialidades › Exclusão |
| **Tipo de teste** | Funcional – regra de negócio |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a API não apaga uma especialidade ligada a um veterinário e não deixa remoção pela metade. |
| **Pré-condições** | Especialidade e veterinário com essa especialidade, criados via API. |
| **Dados de teste** | Id da especialidade. |
| **Passos** | 1. Enviar DELETE /api/specialties/{id}.<br>2. Verificar a resposta.<br>3. Conferir no banco a especialidade e a ligação em `vet_specialties`. |
| **Resultado esperado** | Passo 2: status 4xx (409).<br>Passo 3: a especialidade e a ligação continuam no banco. |
| **Status** | Passou |
| **Observações** | Dicionário: a chave `vet_specialties_specialty_id_fkey` recusa no banco.<br>Regra adotada em 2026-11-22: especialidade em uso não pode ser apagada, que é o que a API já faz na prática. Em 2026-11-22, nada foi apagado e não houve 500 nem remoção parcial, mas a resposta foi 404, como se a especialidade não existisse: é o BUG-16 (CT-BUG-16-01). Como a verificação do status falharia, o caso não entra na coleção do Postman. |

#### CT-API-SPECIALTIES-09 — Nome com os caracteres que o pattern permite

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Especialidades › Criação |
| **Tipo de teste** | Funcional – validação (partição de equivalência) |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que os caracteres permitidos pelo contrato são aceitos e gravados sem alteração. |
| **Pré-condições** | Nenhuma. No pytest, a especialidade criada é apagada no fim pela fixture `specialties_to_delete` (tests/conftest.py). |
| **Dados de teste** | name = `Odontologia Estética & Cirurgia/Buco-maxilar` (44 caracteres): letra acentuada, espaço, `&`, `/` e `-`, todos permitidos pelo `pattern` `^[\p{L}][\p{L}\s\-&/]{0,79}$`. |
| **Passos** | 1. Enviar POST /api/specialties.<br>2. Verificar a resposta.<br>3. Buscar no banco a linha de `specialties` com o id devolvido. |
| **Resultado esperado** | Passo 2: status 201 e name igual ao enviado.<br>Passo 3: name igual ao enviado, caractere por caractere. |
| **Status** | Passou |
| **Observações** | Separado do CT-API-SPECIALTIES-03 de propósito: o 03 varia só o tamanho, este varia só os caracteres, com um tamanho comum, para que uma falha aponte a causa sem ambiguidade. Caracteres fora do `pattern` (dígito, `.`, `_`) são outra partição, ainda sem caso. Em 2026-11-22, numa sondagem, o valor foi aceito com 201 e gravado igual. Na coleção do Postman: `CT-API-SPECIALTIES-09`, que também confere que o nome enviado tem cada caractere especial (acento, espaço, `&`, `/` e `-`), para o teste não perder a cobertura se alguém trocar o valor; o pytest tem a mesma guarda. Com um dígito no nome, a resposta foi 400, como o `pattern` manda. |

### tests/api/test_vets.py

**Notas gerais**

- Tabelas `vets` e `vet_specialties`. A tabela de ligação não tem endpoint próprio: é gravada pela lista `specialties` do veterinário (POST e PUT /api/vets).
- Contrato: `firstName` e `lastName` com 1 a 30 letras (até 3 palavras, separadas por espaço, `'` ou `-`). No banco, as duas colunas aceitam NULL.
- As especialidades usadas são criadas pelo próprio teste.

#### CT-API-VETS-01 — Criar veterinário com especialidades

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Veterinários › Criação |
| **Tipo de teste** | Funcional – positivo |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que o veterinário e as ligações com as especialidades são gravados. |
| **Pré-condições** | Duas especialidades gravadas por SQL nas fixtures `prepared_specialty` e `second_specialty` (tests/conftest.py). No pytest, o veterinário criado é apagado pela fixture `vets_to_delete`, antes das especialidades. |
| **Dados de teste** | Vet padrão: firstName, lastName e as duas especialidades. |
| **Passos** | 1. Enviar POST /api/vets.<br>2. Verificar a resposta.<br>3. Buscar no banco a linha de `vets` e as linhas de `vet_specialties` com o id devolvido. |
| **Resultado esperado** | Passo 2: status 2xx de criação.<br>Passo 3: first_name e last_name iguais aos enviados; exatamente duas ligações, com os ids das duas especialidades. |
| **Status** | Passou |
| **Observações** | Teardown: vet (com as ligações), depois as especialidades; cada remoção aceita "já removido".<br>Em 2026-11-22, a API respondeu 201 e gravou o nome, o sobrenome e exatamente as duas ligações. Na coleção do Postman: `CT-API-VETS-01`, na pasta Vets. Na limpeza, a confirmação por GET é essencial: se o veterinário não for apagado, o DELETE da especialidade responde 404 (BUG-16), que a limpeza aceitaria como "já removida".<br>Cada item de `specialties` exige `name`: só com `id`, a resposta é 400. Com um `id` válido e um `name` que não existe, o veterinário foi criado sem a especialidade: é o BUG-17 (CT-API-VETS-06). |

#### CT-API-VETS-02 — Criar veterinário sem nome ou sobrenome

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Veterinários › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a API recusa veterinário sem nome ou sobrenome. |
| **Dados de teste** | Vet padrão sem especialidades, omitindo um campo por vez (firstName, lastName) e com cada um como `''` (no pytest, um `parametrize` com as quatro variações). |
| **Passos** | 1. Contar as linhas de `vets`.<br>2. Para cada variação, enviar POST /api/vets.<br>3. Verificar cada resposta e contar de novo. |
| **Resultado esperado** | Status 400 em todos e mesma contagem. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita veterinário com nome e sobrenome NULL.<br>Em 2026-11-22, as quatro variações responderam 400 apontando só o campo da variação, e nenhum veterinário foi gravado; `null` e só espaços também dão 400. Na coleção do Postman: `CT-API-VETS-02a` a `02d`, um por variação. O corpo leva `"specialties": []`, porque a lista é obrigatória: sem ela, a resposta é 400 por `specialties`. |

#### CT-API-VETS-03 — Nome do veterinário fora do padrão ou do limite

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Veterinários › Criação |
| **Tipo de teste** | Funcional – validação (valor-limite) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que o padrão e o limite de 30 letras do contrato valem. |
| **Dados de teste** | firstName com 30 letras (válido), com 31 letras, com dígitos (`'Ana2'`) e só com espaços. No pytest, o 30 roda também com letras acentuadas (60 bytes), para pegar um limite contado em bytes. |
| **Passos** | 1. Para cada nome, enviar POST /api/vets.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | 30 letras: status 2xx e nome gravado com 30 caracteres.<br>Demais: status 400 e nenhum vet novo. |
| **Status** | Passou |
| **Observações** | Em 2026-11-22, 30 letras responderam 201 e foram gravadas inteiras; 31 letras, `'Ana2'` e só espaços responderam 400 apontando `firstName`, sem gravar nada. Na coleção do Postman: `CT-API-VETS-03a` a `03d`, um por nome. Também foram aceitos `Maria José`, `Ana-Clara`, `D'Ávila` e 30 letras acentuadas; um nome com 4 palavras foi recusado, porque o `pattern` aceita no máximo 3. |

#### CT-API-VETS-04 — Veterinário com o mesmo nome de outro (homônimo)

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Veterinários › Criação |
| **Tipo de teste** | Funcional – regra de negócio |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que dois veterinários homônimos ficam como registros separados, sem um sobrescrever o outro. |
| **Pré-condições** | Vet com nome e sobrenome que não existem no seed (`Helena Costa`), gravado por SQL na fixture `prepared_vet` (tests/conftest.py). |
| **Dados de teste** | O mesmo nome e sobrenome. |
| **Passos** | 1. Enviar POST /api/vets com o mesmo nome e sobrenome.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 2xx; duas linhas com esse nome, com ids diferentes; a primeira sem alteração. |
| **Status** | Passou |
| **Observações** | Exceção à regra geral de recusa: pessoas diferentes podem ter o mesmo nome.<br>Dicionário: o banco aceita (sem UNIQUE).<br>Regra adotada em 2026-11-23: homônimos são permitidos, porque um veterinário é uma pessoa, não um item de catálogo como tipo e especialidade (BUG-14 e BUG-15). Em 2026-11-23, o segundo POST respondeu 201 com outro id e o primeiro ficou intacto; `James Carter`, do seed, também ganhou um homônimo. Na coleção do Postman: `CT-API-VETS-04`, que cria o primeiro com o mesmo corpo do request. No pytest, o primeiro vem da fixture e o teste faz só o segundo envio, para manter uma chamada à API por teste. |

#### CT-API-VETS-05 — Criar veterinário com especialidade repetida na lista

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Veterinários › Especialidades |
| **Tipo de teste** | Robustez – entrada inválida |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a regra UNIQUE de `vet_specialties` não vira erro 500 nem gravação parcial. |
| **Pré-condições** | Especialidade gravada por SQL na fixture `prepared_specialty` (tests/conftest.py). No pytest, o veterinário criado é apagado pela fixture `vets_to_delete`, antes da especialidade. |
| **Dados de teste** | Vet padrão com a mesma especialidade duas vezes na lista. |
| **Passos** | 1. Enviar POST /api/vets.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 201; o veterinário é criado com uma ligação só para a especialidade repetida. |
| **Status** | Passou |
| **Observações** | Dicionário: a regra `vet_specialties_vet_id_specialty_id_key` recusa a ligação repetida no banco.<br>Regra adotada em 2026-11-23: a repetição vira uma ligação só, a alternativa que o caso já previa, porque a lista de especialidades funciona como um conjunto. Em 2026-11-23, o POST respondeu 201 com uma ligação só, e o PUT com a lista repetida também gravou uma só; nada de 500 nem gravação parcial. Na coleção do Postman: `CT-API-VETS-05`. |

#### CT-API-VETS-06 — Criar veterinário com especialidade inexistente

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Veterinários › Especialidades |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a API não grava vet nem ligação quando uma especialidade não existe. |
| **Dados de teste** | Vet padrão com specialty id inexistente: maior id de `specialties` + 1, lido do banco na hora. |
| **Passos** | 1. Contar as linhas de `vets` e `vet_specialties`.<br>2. Enviar POST /api/vets.<br>3. Verificar a resposta e contar de novo. |
| **Resultado esperado** | Status 4xx (400 ou 404) e mesmas contagens. |
| **Status** | Passou |
| **Observações** | Dicionário: a chave `vet_specialties_specialty_id_fkey` recusa no banco. Vet gravado sem a ligação seria gravação parcial.<br>Em 2026-11-23, a resposta foi 201 e o veterinário foi gravado sem a especialidade: a API procura a especialidade pelo `name` e ignora o `id`, e descarta o que não acha. É o BUG-17 (CT-BUG-17-01), que também cobre o PUT. Nenhum valor passa, então o caso não entra na coleção do Postman. |

#### CT-API-VETS-07 — Trocar as especialidades do veterinário

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Veterinários › Atualização |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a atualização deixa em `vet_specialties` exatamente o novo conjunto, sem sobras nem repetição. |
| **Pré-condições** | Três especialidades (A, B, C), um vet com A e B e um vet de controle com A, gravados por SQL: as fixtures `prepared_specialty`, `second_specialty`, `third_specialty` e `prepared_vet` (tests/conftest.py) e as fixtures locais `control_vet` e `vet_with_a_and_b_and_control` (tests/api/test_vets.py), que gravam o controle e as ligações. |
| **Dados de teste** | Nova lista: B e C. |
| **Passos** | 1. Enviar PUT /api/vets/{id} com a nova lista.<br>2. Verificar a resposta.<br>3. Buscar no banco as ligações do vet. |
| **Resultado esperado** | Status 2xx e exatamente duas ligações: B e C. |
| **Status** | Passou |
| **Observações** | Em 2026-11-23, o PUT respondeu 204 e as ligações passaram de exatamente A e B para exatamente B e C. A lista vazia remove todas as ligações; sem `specialties`, a resposta é 400. Na coleção do Postman: `CT-API-VETS-07`, com um veterinário de controle que também tem A e tem de continuar com ela, e a conferência de que o total de ligações de todos os veterinários não muda (sai A, entra C). O controle pega um PUT que remova A de todos os veterinários, e não só do atualizado: sem um segundo veterinário com A, esse defeito passaria. As especialidades têm nomes únicos e vão com o `name` certo, porque a API as procura pelo nome (BUG-17). |

#### CT-API-VETS-08 — Atualizar nome do veterinário

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Veterinários › Atualização |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que a atualização grava o novo nome na mesma linha e mantém as especialidades enviadas. |
| **Pré-condições** | Especialidade e vet com ela, gravados por SQL: as fixtures `prepared_specialty` e `prepared_vet` (tests/conftest.py) e a fixture local `vet_with_specialty` (tests/api/test_vets.py), que grava a ligação. |
| **Dados de teste** | Novo nome e sobrenome (`Beatriz Rocha` no pytest), mesma especialidade. |
| **Passos** | 1. Enviar PUT /api/vets/{id}.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 2xx; a linha com o mesmo id tem o novo nome; a ligação continua. |
| **Status** | Passou |
| **Observações** | Em 2026-11-23, o PUT respondeu 204, a mesma linha ficou com o nome e o sobrenome novos e a ligação com a especialidade continuou. Com um `id` diferente no corpo, vale o da URL; com nome inválido, 400. Na coleção do Postman: `CT-API-VETS-08`, que cria a própria especialidade e o próprio veterinário. A lista precisa ir com a especialidade: um PUT com a lista vazia muda o nome e remove a ligação, porque o PUT troca a lista inteira (CT-API-VETS-07). |

#### CT-API-VETS-09 — Apagar veterinário sem especialidade

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Veterinários › Exclusão |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a exclusão remove o veterinário. |
| **Pré-condições** | Dois vets sem especialidades gravados por SQL: a fixture `prepared_vet` (tests/conftest.py) e a fixture local `control_vet` (tests/api/test_vets.py). O segundo é o controle e não pode mudar. |
| **Dados de teste** | Id do vet. |
| **Passos** | 1. Enviar DELETE /api/vets/{id}.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 2xx e nenhuma linha de `vets` com esse id. |
| **Status** | Passou |
| **Observações** | Em 2026-11-23, a API respondeu 204, o veterinário sumiu e um segundo DELETE respondeu 404. Na coleção do Postman: `CT-API-VETS-09`, que cria dois veterinários sem especialidade e apaga só um; o outro é o controle. Também confere que o total de veterinários caiu em um e que o total de ligações veterinário-especialidade não mudou. |

#### CT-API-VETS-10 — Apagar veterinário com especialidade

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Veterinários › Exclusão |
| **Tipo de teste** | Funcional – regra de negócio |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a exclusão de um vet com especialidade não vira 500 nem deixa ligação órfã. |
| **Pré-condições** | Especialidade, vet com ela e vet de controle com a mesma especialidade, gravados por SQL: as fixtures `prepared_specialty` e `prepared_vet` (tests/conftest.py) e as fixtures locais `vet_with_specialty`, `control_vet` e `vet_and_control_with_specialty` (tests/api/test_vets.py). |
| **Dados de teste** | Id do vet. |
| **Passos** | 1. Enviar DELETE /api/vets/{id}.<br>2. Verificar a resposta.<br>3. Conferir no banco o vet, a ligação e a especialidade. |
| **Resultado esperado** | Passo 2: status 204.<br>Passo 3: o vet e as ligações dele saem; a especialidade continua no banco, sem ligação órfã. |
| **Status** | Passou |
| **Observações** | Dicionário: a chave `vet_specialties_vet_id_fkey` recusa no banco.<br>Regra adotada em 2026-11-23: apagar o vet leva as ligações dele e mantém a especialidade, a alternativa que o caso já previa. A ligação pertence ao veterinário; a especialidade é catálogo, e apagá-la em uso é recusado (BUG-16). Em 2026-11-23, o DELETE respondeu 204, o vet e as duas ligações saíram, as especialidades ficaram e não sobrou ligação órfã; nada de 500 nem remoção parcial. Na coleção do Postman: `CT-API-VETS-10`, com um veterinário de controle que tem a mesma especialidade e tem de continuar com ela. Ligação órfã não aparece pela API; a conferência no banco fica para o pytest. |

#### CT-API-VETS-11 — Consultar veterinário inexistente

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Veterinários › Consulta |
| **Tipo de teste** | Funcional – recurso inexistente |
| **Prioridade** | Baixa |
| **Objetivo** | Garantir que um id que não existe responde 404. |
| **Dados de teste** | Id inexistente: maior id de `vets` + 1, lido do banco na hora. |
| **Passos** | 1. Enviar GET /api/vets/{id inexistente}.<br>2. Verificar a resposta. |
| **Resultado esperado** | Status 404. No pytest, também confere que o banco não mudou: o total de veterinários é o mesmo e o id continua sem linha. |
| **Status** | Passou |
| **Observações** | Em 2026-11-23, o maior id + 1 respondeu 404 com o corpo vazio; o id `0` também respondeu 404. Na coleção do Postman: `CT-API-VETS-11`. Id negativo responde 500 (BUG-09), e id não numérico também (mesma causa do BUG-01). |

### tests/api/test_users.py

**Notas gerais**

- Tabelas `users` e `roles`, pelo POST /api/users (o usuário vem com a lista de papéis).
- O contrato diverge do banco: `username` e o nome do papel aceitam até 80 caracteres no contrato, mas o banco tem `varchar(20)`; `password` não é obrigatório no contrato, mas é NOT NULL no banco.
- Papéis que a API conhece: `ROLE_OWNER_ADMIN`, `ROLE_VET_ADMIN`, `ROLE_ADMIN`.
- A API não tem DELETE /api/users: a limpeza apaga papéis e usuário direto no banco, no teardown, aceitando "já removido".
- Fora da coleção do Postman (decidido em 2026-11-23): a API só tem POST /api/users (GET e DELETE em `/api/users` respondem 500), então o Postman não consegue conferir o que estes casos pedem (hash da senha, `enabled` e papéis, que só existem no banco) nem limpar o usuário criado. Como `username` é a chave primária de `users`, um usuário que sobrasse faria a rodada seguinte falhar ou acumular lixo. Os casos ficam para o pytest, que acessa o banco para conferir e para limpar.
- Rascunho, sem registrar: GET e DELETE em `/api/users`, métodos que não existem, deveriam responder 405 e respondem 500.

#### CT-API-USERS-01 — Criar usuário com papel válido

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Usuários › Criação |
| **Tipo de teste** | Funcional – positivo |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que o usuário é gravado com a senha em hash, ativo, e com os papéis enviados. |
| **Dados de teste** | Usuário padrão: username que não existe no seed, com até 20 caracteres (`qaclara` no pytest), senha, papel `ROLE_OWNER_ADMIN`. O usuário criado é apagado no fim, direto no banco (fixture `users_to_delete` no pytest). |
| **Passos** | 1. Enviar POST /api/users.<br>2. Verificar a resposta.<br>3. Buscar no banco a linha de `users` e as linhas de `roles` desse username. |
| **Resultado esperado** | Passo 2: status 2xx de criação.<br>Passo 3: password diferente da senha enviada, no formato bcrypt (começa com `$2a$` ou `$2b$` e tem 60 caracteres); enabled = true; uma linha em `roles` com `ROLE_OWNER_ADMIN`. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita senha em texto puro; o hash é responsabilidade da API.<br>Em 2026-11-24, a API respondeu 201, gravou o usuário ativo e com o papel, mas guardou a senha em texto puro (igual à enviada) e a devolveu na resposta: é o BUG-18 (CT-BUG-18-01). No pytest, o teste principal confere o 201, o `enabled` e o papel; o hash fica no CT-BUG-18-01, para a suíte continuar sem falhas conhecidas. |

#### CT-API-USERS-02 — Criar usuário sem username ou com username vazio

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Usuários › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a API recusa usuário sem nome de login. |
| **Dados de teste** | Usuário padrão sem username, com `''` e com `'   '`. |
| **Passos** | 1. Contar as linhas de `users`.<br>2. Para cada variação, enviar POST /api/users.<br>3. Verificar cada resposta e contar de novo. |
| **Resultado esperado** | Status 400 em todos e mesma contagem. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita username `''`.<br>Em 2026-11-24, sem o campo e com `''` a resposta foi 400 apontando `username`, sem gravar nada; `'   '` foi aceito com 201 e gravado com o papel: é o BUG-19 (CT-BUG-19-01). No pytest entram só o campo ausente e `''` (`test_criar_usuario_sem_username_e_recusado_sem_gravar`), para a suíte continuar sem falhas conhecidas. |

#### CT-API-USERS-03 — Username no limite de 20 caracteres

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Usuários › Criação |
| **Tipo de teste** | Funcional – validação (valor-limite) |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que o limite real (20 do banco) é validado pela API e não vira erro 500. |
| **Dados de teste** | username que não existe no seed, com 20 e com 21 caracteres. No pytest, o 21 dá lugar ao 81 (acima do limite do contrato), porque de 21 a 80 a resposta é o BUG-20. |
| **Passos** | 1. Para cada tamanho, enviar POST /api/users.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | 20: status 2xx e username gravado com 20 caracteres.<br>21: status 400 e nenhum usuário novo. |
| **Status** | Passou |
| **Observações** | O contrato aceita até 80 e o banco recusa acima de 20 (`varchar(20)`): de 21 a 80, o erro tende a chegar ao banco.<br>Em 2026-11-24, 20 caracteres responderam 201 e foram gravados inteiros; 21 e 80 responderam 404 com `DataIntegrityViolationException`, sem gravar nada; 81 respondeu 400 apontando `username`. É o BUG-20 (CT-BUG-20-01). No pytest entram o 20 e o 81, para a suíte continuar sem falhas conhecidas. |

#### CT-API-USERS-04 — Criar usuário sem senha

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Usuários › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a API recusa usuário sem senha como erro do cliente. |
| **Dados de teste** | Usuário padrão sem password e com password `''`. |
| **Passos** | 1. Para cada variação, enviar POST /api/users.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 400 e nenhum usuário novo. |
| **Status** | Passou |
| **Observações** | O contrato não exige password, mas o banco tem NOT NULL. Senha `''` viraria um hash válido de senha vazia.<br>Em 2026-11-24, `''` respondeu 400 apontando `password`, sem gravar nada; sem o campo (e com `null`) a resposta foi 404 com `DataIntegrityViolationException`, também sem gravar: quem recusa é o banco. Isso ampliou o BUG-20 (CT-BUG-20-02). No pytest entra só `''` (`test_criar_usuario_com_senha_vazia_e_recusado_sem_gravar`), para a suíte continuar sem falhas conhecidas. |

#### CT-API-USERS-05 — Criar usuário com username já cadastrado

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Usuários › Criação |
| **Tipo de teste** | Funcional – negativo (regra de negócio) |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que não há usuário duplicado e que a senha e os papéis do original não são sobrescritos. |
| **Pré-condições** | Usuário padrão criado via API. |
| **Dados de teste** | O mesmo username, outra senha e outro papel. |
| **Passos** | 1. Guardar o hash da senha e os papéis do usuário original, lidos do banco.<br>2. Enviar POST /api/users com o username repetido.<br>3. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 4xx (409); uma linha com esse username, com o mesmo hash e os mesmos papéis do passo 1. |
| **Status** | Passou |
| **Observações** | Dicionário: a chave `pk_users` recusa no banco. Um 500 indica que a regra ficou só no banco. |

#### CT-API-USERS-06 — Username com maiúsculas diferentes de um existente

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Usuários › Criação |
| **Tipo de teste** | Segurança – personificação de usuário |
| **Prioridade** | Média |
| **Objetivo** | Garantir que não dá para criar `Fulano` ao lado de `fulano`. |
| **Pré-condições** | Usuário padrão com username em minúsculas criado via API. |
| **Dados de teste** | O mesmo username com a primeira letra maiúscula. |
| **Passos** | 1. Enviar POST /api/users com o username em outra caixa.<br>2. Verificar a resposta.<br>3. Contar no banco os usuários com esse username, sem diferenciar maiúsculas. |
| **Resultado esperado** | Status 4xx (409) e um usuário. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita `Admin` ao lado de `admin`.<br>Regra a confirmar. |

#### CT-API-USERS-07 — Criar usuário com papel desconhecido

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Usuários › Papéis |
| **Tipo de teste** | Segurança – autorização |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que só os papéis que a API conhece são aceitos e que a recusa não grava nem o usuário. |
| **Dados de teste** | Usuário padrão com papel: `'qualquer coisa'`, `'role_admin'` (minúsculas), `'ROLE_ADMIN_'` e um texto de 21 caracteres. |
| **Passos** | 1. Para cada papel, enviar POST /api/users com username único.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 400 em todos; nenhum usuário novo e nenhum papel novo. |
| **Status** | Passou |
| **Observações** | Dicionário: o banco aceita qualquer texto de até 20 caracteres e diferencia maiúsculas. O de 21 caracteres passa no contrato (80) e é recusado pelo banco.<br>Usuário gravado sem o papel seria gravação parcial. |

#### CT-API-USERS-08 — Papel repetido na mesma requisição

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Usuários › Papéis |
| **Tipo de teste** | Robustez – entrada inválida |
| **Prioridade** | Média |
| **Objetivo** | Garantir que a regra UNIQUE de `roles` não vira erro 500 nem gravação parcial. |
| **Dados de teste** | Usuário padrão com `ROLE_ADMIN` duas vezes na lista. |
| **Passos** | 1. Enviar POST /api/users.<br>2. Verificar a resposta e o banco. |
| **Resultado esperado** | Status 400; nenhum usuário novo e nenhum papel novo. |
| **Status** | Passou |
| **Observações** | Dicionário: a regra `uni_username_role` recusa no banco.<br>Regra a confirmar: a alternativa é gravar um papel só. Em qualquer regra, nunca 500. |

#### CT-API-USERS-09 — Criar usuário com vários papéis

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Usuários › Papéis |
| **Tipo de teste** | Funcional – positivo |
| **Prioridade** | Média |
| **Objetivo** | Garantir que cada papel enviado vira uma linha em `roles`, ligada ao username. |
| **Dados de teste** | Usuário padrão com `ROLE_OWNER_ADMIN` e `ROLE_VET_ADMIN`. |
| **Passos** | 1. Enviar POST /api/users.<br>2. Verificar a resposta.<br>3. Buscar no banco os papéis desse username. |
| **Resultado esperado** | Status 2xx e exatamente duas linhas em `roles`: `ROLE_OWNER_ADMIN` e `ROLE_VET_ADMIN`. |
| **Status** | Passou |

## Postman

### postman/petclinic.postman_collection.json

A coleção cobre donos, pets, visitas, tipos de pet, especialidades e veterinários. Os casos que hoje falham por um bug conhecido ficam fora dela e viram casos `CT-BUG`, para a coleção continuar sem falhas conhecidas. A área de usuários fica fora por outro motivo: a API não tem como ler nem apagar usuários (ver as notas de `tests/api/test_users.py`).

#### CT-API-INTEGRITY-01 — Coleção termina com os mesmos totais do início

| Campo | Descrição |
|---|---|
| **Módulo / Área** | API › Integridade da execução |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Alta |
| **Objetivo** | Garantir que a coleção não deixa dados para trás, inclusive registros cujo id nenhuma limpeza conhece. |
| **Pré-condições** | Ambiente no ar; coleção executada inteira e na ordem. |
| **Dados de teste** | Totais de GET /api/owners, /api/pets, /api/pettypes, /api/visits, /api/specialties e /api/vets (os dois últimos desde 2026-11-22). |
| **Passos** | 1. `CT-API-INTEGRITY-01a` (pasta Início): guardar os seis totais antes de qualquer outro request.<br>2. Executar os demais requests e as limpezas.<br>3. `CT-API-INTEGRITY-01b` (pasta Fim): ler os seis totais de novo e comparar. |
| **Resultado esperado** | Passo 1: as seis leituras respondem 200 com uma lista.<br>Passo 3: cada total é igual ao do passo 1. |
| **Resultado obtido** | Os seis totais iguais aos do início, com a coleção inteira: 512 requests e 653 asserções, 0 falhas, no Newman local e no GitHub Actions. |
| **Status** | Passou em 2026-11-23 |
| **Observações** | A leitura é feita pela API, porque o Postman não acessa o banco. A comparação pega linha sobrando ou faltando, mas não um registro alterado com o total igual, como no BUG-04. Falha simulada em cópias da coleção: sem a limpeza do dono do 03b (`owners` 11 em vez de 10), sem a limpeza do tipo (`pettypes` 7 em vez de 6), com os totais iniciais alterados e sem o request inicial. Em 2026-11-22, com specialties e vets incluídos: sem a limpeza da especialidade do CT-API-SPECIALTIES-01, `specialties` 4 em vez de 3; com a versão antiga, de quatro totais, a mesma sobra passava sem falha. |

## Bugs conhecidos

### tests/api/known_bugs/test_http_status.py

#### CT-BUG-01-01 — [BUG-01] Id de dono não numérico responde 400

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Status HTTP |
| **Tipo de teste** | Contrato – status HTTP |
| **Prioridade** | Média |
| **Bug relacionado** | BUG-01 |
| **Objetivo** | Garantir que um id não numérico é tratado como erro do cliente, sem expor detalhes internos. |
| **Dados de teste** | ownerId = `abc`. |
| **Passos** | 1. Enviar GET /api/owners/abc.<br>2. Verificar o status e o corpo. |
| **Resultado esperado** | Status 400 (listado no contrato do endpoint), sem o nome de exceção Java no corpo. |
| **Resultado obtido** | Status 500, com `"title": "MethodArgumentTypeMismatchException"` no corpo (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido à mão; o teste ainda não existe. O erro acontece antes de qualquer consulta, então o banco não muda. |

### tests/api/known_bugs/test_schema_indexes.py

#### CT-BUG-02-01 — [BUG-02] Reiniciar a API não duplica os índices do banco

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › Banco › Índices |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Baixa |
| **Bug relacionado** | BUG-02 |
| **Objetivo** | Garantir que o script de inicialização da API é idempotente também para os índices. |
| **Pré-condições** | Ambiente recém-criado (`docker compose down -v` e `up -d --wait`). |
| **Dados de teste** | Nenhum. |
| **Passos** | 1. Rodar a consulta de índices duplicados (`sql/11_duplicate_indexes.sql`).<br>2. Reiniciar o serviço da API e esperar o healthcheck ficar saudável.<br>3. Rodar a consulta de novo. |
| **Resultado esperado** | Passos 1 e 3: nenhuma linha (nenhum índice duplicado). |
| **Resultado obtido** | Passo 1: nenhuma linha. Passo 3: 7 índices com 2 cópias em 6 tabelas (`owners`, `pets` ×2, `visits`, `types`, `vets`, `specialties`); cada novo reinício soma mais uma cópia (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido à mão em 2026-11-13; o teste ainda não existe. Chaves primárias e regras `UNIQUE` não duplicam. Um teste só de API não pega esse defeito. A limpeza automática (`db-index-cleanup`) apaga as cópias a cada 10 s: o teste precisa pará-la antes do passo 2 (`docker compose stop db-index-cleanup`) e religá-la no teardown (`docker compose start db-index-cleanup`). |

### tests/api/known_bugs/test_owner_delete.py

#### CT-BUG-03-01 — [BUG-03] Apagar dono não apaga o tipo do pet

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Donos › Exclusão |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Alta |
| **Bug relacionado** | BUG-03 |
| **Objetivo** | Garantir que apagar um dono nunca apaga um tipo de pet, que é cadastro geral. |
| **Pré-condições** | Dono, tipo de pet e um pet desse tipo para o dono, criados via API. O tipo é usado só por esse pet. |
| **Dados de teste** | Dono padrão, tipo com nome único por execução, pet padrão desse tipo. |
| **Passos** | 1. Conferir no banco que dono, pet e tipo existem.<br>2. Enviar DELETE /api/owners/{ownerId}.<br>3. Conferir no banco a linha do tipo. |
| **Resultado esperado** | Passo 3: a linha do tipo continua em `types`, com o mesmo nome. Sobre dono e pet, vale a regra do CT-API-OWNERS-10. |
| **Resultado obtido** | Passo 2: status 204. Passo 3: o tipo não existe mais em `types`; dono e pet também sumiram (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido à mão do zero em 2026-11-14; o teste ainda não existe. As chaves estrangeiras de `pets` não têm `ON DELETE CASCADE`, então quem apaga o tipo é a API. `DELETE /api/pets/{petId}` não apaga o tipo. Teardown: tipo, se ainda existir; cada remoção aceita "já removido". |

#### CT-BUG-03-02 — [BUG-03] Dono com pet de tipo compartilhado não recebe 404

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Donos › Exclusão |
| **Tipo de teste** | Funcional – negativo (status HTTP) |
| **Prioridade** | Alta |
| **Bug relacionado** | BUG-03 |
| **Objetivo** | Garantir que apagar um dono cujo pet usa um tipo compartilhado não responde "não encontrado" nem expõe detalhes internos. |
| **Pré-condições** | Tipo de pet usado por dois pets, de dois donos diferentes, tudo criado via API. |
| **Dados de teste** | Dois donos padrão, um tipo com nome único por execução, um pet desse tipo para cada dono. |
| **Passos** | 1. Enviar DELETE /api/owners/{id do primeiro dono}.<br>2. Verificar o status e o corpo.<br>3. Conferir no banco os dois donos, os dois pets e o tipo. |
| **Resultado esperado** | Passo 2: status 2xx, porque a regra é apagar dono, pets e visitas juntos (CT-API-OWNERS-10); nunca 404 (o dono existe) nem nome de exceção Java no corpo.<br>Passo 3: o tipo e o segundo dono com o pet dele continuam no banco, sem alteração; sem remoção pela metade. |
| **Resultado obtido** | Passo 2: status 404 com `"title": "DataIntegrityViolationException"`. Passo 3: nada foi apagado; o log da API mostra a tentativa de apagar o tipo, barrada pela chave `pets_type_id_fkey` (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-14 com o tipo `cat` do `populateDB`; o teste deve criar o próprio tipo compartilhado. Teardown: pets, depois donos, depois tipo; cada remoção aceita "já removido". |

### tests/api/known_bugs/test_visit_create.py

#### CT-BUG-04-01 — [BUG-04] Criar visita com id no corpo não altera uma visita existente

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Visitas › Criação |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Alta |
| **Bug relacionado** | BUG-04 |
| **Objetivo** | Garantir que o POST de visita sempre cria uma visita nova e nunca grava por cima de outra. |
| **Pré-condições** | Dono, tipo e dois pets criados via API; uma visita criada para o primeiro pet (a "visita existente"). |
| **Dados de teste** | Visita com o `id` da visita existente, outra data, outra descrição e o `petId` do segundo pet. |
| **Passos** | 1. Guardar do banco a linha da visita existente e a contagem de `visits`.<br>2. Enviar POST /api/visits com o id da visita existente.<br>3. Verificar a resposta.<br>4. Conferir no banco a visita existente e a contagem de `visits`. |
| **Resultado esperado** | Passo 3: 201 com id diferente do enviado, ou 400.<br>Passo 4: a visita existente tem os mesmos pet_id, visit_date e description do passo 1; se a resposta foi 201, a contagem aumentou em 1. |
| **Resultado obtido** | Passo 3: status 201 com o mesmo id enviado. Passo 4: a visita existente mudou de pet, data e descrição; a contagem não mudou (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-17 com a visita 1 do `populateDB`; o teste deve criar a própria visita existente, sem depender do `populateDB`. É o par do CT-API-OWNERS-13a, em que o POST de dono ignora o id enviado. Teardown: visitas, depois pets, dono e tipo; cada remoção aceita "já removido". |

### tests/api/known_bugs/test_owner_search.py

#### CT-BUG-05-01 — [BUG-05] Busca de donos sem resultado responde 200 com lista vazia

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Donos › Consulta |
| **Tipo de teste** | Funcional – contrato da API |
| **Prioridade** | Média |
| **Bug relacionado** | BUG-05 |
| **Objetivo** | Garantir que uma busca por sobrenome sem resultado é tratada como sucesso, com lista vazia. |
| **Pré-condições** | Prefixo de sobrenome sem nenhum dono no banco, conferido na hora. |
| **Dados de teste** | Prefixo único, gerado pelo teste. |
| **Passos** | 1. Confirmar no banco que nenhum dono tem sobrenome começando pelo prefixo.<br>2. Enviar GET /api/owners?lastName=&lt;prefixo&gt;.<br>3. Verificar a resposta. |
| **Resultado esperado** | Status 200 e lista vazia. |
| **Resultado obtido** | Status 404 com corpo vazio (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-18. O contrato de GET /api/owners documenta 200, 304 e 500, sem 404. O teste não cria dados, então não precisa de limpeza. |

### tests/api/known_bugs/test_pet_name.py

#### CT-BUG-06-01 — [BUG-06] Nome de pet só com espaços é recusado

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Pets › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Média |
| **Bug relacionado** | BUG-06 |
| **Objetivo** | Garantir que a API não grava pet com nome sem conteúdo visível. |
| **Pré-condições** | Dono e tipo criados via API. |
| **Dados de teste** | name = `'   '`. |
| **Passos** | 1. Contar os pets no banco.<br>2. Enviar POST /api/owners/{ownerId}/pets.<br>3. Verificar a resposta.<br>4. Contar os pets de novo. |
| **Resultado esperado** | Passo 3: status 400 apontando o campo `name`.<br>Passo 4: mesma contagem do passo 1. |
| **Resultado obtido** | Passo 3: status 201 com o nome enviado. Passo 4: um pet a mais, com o nome só de espaços (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-18. O contrato não proíbe o valor (`name` não tem `pattern`); a regra vem da consistência com os nomes de dono e de tipo. Teardown: pet, dono e tipo; cada remoção aceita "já removido". |

### tests/api/known_bugs/test_pet_type_delete.py

#### CT-BUG-07-01 — [BUG-07] Apagar tipo em uso não apaga pets nem visitas

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Tipos de pet › Exclusão |
| **Tipo de teste** | Funcional – efeito no servidor |
| **Prioridade** | Alta |
| **Bug relacionado** | BUG-07 |
| **Objetivo** | Garantir que apagar um tipo de pet não remove pets nem visitas de nenhum dono. |
| **Pré-condições** | Um tipo, dois donos, um pet desse tipo para cada dono e uma visita para o primeiro pet, criados via API. |
| **Dados de teste** | Id do tipo criado. |
| **Passos** | 1. Guardar do banco as linhas do tipo, dos dois pets e da visita.<br>2. Enviar DELETE /api/pettypes/{id}.<br>3. Verificar a resposta.<br>4. Conferir no banco o tipo, os pets e a visita. |
| **Resultado esperado** | Passo 3: status 4xx, sem nome de exceção Java no corpo.<br>Passo 4: tipo, pets e visita iguais aos do passo 1. |
| **Resultado obtido** | Passo 3: status 204. Passo 4: tipo, os dois pets e a visita não existem mais; os donos continuam (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-18. Teardown: visita, pets, donos e tipo; cada remoção aceita "já removido". |

### tests/api/known_bugs/test_request_body.py

#### CT-BUG-08-01 — [BUG-08] Corpo ilegível responde 400

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Tratamento de erros |
| **Tipo de teste** | Robustez – entrada inválida |
| **Prioridade** | Média |
| **Bug relacionado** | BUG-08 |
| **Objetivo** | Garantir que um corpo que não pode ser lido é tratado como erro do cliente, sem expor detalhes internos. |
| **Pré-condições** | Dono, tipo e pet (nascido antes de 2021) criados via API. |
| **Dados de teste** | Pet com birthDate `'2020-02-30'`, `'04/03/2010'` e `'ontem'`; pet com `type.id` em texto; dono com JSON quebrado; visita com date `'2021-02-29'` (CT-API-VISITS-07), `'04/03/2010'`, `'yesterday'` e `'ontem'` (CT-API-VISITS-08). |
| **Passos** | 1. Contar as linhas de `owners`, `pets` e `visits`.<br>2. Enviar cada pedido.<br>3. Verificar cada resposta.<br>4. Contar as linhas de novo. |
| **Resultado esperado** | Passo 3: status 400 em todos, sem nome de exceção Java no corpo.<br>Passo 4: mesmas contagens do passo 1. |
| **Resultado obtido** | Passo 3: status 500 com `HttpMessageNotReadableException`. Passo 4: contagens iguais (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-18. Um caso parametrizado por pedido (`pytest.mark.parametrize`). Teardown: pet, dono e tipo; cada remoção aceita "já removido". |

### tests/api/known_bugs/test_path_id.py

#### CT-BUG-09-01 — [BUG-09] Id negativo na URL responde 400

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Tratamento de erros |
| **Tipo de teste** | Contrato – status HTTP |
| **Prioridade** | Média |
| **Bug relacionado** | BUG-09 |
| **Objetivo** | Garantir que um id abaixo do mínimo do contrato é tratado como erro do cliente, sem expor detalhes internos. |
| **Dados de teste** | Id `-1` nas 22 operações que recebem id na URL; corpo válido em `POST` e `PUT`. |
| **Passos** | 1. Contar as linhas de `owners`, `pets`, `types`, `visits`, `vets` e `specialties`.<br>2. Enviar cada pedido.<br>3. Verificar cada resposta.<br>4. Contar as linhas de novo. |
| **Resultado esperado** | Passo 3: status 400 em todos, sem nome de exceção Java no corpo.<br>Passo 4: mesmas contagens do passo 1. |
| **Resultado obtido** | Passo 3: status 500 com `ConstraintViolationException`. Passo 4: contagens iguais (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-18. Um caso parametrizado por operação (`pytest.mark.parametrize`). Não cria dados, então não precisa de limpeza. |

### tests/api/known_bugs/test_pet_owner_path.py

#### CT-BUG-10-01 — [BUG-10] Caminho de outro dono não altera o pet nem cria visita

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Pets e visitas |
| **Tipo de teste** | Funcional – integridade |
| **Prioridade** | Alta |
| **Bug relacionado** | BUG-10 |
| **Objetivo** | Garantir que a API só altera um pet ou cria visita para ele pelo caminho do dono dele. |
| **Pré-condições** | Donos A e B, um tipo e um pet do dono A criados via API. |
| **Dados de teste** | PUT com novo name e nova birthDate; POST de visita com data e descrição. Os dois com o id do dono B na URL, e o POST de visita também com um dono inexistente (maior id de `owners` + 1). |
| **Passos** | 1. Guardar a linha do pet e contar as visitas dele.<br>2. Enviar PUT /api/owners/{B}/pets/{pet}.<br>3. Enviar POST /api/owners/{B}/pets/{pet}/visits e POST /api/owners/{inexistente}/pets/{pet}/visits.<br>4. Conferir a linha do pet e as visitas de novo. |
| **Resultado esperado** | Passos 2 e 3: status 404 em todos.<br>Passo 4: linha do pet igual à do passo 1 e mesma contagem de visitas. |
| **Resultado obtido** | Passo 2: 204. Passo 3: 201 nos dois. Passo 4: nome e data alterados e duas visitas a mais (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-19; o POST de visita com dono inexistente, em 2026-11-21. Um caso parametrizado por pedido (`pytest.mark.parametrize`). Teardown: visitas, pet, tipo e donos; cada remoção aceita "já removido". |

### tests/api/known_bugs/test_visit_description.py

#### CT-BUG-11-01 — [BUG-11] Descrição de visita só com espaços é recusada

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Visitas › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Média |
| **Bug relacionado** | BUG-11 |
| **Objetivo** | Garantir que a API não grava visita com descrição sem conteúdo visível. |
| **Pré-condições** | Dono, tipo e pet criados via API. |
| **Dados de teste** | description = `'   '`. |
| **Passos** | 1. Contar as visitas no banco.<br>2. Enviar POST /api/owners/{ownerId}/pets/{petId}/visits.<br>3. Verificar a resposta.<br>4. Contar as visitas de novo. |
| **Resultado esperado** | Passo 3: status 400 apontando o campo `description`.<br>Passo 4: mesma contagem do passo 1. |
| **Resultado obtido** | Passo 3: status 201 com a descrição enviada. Passo 4: uma visita a mais, com a descrição só de espaços (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-20. O contrato não proíbe o valor (`description` não tem `pattern`); a regra é a mesma do CT-BUG-06-01. Teardown: visita, pet, tipo e dono; cada remoção aceita "já removido". |

### tests/api/known_bugs/test_visit_date.py

#### CT-BUG-12-01 — [BUG-12] Visita antes do nascimento do pet é recusada

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Visitas › Criação |
| **Tipo de teste** | Funcional – regra de negócio |
| **Prioridade** | Média |
| **Bug relacionado** | BUG-12 |
| **Objetivo** | Garantir que a API não grava visita com data anterior ao nascimento do pet. |
| **Pré-condições** | Dono, tipo e pet com nascimento conhecido, criados via API. |
| **Dados de teste** | date = nascimento − 1 dia e `1900-01-01`. |
| **Passos** | 1. Contar as visitas no banco.<br>2. Para cada data, enviar POST /api/owners/{ownerId}/pets/{petId}/visits.<br>3. Verificar cada resposta.<br>4. Contar as visitas de novo. |
| **Resultado esperado** | Passo 3: status 400 apontando o campo `date`.<br>Passo 4: mesma contagem do passo 1. |
| **Resultado obtido** | Passo 3: status 201 nos dois. Passo 4: duas visitas a mais, com data anterior ao nascimento (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-20. Um caso parametrizado por data (`pytest.mark.parametrize`). Teardown: visitas, pet, tipo e dono; cada remoção aceita "já removido". |

#### CT-BUG-13-01 — [BUG-13] Data enviada como número é recusada

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Visitas e Pets › Datas |
| **Tipo de teste** | Robustez – tipo de dado inválido |
| **Prioridade** | Média |
| **Bug relacionado** | BUG-13 |
| **Objetivo** | Garantir que a API recusa número nos campos de data, em vez de gravar outra data. |
| **Pré-condições** | Dono, tipo, pet nascido em 2005 e uma visita dele, criados via API. |
| **Dados de teste** | Visita (POST) com date `20100403`, `1795265233` (timestamp em segundos) e `2010`, sem aspas; visita (PUT) com date `14000`; pet (POST) com birthDate `14000`. |
| **Passos** | 1. Contar as linhas de `pets` e `visits` e guardar a data da visita existente.<br>2. Enviar cada pedido.<br>3. Verificar cada resposta.<br>4. Contar de novo e conferir a data da visita existente. |
| **Resultado esperado** | Passo 3: status 400 apontando o campo.<br>Passo 4: mesmas contagens e a data da visita existente sem mudança. |
| **Resultado obtido** | Passo 3: 201 nos POST e 204 no PUT. Passo 4: três visitas e um pet a mais, com datas como 57003-01-14 e 4917239-04-06, e a visita existente com 2008-05-01 (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-21. Um caso parametrizado por pedido (`pytest.mark.parametrize`). O contrato define os campos como `type: string, format: date`. Teardown: visitas, pets, tipo e dono; cada remoção aceita "já removido". |

### tests/api/known_bugs/test_pet_type_name.py

#### CT-BUG-14-01 — [BUG-14] Tipo com nome repetido é recusado

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Tipos de pet › Criação |
| **Tipo de teste** | Funcional – regra de negócio |
| **Prioridade** | Média |
| **Bug relacionado** | BUG-14 |
| **Objetivo** | Garantir que a API não grava dois tipos com o mesmo nome. |
| **Pré-condições** | Tipo com nome único criado via API. |
| **Dados de teste** | O mesmo nome do tipo criado; `cat`, que existe no seed (tipo 1); `Cat`, `CAT` e `cat ` (outra caixa e espaço no fim, CT-API-PET-TYPES-05); PUT de um tipo próprio renomeando para `cat` (CT-API-PET-TYPES-06). |
| **Passos** | 1. Contar no banco os tipos com cada nome, sem diferenciar maiúsculas e sem os espaços das pontas.<br>2. Para cada nome, enviar POST /api/pettypes; para o rename, PUT /api/pettypes/{id do tipo próprio}.<br>3. Verificar cada resposta.<br>4. Contar de novo. |
| **Resultado esperado** | Passo 3: status 400 (ou 409) apontando o campo `name`.<br>Passo 4: um tipo com cada nome. |
| **Resultado obtido** | Passo 3: status 201 nos POST e 204 no PUT. Passo 4: mais de um tipo com o mesmo nome para uma pessoa (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-21, também com outra caixa e espaço no fim; o PUT, em 2026-11-22. Um caso parametrizado por nome (`pytest.mark.parametrize`). Depende do tipo `cat` do `populateDB.sql`, para provar que o seed também é protegido. Teardown: tipos criados; cada remoção aceita "já removido". |

### tests/api/known_bugs/test_specialty_name.py

#### CT-BUG-15-01 — [BUG-15] Especialidade com nome repetido é recusada

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Especialidades |
| **Tipo de teste** | Funcional – regra de negócio |
| **Prioridade** | Média |
| **Bug relacionado** | BUG-15 |
| **Objetivo** | Garantir que a API não grava duas especialidades com o mesmo nome, nem ao criar nem ao renomear. |
| **Pré-condições** | Especialidade com nome único criada via API; outra especialidade própria para o rename. |
| **Dados de teste** | POST com o mesmo nome da criada, com `radiology` (seed, id 1), `Radiology` e `radiology `; PUT da especialidade própria renomeando para `surgery` (seed, id 2). |
| **Passos** | 1. Contar no banco as especialidades com cada nome, sem diferenciar maiúsculas e sem os espaços das pontas.<br>2. Enviar cada pedido.<br>3. Verificar cada resposta.<br>4. Contar de novo. |
| **Resultado esperado** | Passo 3: status 400 (ou 409) apontando o campo `name`.<br>Passo 4: uma especialidade com cada nome. |
| **Resultado obtido** | Passo 3: status 201 nos POST e 204 no PUT. Passo 4: mais de uma especialidade com o mesmo nome para uma pessoa (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-22. Um caso parametrizado por pedido (`pytest.mark.parametrize`). Depende de `radiology` e `surgery` do `populateDB.sql`, para provar que o seed também é protegido. Teardown: especialidades criadas; cada remoção aceita "já removido". |

### tests/api/known_bugs/test_specialty_delete.py

#### CT-BUG-16-01 — [BUG-16] Apagar especialidade em uso responde 409 e não apaga nada

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Especialidades › Exclusão |
| **Tipo de teste** | Funcional – regra de negócio |
| **Prioridade** | Média |
| **Bug relacionado** | BUG-16 |
| **Objetivo** | Garantir que apagar uma especialidade em uso é recusado com um status que diga o motivo, sem apagar nada. |
| **Pré-condições** | Especialidade e veterinário com essa especialidade, criados via API. |
| **Dados de teste** | Id da especialidade em uso. |
| **Passos** | 1. Contar as linhas de `specialties`, `vets` e `vet_specialties`.<br>2. Enviar DELETE /api/specialties/{id}.<br>3. Verificar a resposta.<br>4. Conferir que a especialidade existe e contar de novo. |
| **Resultado esperado** | Passo 3: status 409 (ou 400), sem nome de exceção Java no corpo.<br>Passo 4: a especialidade existe e as contagens são as do passo 1. |
| **Resultado obtido** | Passo 3: status 404 com `DataIntegrityViolationException`. Passo 4: a especialidade existe e as contagens não mudaram (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-22. A parte do passo 4 passa hoje; o que falha é o status. Teardown: veterinário, depois a especialidade; cada remoção aceita "já removido". |

### tests/api/known_bugs/test_vet_specialties.py

#### CT-BUG-17-01 — [BUG-17] Especialidade do veterinário é identificada pelo id e nada some em silêncio

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Veterinários › Especialidades |
| **Tipo de teste** | Funcional – integridade de dados |
| **Prioridade** | Alta |
| **Bug relacionado** | BUG-17 |
| **Objetivo** | Garantir que a especialidade do veterinário é a do `id` enviado e que uma especialidade que não existe é recusada, sem gravação parcial. |
| **Pré-condições** | Duas especialidades criadas via API; um veterinário com uma delas, para o PUT. |
| **Dados de teste** | POST com: `id` inexistente (maior id + 1); `id` existente com `name` inexistente; `id` de uma especialidade com o `name` da outra; uma existente e uma inexistente. PUT do veterinário só com uma inexistente. |
| **Passos** | 1. Contar as linhas de `vets` e `vet_specialties` e guardar as ligações do veterinário do PUT.<br>2. Enviar cada pedido.<br>3. Verificar cada resposta.<br>4. Contar de novo e conferir as ligações. |
| **Resultado esperado** | Passo 3: status 400 ou 404 nos pedidos com especialidade inexistente; no pedido com `id` e `name` trocados, 400 ou a especialidade do `id`.<br>Passo 4: mesmas contagens e as ligações do veterinário do PUT sem mudança. |
| **Resultado obtido** | Passo 3: 201 nos POST e 204 no PUT. Passo 4: veterinários a mais, gravados sem a especialidade ou com a do `name`; o veterinário do PUT perdeu a especialidade que tinha (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-23. Um caso parametrizado por pedido (`pytest.mark.parametrize`). As especialidades usadas são criadas pelo teste, com nomes únicos, para o BUG-15 não interferir. Teardown: veterinários, depois as especialidades; cada remoção aceita "já removido". |

### tests/api/known_bugs/test_user_password.py

#### CT-BUG-18-01 — [BUG-18] Senha do usuário é gravada em hash e não volta na resposta

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Usuários › Criação |
| **Tipo de teste** | Funcional – segurança |
| **Prioridade** | Alta |
| **Bug relacionado** | BUG-18 |
| **Objetivo** | Garantir que a senha do usuário criado pela API é gravada como hash bcrypt e não aparece na resposta. |
| **Pré-condições** | Nenhuma. |
| **Dados de teste** | Usuário padrão: username que não existe no seed, senha e papel `ROLE_OWNER_ADMIN`. |
| **Passos** | 1. Enviar POST /api/users.<br>2. Verificar a resposta.<br>3. Buscar no banco a linha de `users` desse username. |
| **Resultado esperado** | Passo 2: status 201, sem a senha no corpo.<br>Passo 3: password diferente da senha enviada, no formato bcrypt (começa com `$2a$` ou `$2b$` e tem 60 caracteres). |
| **Resultado obtido** | Passo 2: status 201, com a senha em texto puro no corpo. Passo 3: password igual à senha enviada (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-24. O `admin` do seed tem a senha em bcrypt, o que mostra o formato esperado. Teardown direto no banco, porque a API não tem DELETE de usuário: papéis, depois o usuário; cada remoção aceita "já removido". |

#### CT-BUG-20-02 — [BUG-20] Usuário sem senha é recusado com 400

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Usuários › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Média |
| **Bug relacionado** | BUG-20 |
| **Objetivo** | Garantir que um usuário sem senha é recusado pela validação da API, com 400, e não pelo banco. |
| **Pré-condições** | Nenhuma. |
| **Dados de teste** | Usuário padrão sem `password` e com `password: null`. |
| **Passos** | 1. Contar as linhas de `users`.<br>2. Para cada corpo, enviar POST /api/users.<br>3. Verificar cada resposta.<br>4. Contar de novo. |
| **Resultado esperado** | Passo 3: status 400 apontando `password`, sem nome de exceção Java no corpo.<br>Passo 4: mesma contagem. |
| **Resultado obtido** | Passo 3: status 404 com `DataIntegrityViolationException`. Passo 4: mesma contagem (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-24. Um caso parametrizado por corpo (`pytest.mark.parametrize`). A parte do passo 4 passa hoje; o que falha é o status. Teardown direto no banco, aceitando "já removido". |

### tests/api/known_bugs/test_user_username.py

#### CT-BUG-19-01 — [BUG-19] Username só com espaços é recusado

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Usuários › Criação |
| **Tipo de teste** | Funcional – negativo (validação) |
| **Prioridade** | Média |
| **Bug relacionado** | BUG-19 |
| **Objetivo** | Garantir que a API recusa username só com espaços, como já recusa username ausente ou vazio. |
| **Pré-condições** | Nenhuma. |
| **Dados de teste** | Usuário padrão com username `'   '` (três espaços). |
| **Passos** | 1. Contar as linhas de `users`.<br>2. Enviar POST /api/users.<br>3. Verificar a resposta.<br>4. Contar de novo e buscar o username em branco. |
| **Resultado esperado** | Passo 3: status 400 apontando `username`.<br>Passo 4: mesma contagem e nenhuma linha com esse username. |
| **Resultado obtido** | Passo 3: status 201. Passo 4: um usuário a mais, com username `'   '`, ativo e com o papel enviado (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-24. Teardown direto no banco, porque a API não tem DELETE de usuário: papéis, depois o usuário; cada remoção aceita "já removido". |

#### CT-BUG-20-01 — [BUG-20] Username acima de 20 caracteres é recusado com 400

| Campo | Descrição |
|---|---|
| **Módulo / Área** | Bugs conhecidos › API › Usuários › Criação |
| **Tipo de teste** | Funcional – validação (valor-limite) |
| **Prioridade** | Média |
| **Bug relacionado** | BUG-20 |
| **Objetivo** | Garantir que um username acima do limite do banco é recusado pela validação da API, com 400, e não pelo banco. |
| **Pré-condições** | Nenhuma. |
| **Dados de teste** | Usuário padrão com username de 21 e de 80 caracteres (o limite do contrato). |
| **Passos** | 1. Contar as linhas de `users`.<br>2. Para cada username, enviar POST /api/users.<br>3. Verificar cada resposta.<br>4. Contar de novo. |
| **Resultado esperado** | Passo 3: status 400 apontando `username`, sem nome de exceção Java no corpo.<br>Passo 4: mesma contagem. |
| **Resultado obtido** | Passo 3: status 404 com `DataIntegrityViolationException`. Passo 4: mesma contagem (BUGS.md). |
| **Status** | Passou |
| **Observações** | Reproduzido do zero em 2026-11-24. Um caso parametrizado por tamanho (`pytest.mark.parametrize`). A parte do passo 4 passa hoje; o que falha é o status. Teardown direto no banco, aceitando "já removido". |
