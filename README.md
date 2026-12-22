# Stark Desk MK I — pasta do projeto (v0.3b)

Atualizada em 22/12/2026. Nada foi apagado: o que saiu do caminho está em `99_arquivo/`, e o arquivo `MAPA_movimentacao.md` diz de onde veio cada coisa.

**Regra de ouro:** para imprimir ou montar, use **só** `01_imprimir/`. Se um STL não está lá, ele não é para imprimir.

## Estrutura

| Pasta | O que tem | Quando usar |
| --- | --- | --- |
| `01_imprimir/` | Só os STL finais e atuais, separados por subconjunto. O sufixo `_x3`, `_x7`, `_x2` no nome é a quantidade a imprimir. | Na hora de fatiar e imprimir. |
| `02_cad_fonte/cad_v03/` | Código paramétrico da v0.3 (`params.py` com todas as medidas, `parts.py`, `montagem.py`, `auditoria.py`, `cargas.py`, `exportar.py`) e o visor 3D. | Para mudar uma medida e gerar STL de novo. |
| `02_cad_fonte/cad/` | CAD antigo, da v0.2c. | Não usar. |
| `02_cad_fonte/fusion_scripts/` | Scripts do Fusion: garra, cupom de teste, importar montagem. São da v0.2c; o da garra agora grava em `99_arquivo/v0.2c`. | Para mexer na garra ou no cupom no Fusion. |
| `03_docs/` | Montagem, parafusos, auditoria da v0.3, eletrônica e cupom. | Para consultar durante a montagem. |
| `04_imagens/` | Imagens atuais (v0.3b em 4 vistas e peças vazadas; garra, eletrônica e cabos ainda da v0.2). | Referência visual. |
| `06_software/` | Script Python de configuração dos servos e sketch do Arduino (relé, e-stop, botão PARAR). Ainda não testados com hardware. | Na bancada, quando a eletrônica chegar (fase 1). |
| `05_visualizacao_fusion/montagem_b/` | Malhas da montagem **da v0.2c** (inclui servos, eletrônica, lazy susan). **Não são para imprimir.** | Abrir no Fusion com `importar_montagem_v02.py` para ver como tudo encaixa. |
| `99_arquivo/` | v0.1, **v0.2c completa**, backup antes da correção de paredes, STL obsoletos, montagem antiga com mastro e mola, imagens antigas. | Só se precisar recuperar algo. Não imprima nada daqui. |

## O que imprimir

**Não imprima nada da v0.2c**: vários encaixes não batem com o servo real (veja `03_docs/auditoria_v03.md`). Os STL já estão na posição de impressão. Perfil: 0,2 mm, **3 perímetros, 15% giroide**, 4 camadas em cima e 3 embaixo. Só a `turret` vai com 4 perímetros e 25%: ela segura os 2 servos do ombro e o peso dela não tira carga. Imprimir o braço mais cheio que isso só come carga útil. PLA serve para o protótipo; as peças que seguram servo (`turret`, `upper_arm`, `forearm`, `garra_base`, `servo_cap`) vão melhor em PETG depois.

| Arquivo (`01_imprimir/…`) | Qtd | Cor | Suporte | Filamento |
| --- | --- | --- | --- | --- |
| `00_teste_primeiro/teste_bolso.stl` | 1 | qualquer | não | 18 g |
| `00_teste_primeiro/teste_garfo.stl` | 1 | qualquer | sim | 34 g |
| `01_base/base_shell.stl` | 1 | preto | sim | 227 g |
| `01_base/turret.stl` | 1 | preto | sim | 191 g |
| `01_base/arco_torre_x4.stl` | 4 | laranja | não | 5 g |
| `01_base/faixa_frente.stl` | 1 | laranja | não | 6 g |
| `01_base/pe_TPU_x6.stl` | 6 | TPU 95A | não | 8 g |
| `02_braco/upper_arm.stl` | 1 | preto | sim | 96 g |
| `02_braco/forearm.stl` | 1 | preto | sim | 82 g |
| `02_braco/servo_cap_x4.stl` | 4 | preto | não | 31 g |
| `02_braco/upper_cover.stl` | 1 | preto | não | 6 g |
| `02_braco/fore_cover.stl` | 1 | preto | não | 5 g |
| `02_braco/upper_armor_L.stl` | 1 | laranja | não | 3 g |
| `02_braco/upper_armor_R.stl` | 1 | laranja | não | 3 g |
| `02_braco/fore_armor_L.stl` | 1 | laranja | não | 4 g |
| `02_braco/fore_armor_R.stl` | 1 | laranja | não | 4 g |
| `02_braco/anel_junta_x6.stl` | 6 | laranja | não | 19 g |
| `03_garra/garra_base.stl` | 1 | preto | sim | 69 g |
| `03_garra/carcaca.stl` | 1 | preto | não | 13 g |
| `03_garra/disco_espiral.stl` | 1 | laranja | não | 8 g |
| `04_cabos/presilha_cabo_x7.stl` | 7 | preto | não | 9 g |
| `03_garra/placa_guia.stl` | 1 | preto | não | 10 g |
| `03_garra/mordente_1/2/3.stl` | 1 de cada | laranja, 100% de preenchimento | não (use brim) | 7 g |
| `03_garra/ponta_TPU_1/2/3.stl` | 1 de cada | TPU 95A | não (deite no fatiador) | 1 g |

Total aproximado em PLA, com suporte: 739 g preto, 59 g laranja, 9 g TPU, mais 52 g das 2 peças de teste. Calculado no PrusaSlicer com perfil genérico; na P1S muda um pouco.

O cupom `fit_coupon_v02b.stl` continua valendo para as folgas de furo e inserto.

**Laser** (`05_laser_acrilico/`, SVG e DXF): tampa 184 × 164 mm e placa 269 × 180 mm, as duas em acrílico **preto** de 6 mm. Vermelho/CORTAR corta, preto/GRAVAR grava.

## Ordem de uso

1. Imprima **só** `teste_bolso` e `teste_garfo` e prove com um servo de verdade (`03_docs/montagem_v03.md`).
2. Passou nos dois: imprima base, braço, garra e presilhas, nessa ordem.
3. Monte seguindo `03_docs/montagem_v03.md`, com os parafusos de `03_docs/mapa_parafusos_v03.md`.

## Documentos (`03_docs/`)

| Arquivo | Para que serve |
| --- | --- |
| `auditoria_v03.md` | O que foi testado na v0.3, o que passou, o que falta provar com hardware. |
| `montagem_v03.md` | Ordem de montagem, cabos e limites de cada junta. |
| `mapa_parafusos_v03.md` | Parafuso certo de cada encaixe e os totais. |
| `cupom_teste_folgas.md` | Os 9 furos do cupom e o que testar em cada um. |
| `eletronica_lista_compra.md`, `eletronica_auditoria.md` | Compra, ligação, correntes e encaixe na base (escritos na v0.2c; o encaixe foi refeito na v0.3 e passa). |
| `auditoria/` | Scripts e resultados antigos, da v0.2c. |

## Se precisar gerar STL de novo

Edite `02_cad_fonte/cad_v03/params.py` e rode, dentro dessa pasta (`pip install numpy manifold3d trimesh rtree scipy shapely ezdxf`):

```
python auditoria.py -                 # todos os testes
python cargas.py                      # massas (gramas_3p15.json, do fatiador) e torques
python rigidez.py                     # flecha e tensão do braço e do antebraço (pip install pyamg)
python exportar.py ../../01_imprimir  # STL e laser
python exportar_visor.py visor/cena.json
```

## Versões e Git

- `main` tem sempre a versão atual. Cada versão fechada ganha uma **tag** (`v0.2c`, depois `v0.3`...) e uma linha em `CHANGELOG.md`.
- Ao lançar versão nova: gere os STL, substitua os de `01_imprimir/` (o Git guarda os antigos no histórico, então não precisa mais copiar para `99_arquivo/`), atualize o `CHANGELOG.md`, faça o commit e crie a tag.
- **Fora do repositório** (`.gitignore`): malhas de `05_visualizacao_fusion/` (~45 MB, regeráveis), a montagem antiga com mastro em `99_arquivo/`, os `.gcode` (gerados a partir dos `.3mf`) e `__pycache__`.

## Decisões em vigor (resumo)

Tudo em parafuso M3. Ombro com 2 STS3215 lado a lado, sem mola (6 servos no total). Sem mastro de webcam. Garra de 3 pontas com disco espiral, abertura Ø30. Carga útil recomendada: 200 g perto (até ~260 mm do centro), 150 g com o braço esticado, com os 2 servos do ombro dividindo por igual. Cotovelo limitado a −105°.
