# language: pt
@api @pets
Funcionalidade: Gerenciamento de pets via API
  Como consumidor de API
  Quero que cadastro, atualização e exclusão gravem no banco exatamente o esperado
  Para garantir a integridade dos pets dos donos

@CT_API_PETS_01 @positiva @criacao @alta
Cenário: Criar pet com dono válido
  Dado que existe um dono válido cadastrado
  Quando enviar POST para "/owners/{ownerId}/pets" com os dados:
    | name | birthDate  | typeId | typeName |
    | Meg  | 2008-12-12 | 2      | dog      |
  Então deve responder 201
  E o corpo da resposta deve conter o nome "Meg", a data de nascimento "2008-12-12" e o tipo "dog"
  E o pet "Meg" deve estar gravado no banco para esse dono

  @CT_API_PETS_02 @negativa @criacao @alta
  Esquema do Cenário: Criar pet sem os campos obrigatórios
    Dado que existe um dono sem pets e um tipo de pet
    Quando enviar POST para "/owners/{ownerId}/pets" com o pet padrão sem o campo "<campo>"
    Então deve responder 400
    E o dono não deve ter pets no banco

    Exemplos:
      | campo     |
      | name      |
      | birthDate |
      | type      |

  @CT_API_PETS_03 @negativa @criacao @media
  Cenário: Criar pet com nome vazio
    Dado que existe um dono sem pets e um tipo de pet
    Quando enviar POST para "/owners/{ownerId}/pets" com o pet padrão com o nome "vazio"
    Então deve responder 400
    E o dono não deve ter pets no banco

  # Nome de pet só com espaços é aceito pela API registrado no BUGS.md como BUG-06

  @CT_API_PETS_04a @positiva @baixa
  Cenário: Criar pet com nome com 30 caracteres
    Dado que existe um dono sem pets e um tipo de pet
    Quando enviar POST para "/owners/{ownerId}/pets" com o pet padrão com o nome "abcdefghijklmnopqrstuvwxyzabcd"
    Então deve responder 201
    E o dono deve ter um pet com o mesmo nome cadastrado no banco

  @CT_API_PETS_04b @negativa @baixa
  Cenário: Criar pet com nome com 31 caracteres
    Dado que existe um dono sem pets e um tipo de pet
    Quando enviar POST para "/owners/{ownerId}/pets" com o pet padrão com o nome "abcdefghijklmnopqrstuvwxyzabcde"
    Então deve responder 400
    E o dono não deve ter pets no banco

    @CT_API_PETS_05a @positiva @alta
  Cenário: Criar pet com a data de hoje
    Dado que existe um dono sem pets e um tipo de pet
    Quando enviar POST para "/owners/{ownerId}/pets" com o pet padrão com a data de nascimento "hoje"
    Então deve responder 201
    E o dono deve ter um pet cadastrado com a data de nascimento enviada

  @CT_API_PETS_05b @negativa @alta
  Cenário: Criar pet com a data de amanhã
    Dado que existe um dono sem pets e um tipo de pet
    Quando enviar POST para "/owners/{ownerId}/pets" com o pet padrão com a data de nascimento "amanhã"
    Então deve responder 400
    E o dono não deve ter pets no banco
  
  @CT_API_PETS_06a @positiva @baixa
  Cenário: Criar pet com data de nascimento de exatamente 50 anos atrás
    Dado que existe um dono sem pets e um tipo de pet
    Quando enviar POST para "/owners/{ownerId}/pets" com o pet padrão com a data de nascimento "50anosAtrás"
    Então deve responder 201
    E o dono deve ter um pet cadastrado com a data de nascimento enviada

  @CT_API_PETS_06b @negativa @baixa
  Cenário: Criar pet com data de nascimento de 50 anos e 1 dia atrás
    Dado que existe um dono sem pets e um tipo de pet
    Quando enviar POST para "/owners/{ownerId}/pets" com o pet padrão com a data de nascimento "50anosE1diaAtrás"
    Então deve responder 400
    E o dono não deve ter pets no banco

  # CT_API_PETS_07: data inexistente ou fora do formato responde 500 (BUG-08), registrado no BUGS.md

  @CT_API_PETS_09 @negativa @media
  Cenário: Criar pet com tipo inexistente
    Dado que existe um dono válido cadastrado
    Quando enviar POST para "/owners/{ownerId}/pets" com o pet padrão com tipo "maxIdType+1"
    Então deve responder 400 ou 404
    E o dono não deve ter pets no banco
    
  # CT_API_PETS_10: API grava novos valores e mantém o dono. (BUG-10) o dono da URL não é conferido em alterar pet e nem em criar visitas, registrado em BUGS.md

  @CT_API_PETS_11 @negativa @media
  Cenário: Mover pet para dono inexistente
    Dado que existe um dono válido com um pet no banco
    Quando enviar PUT para "/owners/{ownerId}/pets/{petId}" com um dono inexistente e os dados do pet
    Então deve responder 404
    E a linha do pet deve continuar a mesma de antes

  @CT_API_PETS_12 @positiva @media
  Cenário: Apagar pet sem visitas
    Dado que existe um dono válido com um pet no banco
    Quando enviar DELETE para "/pets/{petId}"
    Então deve responder 204
    E o pet não deve existir no banco
    E o dono deve continuar como antes no banco

  @CT_API_PETS_13 @positiva @alta
  Cenário: Apagar pet que tem visitas
    Dado que existe um dono válido com um pet no banco
    E o pet tem duas visitas e o dono tem outro pet com uma visita
    E os totais de pets e visitas foram guardados
    Quando enviar DELETE para "/pets/{petId}"
    Então deve responder 204
    E o pet e as duas visitas dele não devem existir no banco
    E o outro pet e a visita dele devem continuar no banco
    E o tipo do pet deve continuar no banco
    E o dono deve continuar como antes no banco

