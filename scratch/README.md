# Scratch

O primeiro teclado impresso desta série, feito para treinar a solda handwired com fio magnético. Funciona nas duas
metades desde 2026-12-02, com o keymap `mvac`. Fica aqui como registro: **não é o modelo a fabricar**, que é o V3 MX
(`../printed-wired`).

## Modelo 3D

Cases, tampas e assemblies como estavam em 2026-11-25, e os STL que foram impressos (`stl`). Imagens em
`../previews/scratch`. Os nomes dos arquivos continuam os da época (`mvac-traveler-v3-printed-wired-...`), porque os
assemblies são vinculados por nome e caminho relativo. O gerador dessa época é o `../ref/gerador/gen_scratch.py`.

| Medida | Scratch | V3 MX | Por que mudou |
| --- | --- | --- | --- |
| Recorte dos switches | 14,0 mm | 13,9 mm | Switches frouxos |
| Largura do alojamento do Arduino | 18,8 mm | 19,0 mm | Apertado |
| Fundura do alojamento | 0,3 mm | 1,5 mm | Raso |
| Acabamento do USB-C | moldura de 7,6 mm na tampa | rasgo na case | Ruim de imprimir e frágil |
| Escareado dos parafusos | 6,4 mm | 7,4 mm | Cabeça um pouco para fora |
| Volume da case | 72094,89 mm³ | 72805,78 mm³ | |
| Volume da tampa | 59872,23 mm³ | 58683,82 mm³ | |

## Eletrônica

* **Arduino da esquerda:** perdeu ilhas e trilhas numa dessolda. O chip está inteiro (o autoteste interno passa nos 18
  pinos), mas os furos 3 a 8 não chegam nele. Os 12 que sobraram são exatamente os 11 da matriz mais o dado.
* **Arduino da direita:** só o pino 3 estava ruim.
* Por isso a pinagem é fora de ordem. Ela e o firmware (`scratch`) estão em `../firmware/README.md`.
* A C1 foi para o pino 10 porque o fio ficou curto para o A3, e a L5 ficou com o A3.
