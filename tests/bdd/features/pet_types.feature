# language: pt
@api @pet_types
Funcionalidade: Gerenciamento de tipos de pet via API
  Como consumidor da API
  Quero que cadastro, atualização e exclusão gravem no banco exatamente o esperado
  Para garantir a integridade dos tipos de pet

@CT_API_PET_TYPES_01 @positiva @criacao @media
Cenário: Criar tipo de pet com nome válido
  Dado que não existe um tipo de pet com o nome "coelho" no banco
  Quando enviar POST para "/pettypes" com o nome "coelho"
  Então deve responder 201
  E o tipo de pet deve estar gravado no banco com o nome enviado

@CT_API_PET_TYPES_02 @negativa @criacao @media
Esquema do Cenário: Criar tipo de pet sem nome, vazio ou só com espaços
  Dado que o total de tipos de pet no banco foi guardado
  Quando enviar POST para "/pettypes" com o corpo "<corpo>"
  Então deve responder 400
  E o total de tipos de pet no banco deve continuar o mesmo

  Exemplos:
  | corpo                 |
  | sem o campo name      |
  | name nulo             |
  | name vazio            |
  | name com três espaços |

@CT_API_PET_TYPES_03a @positiva @criacao @baixa
Esquema do Cenário: Criar tipo de pet com nome de 80 caracteres
  Dado que não existe um tipo de pet com o nome "<nome>" no banco
  Quando enviar POST para "/pettypes" com o nome "<nome>"
  Então deve responder 201
  E o tipo de pet deve estar gravado no banco com o nome enviado

  Exemplos:
  | nome                                                                             |
  | abcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzab |
  | áéíóúâêôãõçáéíóúâêôãõçáéíóúâêôãõçáéíóúâêôãõçáéíóúâêôãõçáéíóúâêôãõçáéíóúâêôãõçáéí |

@CT_API_PET_TYPES_03b @negativa @criacao @baixa
Cenário: Criar tipo de pet com nome de 81 caracteres
  Dado que o total de tipos de pet no banco foi guardado
  Quando enviar POST para "/pettypes" com o nome "abcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzabx"
  Então deve responder 400
  E o total de tipos de pet no banco deve continuar o mesmo
  