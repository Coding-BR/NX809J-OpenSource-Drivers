# Revisão Realme / Realme source review

## Português

A busca consultou a árvore pública Realme no commit `c541ad761d9881c3f17b0e66ff404b74aaa4dd1e`. [Fontes usadas e consultadas](sources.json) registra endereço, licença, hash e caminho local. A busca por nomes de arquivos está em [tree-name-matches.json](tree-name-matches.json). Nomes iguais servem apenas como pistas.

O QRTR Gunyah tem relatório próprio. A tentativa de `msm_show_resume_irq` coincidiu em 6/20 funções. O original contém funções adicionais de fornecedores. A tentativa de `qti_battery_charger` coincidiu em 9/127 funções e 65/85 importações coincidentes, com quatro importações extras. O vínculo exploratório deixou `kernel_power_off` sem resolução. O binário dessa tentativa não é candidato para instalação. A base `pm8941-pwrkey` foi consultada e não contém a política de pressão longa da candidata anterior. A definição pública de `qrtr_node` também foi consultada na sondagem de tipos e não resolveu os CRCs dos endpoints.

Os ajustes de compilação estão nos patches [IRQ](irq-trial.patch) e [bateria](battery-trial.patch). [Resumo dos ensaios](trial-summary.json). Nenhum ensaio acessou o smartphone.

## English

The public Realme tree was reviewed at commit `c541ad761d9881c3f17b0e66ff404b74aaa4dd1e`. [Sources used and reviewed](sources.json) records URLs, licenses, hashes and local paths. [Filename matches](tree-name-matches.json) are research leads only.

The QRTR Gunyah candidate has its own report. The `msm_show_resume_irq` trial matched 6/20 functions. The stock module contains additional vendor functions. The `qti_battery_charger` trial matched 9/127 functions and 65/85 stock imports matched, with four extra imports. Exploratory linking left `kernel_power_off` unresolved. That binary is unsuitable for installation. The `pm8941-pwrkey` source was reviewed and lacks the previous candidate's vendor long-press policy. The public `qrtr_node` definition was also examined in the type probe and did not resolve the endpoint CRCs.

The compilation changes are recorded in the [IRQ](irq-trial.patch) and [battery](battery-trial.patch) patches. [Trial summary](trial-summary.json). No trial accessed the smartphone.

[QRTR Gunyah](../../docs/qrtr-gunyah-reconstruction.md) · [Power key](../../docs/pm8941-pwrkey-reconstruction.md)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK_DIR=/path/stock-modules OUT=/tmp/realme-review TEST_PYTHON=python3 \
bash tools/build_realme_source_review.sh
~~~

Use uma pasta nova sem espaços ou parênteses. Nunca carregue os módulos exploratórios. / Use a new directory without spaces or parentheses. Never load the exploratory modules.
