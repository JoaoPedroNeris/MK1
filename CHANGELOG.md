# Histórico de versões

Cada versão fechada vira uma tag no Git (`v0.2c`, `v0.3`, ...). Para baixar exatamente os arquivos de uma versão: aba **Releases/Tags** no GitHub, ou `git checkout v0.2c`.

## v0.3b (22/12/2026)
- Alívio: braço, antebraço e garra em treliça, garfos, carcaça, placa-guia e disco vazados, bolso do servo mais fino longe dos insertos. O peso que se move caiu de 614 para 526 g (as peças impressas, de 389 para 301 g).
- Perfil novo: 3 perímetros e 15% (era 4 e 25%).
- Carga recomendada: 200 g até ~260 mm do centro (era 150), 150 g esticado (era 100).
- Os 2 frisos laranja do topo saíram (viraram treliça); os STL estão em `99_arquivo/v0.3/`.
- **Não mudaram:** `teste_bolso`, `teste_garfo`, base, torre, tampas de servo, anéis, presilhas, mordentes, pontas, parafusos e laser. A `placa_guia` antiga, se já impressa, ainda serve.
- `cargas.py` usa as gramas do fatiador; `rigidez.py` calcula flecha e tensão.

## v0.3 (22/12/2026)
- Visual novo: base facetada e inclinada com placa "MK I", tampa e placa pretas, mostrador de giro gravado, anéis laranja nas juntas, escoras no braço, laterais e frisos laranja.
- Servo com as medidas da ficha oficial do STS3215-C018. Corrige garfos, conectores do ombro, da base e da garra, parafusos do giro e do disco espiral. **Não imprimir mais a v0.2c.** Lista completa em `03_docs/auditoria_v03.md`.
- Mecanismo da garra, 6 servos, M3 e elos de 160 e 150 mm não mudaram. `placa_guia`, `mordente_*` e `ponta_TPU_*` são os mesmos arquivos.
- CAD novo em `02_cad_fonte/cad_v03/`, com auditoria, exportação e visor 3D. A v0.2c completa foi para `99_arquivo/v0.2c/`, inclusive os lotes.
- `configurar_servos.py`: o comando `id` dava erro depois de trocar o ID e deixava a EEPROM destravada. Corrigido.
- Recomendação de carga: 150 g até ~260 mm do centro, 100 g esticado.

## Depois da v0.2c (18/11/2026, ainda sem tag)
- 19/11: janela USB do painel traseiro da `base_shell` aumentada de y 40–62, z 19–33 para **y 42–66, z 8–34** (o plugue USB-B do Arduino não passava). Lote 4 atualizado só com a malha nova da base (mesma posição e configurações); o G-code precisa ser exportado de novo no PrusaSlicer. Antigos em `99_arquivo/janela_usb_19nov/`.
- 19/11: `06_software/` com `configurar_servos.py` (IDs, proteções, centro, offset do ombro B) e o sketch `mk1_energia.ino` (relé, e-stop, PARAR). Ainda não testados com hardware.
- 19/11: eletrônica definida e auditada: `03_docs/eletronica_lista_compra.md`, `03_docs/eletronica_auditoria.md`, `03_docs/auditoria/eletronica_encaixe.py`.
- `servo_cap` x4 (eram 4 bolsos e só 3 tampas): `servo_cap_x4.stl`, `assembly.py` com 4; lote 4 refatiado (3 tampas + base + 7 presilhas, 19 h 06, 283 g).
- Corte a laser da v0.2 (tampa laranja e placa preta, SVG + DXF) em `01_imprimir/05_laser_acrilico/`, gerado por `02_cad_fonte/cad/exportar_laser.py`.
- Mapa de parafusos e lista de compra de fixadores em `03_docs/mapa_parafusos_v02c.md`: frente da `servo_cap` M3×10, presilhas da torre/punho M3×12 (não M3×10), tampas de baixo M3×14.

## v0.2c (18/11/2026)
- Primeira versão no GitHub.
- Ombro duplo (2× STS3215, sem mola), 6 servos no total; tudo em parafuso M3; sem mastro de webcam.
- Garra de 3 pontas com disco espiral, abertura Ø30; `garra_base` com furo do horn de 6,5 mm e inserto da presilha do punho.
- Paredes dos insertos corrigidas (todas ≥ 2,7 mm); `servo_cap` v0.2d (frisos até POCKET_Z + 1,5).
- Passa-cabos com laço à mostra e 7 presilhas M3; cotovelo limitado a −105°.
- Lotes de impressão para Prusa MK3S+ em PETG (`01_imprimir/lotes/`, só os .3mf; o G-code sai do fatiador).
- Pendente: arquivo de corte a laser (placa e tampa da base) da v0.2.
