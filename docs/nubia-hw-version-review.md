# nubia_hw_version · Reconstrução parcial / Partial reconstruction

## Português

A candidata foi reconstruída a partir do módulo ARM64 original. As tabelas PCB e RF, a sequência de leitura GPIO, os estados de pinctrl e os atributos sysfs foram recuperados da análise ELF. A emulação detectou uma troca de linhas na tabela PCB, que foi corrigida.

**Resultado parcial.** Coincidem 25/25 CRCs de importação e 4/5 de exportação. O CRC de `nubia_get_rf_band_by_gpio` é `0x40f96b56` no original e `0xaef75204` na candidata. O tipo C original permanece desconhecido. As funções em bytes e as seções de execução ainda divergem.

Passaram 8.545 cenários ARM64 com serviços simulados, incluindo 1.024 combinações de entradas GPIO, 168 cenários de probe/remoção e quatro de inicialização/saída. A comparação cobre resultados e chamadas selecionadas. Logs, concorrência, hardware e aceitação pelo kernel permanecem sem validação. Os metadados selecionados do módulo também coincidem. Duas compilações limpas geraram o mesmo SHA-256 sem assinatura. Nada foi instalado.

## English

The candidate was reconstructed from the stock ARM64 module. ELF analysis recovered the PCB and RF tables, GPIO read sequence, pinctrl states and sysfs attributes. Emulation exposed a swapped pair of PCB table rows, which was corrected.

**Partial result.** All 25 import CRCs and four of five export CRCs match. The RF helper CRC differs and its original C type remains unknown. Raw functions and runtime sections still differ.

The 8,545 ARM64 scenarios passed with mocked services, including 1,024 GPIO input patterns, 168 probe/removal scenarios and four init/exit scenarios. Selected calls and results are compared. Logs, concurrency, hardware and kernel acceptance remain unverified. Selected module metadata also matches. Two clean unsigned builds produced the same SHA-256. Nothing was installed.

[Fontes / Sources](../references/nx809j-nubia-hw-version/SOURCE.md) · [Código / Code](../drivers/nubia_hw_version/) · [Resumo / Summary](../validation/nubia-hw-version-trial.json) · [Emulação / Emulation](../validation/nubia-hw-version-offline-emulation.json) · [CRCs](../validation/nubia-hw-version-offline-versions.json) · [Funções / Functions](../validation/nubia-hw-version-offline-functions.json) · [Seções / Sections](../validation/nubia-hw-version-offline-runtime.json) · [Metadados / Metadata](../validation/nubia-hw-version-offline-metadata.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/nubia_hw_version.ko OUT=/tmp/new-nubia-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_nubia_hw_version_review.sh
~~~

A emulação exige pyelftools e Unicorn. Use uma pasta de saída nova. A candidata não deve ser carregada. / Emulation requires pyelftools and Unicorn. Use a new output directory. Do not load the candidate.
