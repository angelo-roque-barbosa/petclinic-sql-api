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

# CT_API_SPECIALTIES_04 Criar especialidade com nome já existente, o POST responde 201 e cria especialidade já existente no banco.
# O Bug está registrado no BUGS.md identificado como BUG-15

# CT_API_SPECIALTIES_05 Criar especialidade com o mesmo nome em maiúscula, o POST responde 201 e cria especialidade semelhantes no banco.
# O Bug está registrado no BUGS.md identificado como BUG-15

@CT_API_SPECIALTIES_06 @atualizacao @positiva @baixa
Cenário: Atualizar nome da especialidade
  Dado que não existe uma especialidade com o nome "dermatologia" no banco
  E existem duas especialidades no banco, a segunda é só de controle
  E que o total de especialidades no banco foi guardado
  Quando enviar PUT para "/specialties/{specialtyId}" com o nome "dermatologia"
  Então deve responder 204
  E a especialidade deve ter o novo nome no banco, no mesmo id
  E a especialidade de controle deve continuar a mesma no banco
  E o total de especialidades no banco deve continuar o mesmo

@CT_API_SPECIALTIES_07 @exclusao @positiva @baixa
Cenário: Apagar especialidade sem veterinários
  Dado existem duas especialidades no banco, a segunda é só de controle
  E o total de ligações entre veterinários e especialidades foi guardado
  Quando enviar DELETE para "/specialties/{specialtyId}"
  Então deve responder 204
  E a especialidade não deve existir no banco
  E a especialidade de controle deve continuar a mesma no banco
  E o total de ligações entre veterinários e especialidades deve continuar o mesmo
  