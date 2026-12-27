# Revisão Kbuild · Kbuild review

[Manifesto / Manifest](sources.json) · [Índice / Indexer](../../tools/index_kbuild_candidates.py)

O índice encontra alvos C diretos em Makefile e Kbuild por nome de módulo. Ele não resolve todas as expressões de Kbuild ou composições. A revisão registrou 15 fontes, com hashes locais e públicos, e comparou builds exploratórios com os módulos originais. As fontes usadas nos três candidatos estão documentadas em seus próprios arquivos SOURCE.md. As demais foram apenas revisadas.

The index finds direct C targets in Makefile and Kbuild by module name. It does not resolve every Kbuild expression or composite. The review recorded 15 sources with local and public hashes and compared exploratory builds against original modules. Sources used for the three candidates have their own SOURCE.md files. The others were reviewed only.

The retry enabled the relevant module configuration and supplied diagnostic exports from original modules. The resulting CRC table is not proof of target-kernel acceptance. No device was accessed.
