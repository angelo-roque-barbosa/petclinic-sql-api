# language: pt
@api @owners
Funcionalidade: Gerenciamento de donos via API
  Para garantir a integridade dos dados de donos
  Como consumidor da API
  Quero que cadastro, atualização e exclusão gravem no banco exatamente o esperado

@CT_API_OWNERS_01 @criacao @positiva @alta
  Cenário: Cadastro de dono válido e persistir os dados enviados
     Dado um dono padrão com firstName, lastName, address, city, telephone de 10 dígitos
     Quando envio um post para "/api/owners" com os dados do dono padrão
     Então a resposta deve ter status 201
     E o corpo da resposta deve conter os campos enviados e um "id"
     E deve existir no banco uma linha na tabela "owners" com id devolvido
     E os campos firstName, lastName, address, city e telephone devem ser iguais aos enviados

@CT_API_OWNERS_02 @negativa @alta
  Esquema do Cenário: Recusar cadastro de dono sem campo obrigatório e não gravar dono
     Dado o total de donos cadastrados no banco
     E um dono padrão sem o campo "<campo>"
     Quando envia um post para "/api/owners" com esses dados
     Então a resposta deve ter status 400
     E o erro de validação deve apontar apenas o campo "<campo>"
     E o total de donos no banco deve continuar o mesmo
    
    Exemplos: 
      | campo     |
      | firstName |
      | lastName  |
      | address   |
      | city      |
      | telephone | 

@CT_API_OWNERS_03 @negativa @valor_limite @alta
  Esquema do Cenário: Recusa telefone fora de 10 dígitos sem gravar e nem gerar erro 500
    Dado o total de donos cadastrados no banco
    E o dono padrão com o telephone "<telephone>"
    Quando enviar POST para "/api/owners"
    Então a resposta deve ter status 400
    E o total de donos no banco deve continuar o mesmo

    Exemplos: Fora do limite
      | telephone    | motivo         |
      | 608555102    | 9 dígitos      |
      | 60855510234  | 11 dígitos     |

@CT_API_OWNERS_04 @negativa @alta
  Esquema do Cenário: telefone com caracteres não numéricos ou vazio sem gravar o dono
    Dado o total de donos cadastrados no banco
    E o dono padrão com telephone "<telephone>"
    Quando enviar POST para "/api/owners"
    Então a resposta deve ter status 400
    E o total de donos no banco deve continuar o mesmo

    Exemplos:
      | telephone   | motivo                       |
      | abc        | só letras                    |
      | 60855510ab | 10 caracteres com letras     |
      | 608 555 10 | 10 caracteres com espaços    |
      |            | vazio                        |

@CT_API_OWNERS_05 @negativa @media
  Esquema do Cenário: Nome e sobrenome vazio ou só com espaços
    Dado o total de donos cadastrados no banco
    E o dono padrão com firstName "<firstName>" e lastName "<lastName>"
    Quando enviar POST para "/api/owners"
    Então a resposta deve ter status 400
    E o total de donos deve continuar o mesmo

  Exemplos:
    | firstName | lastName  | motivo                  |
    | <vazio>   | Lima      | firstName vazio         |
    | Clara     | <vazio>   | lastName vazio          |
    | <espacos> | Lima      | firstName com 3 espaços |
    | Clara     | <espacos> | lastName com 3 espaços  |

@CT_API_OWNERS_06a @criacao @positiva @media
  Esquema do Cenário: Nome e sobrenome com limite de 30 caracteres
    Dado o total de donos cadastrados no banco
    E o dono padrão com os campos "<firstName>" e "<lastName>" com 30 caracteres
    Quando enviar o POST para "/api/owners"
    Então a resposta deve ser status 201
    E o total de donos deve aumentar 1 no banco
    E o dono cadastrado deve ter "<firstName>" e "<lastName>"
  
    Exemplos:
      | firstName                       | lastName                           | Motivo                                 |
      | Abcdefghijklmnopqrstuvwxyzabcd  | Klmnopqrstklmnopqrstklmnopqrst     | firstName e fistName com 30 caracteres |
                             
@CT_API_OWNERS_06b @negativa @media
Esquema do Cenário: Nome ou sobrenome com 31 caracteres
  Dado o total de donos cadastrados no banco
  E o dono padrão com o nome "<firstName>" e o sobrenome "<lastName>"
  Quando eu enviar o POST para "/api/owners"
  Então a resposta deve ser status 400
  E o total de donos deve continuar o mesmo

  Exemplos:
    | firstName                       | lastName                        | motivo                   |
    | Abcdefghijklmnopqrstuvwxyzabcde | Klmnopqrstklmnopqrstklmnopqrst  | firstName com 31         |
    | Abcdefghijabcdefghijabcdefghij  | Klmnopqrstklmnopqrstklmnopqrstu | lastName com 31          |
    | Abcdefghijklmnopqrstuvwxyzabcde | Klmnopqrstklmnopqrstklmnopqrstu | ambos com 31             |

@CT_API_OWNERS_07 @atualizacao @positiva @alta
Cenário: Atualizar dono com dados válidos sem criar novo dono nem alterar pet
  Dado que existe um dono cadastrado com seu pet
  | firstName | lastName | address         | City   | telephone  |
  | Clara     | Lima     | Rua do Sol, 30  | Recife | 8199998888 |
  E a quantidade de donos no banco foi registrada
  Quando enviar PUT para "/api/owners/{id}" com os novos valores
  | firstName | lastName | address              | city   | telephone  |
  | Maria     | Souza    | Rua das Flores, 99   | Recife | 8199998888 |
  Então a resposta deve ser 204
  E a linha do dono com o mesmo id deve ter conter os novos valores
  E a quantidade total de donos no banco de dados deve permanecer a mesma
  E o pet deve continuar vinculado ao mesmo dono

@CT_API_OWNERS_08 @negativa @media
Esquema do Cenário: Atualizar dono com telefone invalido
  Dado que existe um dono cadastrado com seu pet
  E que os dados atuais do dono foram registrados
  Quando enviar PUT para "/api/owners/{id}" com o novo valor do campo "<telephone>"
  Então a resposta deve ser 400
  E a linha do dono no banco deve ser igual à registrada antes da chamada

  Exemplos:
    | telephone   |
    | abc         |
    | 81999988812 |

@CT_API_OWNERS_09 @exclusao @positiva @media 
Cenário: Apagar dono sem pet
  Dado que existe um dono cadastrado sem pet
  Quando enviar DELETE para "/api/owners/{id}"
  Então a resposta deve ser 204
  E GET do dono apagado deve responder 404

@CT_API_OWNERS_10 @exclusao @positiva @alta
Cenário: Apagar dono remove junto pet e visita dele
  Dado que existe um dono cadastrado com pet e visita
  Quando enviar DELETE para "/api/owners/{id}"
  Então a responde deve ser 200
  E GET ao dono responde 404
  E GET ao pet responde 404
  E GET a visita responde 404

@CT_API_OWNERS_11 @consulta @negativa @media
Cenário: GET para id numérico não existente responde 404
  Dado que não existe dono com id 9999
  Quando enviar GET para "/api/owners/{id}" com o id 9999
  Então a resposta deve ser 404
  E o corpo da resposta deve conter a mensagem de erro de dono não encontrado

@CT_API_OWNERS_12 @consulta @positiva @media
Cenário: GET devolve exatamente os donos do banco cujo sobrenome começa com o termo
  Dado que existem donos cadastrados com os sobrenomes "Quixadaum" e "Quixadadois"
  E exite um dono cadastrado com o sobrenome "outrosobrenome"
  Quando enviar GET para "/api/owners?lastName=<Quixada>"
  Então a resposta deve ser 200
  E os ids retornados devem ser exatamente os dos donos "Quixadaum" e "Quixadadois"
  E todos os sobrenomes retornados devem começar com o prefixo "Quixada"
  E o dono "outrosobrenome" não deve ser retornado

@CT_API_OWNERS_13 @criacao @positiva @alta
Cenário: Enviar POST com id de dono existente não sobrescreve o dono cadastrado
  Dado que existe dono cadastrado com id "01"
  Quando enviar POST para "/api/owners" com os dados
  | firstName | lastName | address             | city   | telephone  | id |
  | Jão       | Souza    | Rua das Flores, 110 | Recife | 8199988877 | 1  |
  Então a resposta deve ser 201
  E o id devolvido deve ser diferente de "01"
  E o GET do id devolvido deve responder 200 com os dados enviados
  E o GET do id 01 deve responder 200 com os dados originais inalterados

@CT_API_OWNERS_14 @criacao @negativa @media
Cenário: API deve recusar POST com nome e sobrenome com caracteres numéricos
  Quando enviar POST para "/api/owners" com os dados
  | firstName | lastName | address             | city   | telephone  |
  | Jão2      | Souza3   | Rua das Flores, 110 | Recife | 8199988877 |
  Então a resposta deve ser 400
  E o corpo da resposta deve indicar os campos "<firstName>" e "<lastName>" inválidos
  E o dono com nome "Jão2" e sobrenome "Souza3" não deve estar no banco

@CT_API_OWNERS_15 @criacao @positiva @media
Cenário: Cadastrar dono com nome e sobrenome com valor limite mínimo 
  Quando envia POST para "/api/owners" com os dados
  | firstName | lastName | address             | city   | telephone  |
  | A         | A        | Rua das Flores, 110 | Recife | 8199988877 |
  Então a resposta deve ser 201
  E GET do id devolvido responde dono com os dados cadastrados nome "A" e sobrenome "A"

