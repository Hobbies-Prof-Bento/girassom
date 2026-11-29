#!/bin/bash
# Gera todos os STL de impressao (ja na orientacao certa para a mesa). Rode com: bash cad/exportar.sh
cd "$(dirname "$0")"
mkdir -p stl
f() { openscad -q -D "parte=\"$1\"" $3 --export-format binstl -o stl/$2.stl girassom.scad && echo "ok $2"; }
export -f f
for p in base tampa giratorio tampa_bateria trava_stepdown trava_usb chassi suporte_esp32 teste_tampa teste_chassi; do f $p $p &
  while [ $(jobs -r | wc -l) -ge 4 ]; do sleep 0.3; done
done
f botao botao_aro
# pecas que dependem da espessura do acrilico (2 ou 3 mm)
f miolo botao_miolo_3mm "-D DISCO_ESP=3"; f miolo botao_miolo_2mm "-D DISCO_ESP=2"
f anel_luz anel_luz_3mm "-D ACR_ESP=3";   f anel_luz anel_luz_2mm "-D ACR_ESP=2"
wait
# contornos 2D direto do modelo, para conferencia com laser/*.dxf
openscad -q -D 'parte="acrilico"' -o ../laser/conferencia_anel_do_modelo.dxf girassom.scad && echo "ok acrilico"
openscad -q -D 'parte="disco"' -o ../laser/conferencia_disco_do_modelo.dxf girassom.scad && echo "ok disco"
