# Revisão OnePlus / OnePlus source review

## Português

A árvore pública OnePlus SM8850 foi consultada no commit `d56830f69fa7cdda22716d65c8a7c89848938cf2`. [Fontes](sources.json) registra os arquivos, licenças e hashes. As cópias originais estão preservadas nesta pasta.

Os ensaios locais continuam divergentes. A bateria coincidiu em 10/127 funções e 66/85 CRCs importados. O vínculo exploratório deixou `kernel_power_off` sem resolução. O `qcom_q6v5` coincidiu em 9/22 funções e 37/47 CRCs. O I3C coincidiu em 17/74 funções e 130/134 CRCs. O repetidor eUSB2 coincidiu em 6/19 funções e 24/44 CRCs. A comparação de execução divergiu nos quatro. As diferenças da adaptação Q6V5 estão no [patch](q6v5-adaptation.patch), que desativa inclusões e recursos específicos da OnePlus.

## English

The public OnePlus SM8850 tree was reviewed at commit `d56830f69fa7cdda22716d65c8a7c89848938cf2`. [Sources](sources.json) records files, licenses and hashes. Original copies are preserved here.

The local trials still differ. Battery matched 10/127 functions and 66/85 import CRCs. Exploratory linking left `kernel_power_off` unresolved. `qcom_q6v5` matched 9/22 functions and 37/47 CRCs. I3C matched 17/74 functions and 130/134 CRCs. The eUSB2 repeater matched 6/19 functions and 24/44 CRCs. Runtime comparisons differed for all four. The [Q6V5 patch](q6v5-adaptation.patch) removes the OnePlus-only include and disables the associated feature.

[Trial summary](trial-summary.json) · [Realme source review](../nx809j-realme-source-review/SOURCE.md)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK_DIR=/path/stock-modules OUT=/tmp/oneplus-review TEST_PYTHON=python3 \
bash tools/build_oneplus_source_review.sh
~~~

Use uma pasta nova sem espaços ou parênteses. Os módulos são exploratórios e nunca devem ser carregados. / Use a new directory without spaces or parentheses. Never load the exploratory modules.
