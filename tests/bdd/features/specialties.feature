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
  
@CT_API_SPECIALTIES_02 @negativa @criacao @media
Esquema do Cenário: Criar especialidade sem nome, vazio ou só com espaços
  Dado que o total de especialidades no banco foi guardado
  Quando enviar POST para "/specialties" com o corpo "<corpo>"
  Então deve responder 400
  E o total de especialidades no banco deve continuar o mesmo

  Exemplos:
  | corpo                 |
  | sem o campo name      |
  | name nulo             |
  | name vazio            |
  | name com três espaços |

@CT_API_SPECIALTIES_03a @positiva @criacao @baixa
Esquema do Cenário: Criar especialidade com nome de 80 caracteres
  Dado que não existe uma especialidade com o nome "<nome>" no banco
  Quando enviar POST para "/specialties" com o nome "<nome>"
  Então deve responder 201
  E a especialidade deve estar gravada no banco com o nome enviado

  Exemplos:
  | nome |
  | abcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzab |
  | cirurgia & ortopedia / abcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzáéíóú |

@CT_API_SPECIALTIES_03b @negativa @criacao @baixa
Cenário: Criar especialidade com nome de 81 caracteres
  Dado que o total de especialidades no banco foi guardado
  Quando enviar POST para "/specialties" com o nome "abcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzabx"
  Então deve responder 400
  E o total de especialidades no banco deve continuar o mesmo
