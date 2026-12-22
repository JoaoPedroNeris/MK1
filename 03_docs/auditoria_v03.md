# Auditoria do MK I v0.3b (22/12/2026)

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
- **O braço cede mais que o da v0.3**: ver a tabela de resistência abaixo.
- **223 de 1.260 poses** dentro dos limites batem na mesa, na base ou na torre. O software precisa bloquear essas zonas; esse código ainda não existe.

## Peso
Correção: a primeira versão deste relatório dizia que o braço tinha passado de 162/147/183 g para 219/202/215 g. A comparação estava errada, porque usou duas formas de contar. Com a mesma conta, a v0.3 ganhou cerca de 48 g (8%) sobre a v0.2c. Parte era necessária (garfos que encostam no servo, espaço dos conectores); parte era visual ou material maciço sem função.

| Conjunto, com servos (gramas do fatiador) | v0.3 | v0.3b |
| --- | --- | --- |
| Braço | 213 | 181 |
| Antebraço | 195 | 168 |
| Garra | 206 | 177 |
| **Total que se move** | **614** | **526** |

v0.3 em PLA com 4 perímetros e 25%; v0.3b com 3 perímetros e 15%. Cerca de 225 g são servos, horns, parafusos e cabos, que não dá para aliviar.

## Carga (torque nominal do servo 10 kg·cm, travado 30)
| Pose | Objeto | Ombro, por servo | Cotovelo | Punho |
| --- | --- | --- | --- | --- |
| Esticado, 434 mm do ombro | vazio | 6,2 | 5,2 | 1,0 |
| Esticado | 100 g | 8,4 | 7,9 | 2,2 |
| Esticado | 150 g | 9,5 | 9,3 | 2,8 |
| Esticado | 200 g | **10,6** | **10,7** | 3,4 |
| Pegando na mesa, a 260 mm do centro | 200 g | 7,1 | 5,8 | 0 |

Carga recomendada: **200 g até ~260 mm do centro, 150 g esticado** (era 150 e 100). O limite calculado esticado é ~173 g. Isso vale com os 2 servos do ombro dividindo por igual. Se dividirem 70/30, o limite esticado cai para ~40 g e, a 260 mm do centro, para ~200 g: o ajuste com o comando `offset` importa mais que qualquer grama.

**Teto:** se as peças impressas não pesassem nada, o limite esticado seria ~270 g, com estes servos e comprimentos.

## Resistência (200 g esticado, com fator 2,5 de tranco)
| Peça | Tensão máxima | Descida na ponta da peça | Giro na ponta da peça |
| --- | --- | --- | --- |
| Braço, v0.3 → v0.3b | 3,7 → 5,8 MPa | 1,0 → 1,4 mm | 0,9 → 1,5° |
| Antebraço, v0.3 → v0.3b | 1,5 → 2,3 MPa | 0,4 → 0,5 mm | 0,3 → 0,6° |

O PLA aguenta bem mais que isso, mesmo entre camadas. A conta trata a peça como maciça, então com 15% de preenchimento ela cede mais do que a tabela mostra. Tranco forte, calor e carga parada por horas não foram simulados.

Para pegar na mesa com a garra na vertical, o objeto precisa estar a pelo menos ~210 mm do centro da base.

## O que só o hardware confirma
1. Quanto o plugue sai do servo (usei 6,5 mm).
2. Furos e altura do rolamento lazy susan (usei 102 mm, 8 mm de altura, furo de 63).
3. Tamanho real dos módulos, do botão de emergência e se ele aceita painel de 6 mm.
4. Folgas na sua impressora e com o seu filamento.
5. Calor do servo dentro do bolso de PLA.
6. Relé, e-stop e scripts: nunca rodaram com hardware.
