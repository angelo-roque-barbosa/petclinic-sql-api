# language: pt
@api @visits
Funcionalidade: Gerenciamento de visitas via API
  Como consumidor da API
  Quero que cadastro, atualização e exclusão gravem no banco exatamente o esperado
  Para garantir a integridade das visitas dos pets dos donos

@CT_API_VISITS_01 @positiva @criacao @alta
Cenário: Criar visita com dados válidos
  Dado que existe um dono válido com um pet no banco
  Quando enviar POST para "/visits" com a data "2026-11-15" e uma descrição única
  Então deve responder 201
  E a visita deve estar gravada no banco para o pet com a data e a descrição enviadas

@CT_API_VISITS_02 @negativa @criacao @alta
Esquema do Cenário: Criar visita sem campo obrigatório
  Dado que existe um dono válido com um pet no banco
  Quando enviar POST para "/visits" com a visita padrão sem o campo "<campo>"
  Então deve responder 400
  E o pet não deve ter visitas no banco

  Exemplos:
  | campo       |
  | date        |
  | description |

@CT_API_VISITS_03 @negativa @criacao @media
Cenário: Criar visita com descrição vazia
  Dado que existe um dono válido com um pet no banco
  Quando enviar POST para "/visits" com a visita padrão com a descrição "vazio"
  Então deve responder 400
  E o pet não deve ter visitas no banco

  # CT_API_VISITS_03: descrição só com espaços é aceita pela API (201), registrada como BUG-11 no BUGS.md

@CT_API_VISITS_04a @positiva @baixa
Cenário: Criar visita com descrição de 255 caracteres
  Dado que existe um dono válido com um pet no banco
  Quando enviar POST para "/visits" com a visita padrão com a descrição "Consulta de rotina com vacinacao e exame geral Consulta de rotina com vacinacao e exame geral Consulta de rotina com vacinacao e exame geral Consulta de rotina com vacinacao e exame geral Consulta de rotina com vacinacao e exame geral Consulta de rotina c"
  Então deve responder 201
  E a visita deve estar gravada no banco para o pet com a data e a descrição enviadas

@CT_API_VISITS_04b @negativa @baixa
Cenário: Criar visita com descrição de 256 caracteres
  Dado que existe um dono válido com um pet no banco
  Quando enviar POST para "/visits" com a visita padrão com a descrição "Consulta de rotina com vacinacao e exame geral Consulta de rotina com vacinacao e exame geral Consulta de rotina com vacinacao e exame geral Consulta de rotina com vacinacao e exame geral Consulta de rotina com vacinacao e exame geral Consulta de rotina cx"
  Então deve responder 400
  E o pet não deve ter visitas no banco

@CT_API_VISITS_05a @positiva @criacao @alta
Cenário: Criar visita no dia do nascimento do pet
  Dado que existe um dono válido com um pet no banco
  Quando enviar POST para "/visits" com a data "dataDeNascimentoDoPet" e uma descrição única
  Então deve responder 201
  E a visita deve estar gravada no banco para o pet com a data e a descrição enviadas

#API não conferi datas de POST para "/visits" aceita visitas com datas antes do nascimento do pet, registrado como BUG-12 no BUGS.md.

@CT_API_VISITS_06 @positiva @criacao @media
Cenário: Criar visita com 30 dias no futuro
 Dado que existe um dono válido com um pet no banco
 Quando enviar POST para "/visits" com a data "hoje+30dias" e uma descrição única
 Então deve responder 201
 E a visita deve estar gravada no banco para o pet com a data e a descrição enviadas

# Hoje não há limite de antecedência para agendamentos: a API aceita datas de anos e milênios à frente.

@CT_API_VISITS_07 @positiva @criacao @media
Cenário: Criar visita no dia 29/02 de um ano bissexto
  Dado que existe um dono válido com um pet nascido em 2019
  Quando enviar POST para "/visits" com a data "2020-02-29" e uma descrição única
  Então deve responder 201
  E a visita deve estar gravada no banco para o pet com a data e a descrição enviadas

# CT_API_VISITS_07: 29/02 em ano não bissexto (2021-02-29) responde 500 (BUG-08), registrado no BUGS.md

# CT_API_VISITS_08: data fora do formato ISO ('04/03/2010', 'yesterday', 'ontem') responde 500 (BUG-08)
# e o número 20100403 é gravado como 57003-01-14 (BUG-13); registrados no BUGS.md

@CT_API_VISITS_09 @positiva @criacao @baixa
Cenário: Criar visita duplicada
  Dado que existe um dono válido com um pet e uma visita no banco
  Quando enviar POST para "/visits" com as mesmas informações da visita já registrada
  Então deve responder 201
  E o pet deve ter duas visitas iguais no banco, uma de cada envio
  E a primeira visita deve continuar a mesma de antes

@CT_API_VISITS_10 @negativa @criacao @media
Cenário: Criar visita para pet inexistente
  Dado que existe um dono válido com um pet no banco
  Quando enviar POST para "/visits" com um pet inexistente e uma descrição única
  Então deve responder 404
  E o total de visitas no banco deve continuar o mesmo
  E o pet não deve ter visitas no banco 

# CT_API_VISITS_11: visita enviada pelo dono errado (dono A na URL, pet do dono B) responde 201 e é gravada (BUG-10);
# com dono inexistente na URL também responde 201, porque o dono da URL é ignorado; registrado no BUGS.md

@CT_API_VISITS_12 @positiva @exclusao @media
Cenário: Apagar visita
  Dado que existe um dono válido com um pet e duas visitas no banco
  Quando enviar DELETE para "/visits/{visitId}"
  Então deve responder 204
  E a visita não deve existir no banco
  E a outra visita do pet deve continuar no banco
  E o dono e o pet devem continuar no banco
