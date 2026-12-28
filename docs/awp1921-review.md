# AWP1921 · Reconstrução parcial / Partial reconstruction

## Português

A candidata recupera a comunicação I²C, o controle da bomba, a interrupção, a verificação periódica, a inicialização e os arquivos em `/proc/driver/micropump`. A estrutura privada e as sequências vieram do ELF original.

Os 35/35 CRCs de importação, as 14/14 etiquetas KCFI e os metadados comparados coincidem, incluindo alias e `vermagic`. A emulação ARM64 executou 1.064 cenários com I²C, GPIO, filas e serviços simulados. Houve dez diferenças deliberadas de segurança e nenhuma diferença inexplicada nos campos observados. Outros 85 cenários compararam formatos e argumentos tipados dos diagnósticos selecionados de I²C, controle, interrupção e desligamento.

O original pode acessar um ponteiro nulo após falha de alocação e liberar o GPIO 0 sem adquiri-lo. A candidata evita esses caminhos. Quando a criação do diretório proc falha, a candidata evita remover entradas com pai nulo. A candidata também limpa a referência ao diretório removido. A recuperação periódica merece revisão porque pode cancelar sincronamente o próprio trabalho.

Somente 2/21 funções coincidem em bytes brutos. O runtime normalizado ainda diverge. Os diagnósticos de sondagem e proc, a concorrência, a aceitação pelo kernel e o hardware permanecem sem validação completa. Duas compilações limpas produziram o mesmo SHA-256. Nada foi assinado ou instalado.

## English

The candidate covers I²C transfers, pump control, interrupts, periodic checking, probe and the `/proc/driver/micropump` entries. The private layout and sequences were inferred from the stock ELF.

All 35 import CRCs, 14 checked KCFI tags and compared metadata match, including aliases and `vermagic`. ARM64 emulation ran 1,064 scenarios with mocked I²C, GPIO, workqueues and kernel services. Ten deliberate safety differences were observed and no unexplained differences remained in the compared fields. Another 85 cases compared selected diagnostic formats and typed arguments for I²C, control, IRQ and shutdown.

Stock can dereference a null pointer after allocation failure and free GPIO 0 without acquiring it. The candidate avoids those paths and avoids removing entries with a null proc parent. It also clears the removed directory pointer. Periodic recovery needs review because it may synchronously cancel its own work.

Only 2/21 functions match in raw bytes. Normalized runtime still differs. Probe and proc diagnostics, concurrency, kernel acceptance and hardware remain incompletely validated. Two clean builds produced the same SHA-256. Nothing was signed or installed.

## Evidências / Evidence

[Fontes / Sources](../references/nx809j-awp1921/SOURCE.md) · [Resumo / Summary](../validation/awp1921-offline-review.json) · [Ghidra](../validation/awp1921-ghidra-review.json) · [Emulação / Emulation](../validation/awp1921-review-emulation.json) · [Diagnósticos / Diagnostics](../validation/awp1921-review-logs.json) · [CRCs](../validation/awp1921-review-versions.json) · [KCFI](../validation/awp1921-review-kcfi.json) · [Funções / Functions](../validation/awp1921-review-functions.json) · [Runtime](../validation/awp1921-review-runtime.json) · [Metadados / Metadata](../validation/awp1921-review-metadata.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/awp1921.ko OUT=/tmp/new-awp-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_awp1921_review.sh
~~~

Use o Clang Android do projeto, Python com pyelftools e Unicorn, e um diretório de saída novo. / Use the project's Android Clang, Python with pyelftools and Unicorn, and a new output directory. The script has no device operations.
