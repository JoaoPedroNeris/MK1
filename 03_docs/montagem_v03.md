# Montagem e cabos da v0.3 (22/12/2026)

## Antes de tudo
1. Imprima `teste_bolso` e `teste_garfo` (`01_imprimir/00_teste_primeiro`) com o mesmo filamento e perfil do braço. Precisa de **um servo com os dois horns**.
2. O servo tem que entrar no `teste_bolso` por cima, com o cabo ligado, sem forçar e sem folga visível.
3. O `teste_garfo` tem que encostar nos dois horns ao mesmo tempo e girar com o plugue ligado sem raspar nele.
4. Se um dos dois falhar, pare e me diga o que aconteceu: ajusto `params.py` e exporto tudo de novo.
5. Configure os IDs dos 6 servos **antes** de montar (um de cada vez no barramento).

## Ordem
1. **Insertos** em todas as peças (32).
2. **Base:** parafuse o Arduino. Coloque o servo do giro no berço, motor para cima, cabo já ligado (o plugue fica embaixo). Prenda a placa de acrílico por baixo e cole os 6 pés.
3. **Tampa, rolamento e torre juntos, na bancada:** rolamento na tampa, depois torre no rolamento. O botão de emergência também entra agora.
4. Baixe o conjunto sobre a base, passe o cabo do giro pelo duto da torre e aperte os 4 parafusos da tampa.
5. **Torre no horn do giro:** 4 M3×8 pelo canal central. Isto é **antes** de colocar os servos do ombro, porque eles cobrem o canal. O parafuso fica a ~80 mm de profundidade: precisa de chave 2,5 mm de haste longa (80 mm ou mais).
6. **Servos do ombro:** ligue os cabos primeiro, com os conectores virados para o meio. Depois encaixe os dois e feche as tampas. Centralize os dois (`centro --ids 2 3`) antes de prender o braço.
7. **Braço, antebraço e garra:** servo no bolso com o cabo ligado, tampa, e só então o garfo da peça seguinte nos horns.
8. **Cabos:** pelo canal de baixo, tampas de baixo com as presilhas, laço à mostra em cada junta com ~5 cm de folga, sempre do lado +Y. Mova cada junta à mão até o fim dos dois lados.
9. **Peças laranja** por último, com fita dupla-face: 6 anéis, 4 placas laterais (L e R são espelhadas), 2 frisos, 4 arcos e a placa da frente.

## Limites que o software precisa respeitar
| Junta | Usar | Bate em |
| --- | --- | --- |
| Giro | −135° a +135° | cabo, não a peça |
| Ombro | −20° a +110° | −27,5° e +117,5° |
| Cotovelo | −105° a +110° | −110° e +117,5° |
| Punho | −110° a +110° | −117,5° e +117,5° |

Dentro desses limites ainda dá para bater na mesa ou na própria base (223 das 1.260 poses testadas batem em alguma coisa). O software precisa checar isso antes de mover.
