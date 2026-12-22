# Auditoria do MK I v0.3 (22/12/2026)

**Resultado:** no modelo 3D não sobrou nenhuma interferência, parafuso sem rosca ou peça que não caiba na mesa. Isso **não garante zero erro no braço montado**: três medidas ainda são suposição (plugue do servo, rolamento, módulos eletrônicos) e só se confirmam com a peça na mão. Por isso as duas peças de teste vêm antes de tudo.

Medidas do servo: [ficha oficial do STS3215-C018](https://akizukidenshi.com/goodsaffix/STS3215-C018.pdf), páginas 6 e 7.

## Erros da v0.2c corrigidos
| Erro | O que acontecia | Na v0.3 |
| --- | --- | --- |
| Garfos com vão de 42 mm | De horn a horn o servo tem ~36,6 mm: as placas não encostavam | Ressaltos até o horn, folga de 0,05 mm por lado |
| Conectores do ombro frente a frente, com ~3 mm | Não dava para ligar os cabos | 13 mm entre os corpos |
| Apoio do servo na base e na garra | Tapava os conectores | Aberto embaixo, com saída para o cabo |
| Parafusos do horn do giro | Sem espaço para a cabeça | Entram por cima, pelo canal da torre |
| Cabeças do disco espiral | Passavam 1,5 mm e batiam na placa-guia | Rebaixadas |
| Servo solto no sentido do eixo | Só os frisos seguravam | Frisos nas medidas de 29 e 32 mm da ficha |
| Tampa do servo entrando 1 mm na viga | Não fechava | Assento próprio |
| Cabeças M3 saltando embaixo da placa | A base não assentava na mesa | 6 pés de TPU de 5 mm |
| `configurar_servos.py`, comando `id` | Trocava o ID e parava com erro, deixando a EEPROM destravada | Trava no ID novo; testado com servo simulado |
| Lista de compra citando a C044 | Ela é de 7,4 V | Texto corrigido: só C018 ou C047 |

## O que foi testado
| Teste | Resultado |
| --- | --- |
| Malhas dos STL (relidos do disco) | Todas fechadas, 1 corpo, cabem em 220 × 220 mm |
| Interferência com o braço parado | Nenhuma |
| Faixa livre das juntas (passo de 2,5°) | Ombro −25/+115, cotovelo −107,5/+115, punho ±115, giro ±135 |
| Servo entra no bolso com o cabo ligado | Sim, nos 6 lugares |
| Parafusos: haste, apoio da cabeça e chave | Todos livres; 4,8 a 6,0 mm no inserto, 2,35 mm no horn |
| Eletrônica dentro da base | Cabe, sem encostar (medidas de vários módulos são estimadas) |
| Fatiamento de cada peça (PrusaSlicer, perfil genérico) | Todas fatiam; avisos só de peça pequena com pouca base (mordentes, pontas, presilhas) e pontes curtas |
| Corte a laser | Fechado; menor distância entre cortes 3,3 mm, até a borda 3,6 mm |

## Pontos que ficam abaixo do ideal
- **Parede em volta de alguns insertos: 2,68 a 2,9 mm**, abaixo da regra de 3,2. É parecido com o que a v0.2c já aceitava (2,7). Aplique o inserto devagar.
- **Peças laranja e tampas de baixo têm 1,1 a 3,0 mm.** Não seguram carga.
- **O braço ficou mais pesado**: braço 219 g, antebraço 202 g, garra 215 g (eram 162, 147 e 183).
- **223 de 1.260 poses** dentro dos limites batem na mesa, na base ou na torre. O software precisa bloquear essas zonas; esse código ainda não existe.

## Carga (massas estimadas; torque nominal do servo 10 kg·cm, travado 30)
| Pose | Objeto | Ombro, por servo | Cotovelo | Punho |
| --- | --- | --- | --- | --- |
| Esticado, 434 mm do ombro | vazio | 7,5 | 6,3 | 1,2 |
| Esticado | 100 g | 9,7 | 9,1 | 2,4 |
| Esticado | 150 g | **10,8** | **10,4** | 3,1 |
| Pegando na mesa, a 260 mm do centro | 150 g | 7,4 | 5,9 | 0 |

Carga recomendada: **150 g até ~260 mm do centro, 100 g esticado.** Conta com os 2 servos do ombro dividindo por igual; se dividirem 70/30, um deles passa de 10 já com o braço esticado e vazio. O ajuste é o comando `offset`.

Para pegar na mesa com a garra na vertical, o objeto precisa estar a pelo menos ~210 mm do centro da base.

## O que só o hardware confirma
1. Quanto o plugue sai do servo (usei 6,5 mm).
2. Furos e altura do rolamento lazy susan (usei 102 mm, 8 mm de altura, furo de 63).
3. Tamanho real dos módulos, do botão de emergência e se ele aceita painel de 6 mm.
4. Folgas na sua impressora e com o seu filamento.
5. Calor do servo dentro do bolso de PLA.
6. Relé, e-stop e scripts: nunca rodaram com hardware.
