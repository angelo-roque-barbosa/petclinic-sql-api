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
  
  # CT_API_PET_TYPES_04: tipo com nome já existente é aceito pela API (201), com dois tipos de mesmo nome
  # no banco (BUG-14); registrado no BUGS.md

  # CT_API_PET_TYPES_05: o mesmo nome com maiúsculas ou espaços diferentes ('Gato', 'gato ') é aceito (201),
  # ampliando o BUG-14; registrado no BUGS.md

@CT_API_PET_TYPES_06 @atualizacao @positiva @baixa
Cenário: Atualizar nome do tipo do pet
  Dado que não existe um tipo de pet com o nome "coelho" no banco
  E existem dois tipos de pet no banco, o segundo é só de controle
  Quando enviar PUT para "/pettypes/{typeId}" com o id do tipo e o nome "coelho"
  Então deve responder 204
  E o tipo deve ter o novo nome no banco, no mesmo id
  E o tipo de controle deve continuar o mesmo no banco

@CT_API_PET_TYPES_07 @exclusao @positiva @baixa
Cenário: Apagar tipo de pet sem pets
  Dado existem dois tipos de pet no banco, o segundo é só de controle
  Quando enviar DELETE para "/pettypes/{typeId}" com o id do tipo
  Então deve responder 204
  E o tipo do mesmo id não deve existir no banco
  E o tipo de controle deve continuar o mesmo no banco
  
# CT_API_PET_TYPES_08 Apagar tipo de pet em uso, hoje o DELETE responde 204 e apaga o tipo, juntamente com os pets e as visitas dos pets do tipo apagado.
# O BUG foi registrado como; CT-BUG-07-01 está em BUGS.md
