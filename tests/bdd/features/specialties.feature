# language: pt
@api @specialties
Funcionalidade: Gerenciamento de especialidades via API
  Como consumidor da API
  Quero que cadastro, atualização e exclusão gravem no banco exatamente o esperado
  Para garantir a integridade das especialidades dos veterinários

@CT_API_SPECIALTIES_01 @positiva @criacao @media
Cenário: Criar especialidade com o nome válido
  Dado que não existe uma especialidade com o nome "dermatologia" no banco
  Quando enviar POST para "/specialties" com o nome "dermatologia"
  Então deve responder 201
  E a especialidade deve estar gravada no banco com o nome enviado
  