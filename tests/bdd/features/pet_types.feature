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
