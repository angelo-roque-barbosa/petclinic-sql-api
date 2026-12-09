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