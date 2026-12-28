# AWP1921 · Reconstrução parcial / Partial reconstruction

## Português

A candidata recupera a comunicação I²C, o controle da bomba, a interrupção, a verificação periódica, a inicialização e os arquivos em `/proc/driver/micropump`. A estrutura privada e as sequências vieram do ELF original.

Os 35/35 CRCs de importação e as 14/14 etiquetas KCFI verificadas coincidem. A emulação ARM64 executou 1.064 cenários com I²C, GPIO, filas e serviços simulados. Houve 10 diferenças deliberadas de segurança e nenhuma diferença inexplicada nos campos comparados. A falha de alocação foi verificada separadamente.

O original pode acessar um ponteiro nulo após falha de alocação e liberar o GPIO 0 sem adquiri-lo. A candidata evita esses caminhos. Quando a criação do diretório proc falha, a candidata evita remover entradas com pai nulo. A candidata também limpa a referência ao diretório removido. A recuperação periódica merece revisão porque pode cancelar sincronamente o próprio trabalho.

As seções de execução e a maioria das funções em bytes diferem. Logs, concorrência, aceitação pelo kernel e hardware permanecem sem validação. Duas compilações limpas produziram o mesmo SHA-256. Nada foi assinado ou instalado.

## English

The candidate covers I²C transfers, pump control, interrupts, periodic checking, probe and the `/proc/driver/micropump` entries. The private layout and sequences were inferred from the stock ELF.

All 35 import CRCs and 14 checked KCFI tags match. ARM64 emulation ran 1,064 scenarios with mocked I²C, GPIO, workqueues and kernel services. Ten deliberate safety differences were observed and no unexplained differences remained in the compared fields. Allocation failure was checked separately.

Stock can dereference a null pointer after allocation failure and free GPIO 0 without acquiring it. The candidate avoids those paths. If proc directory creation fails, the candidate avoids removing entries with a null parent. It also clears the removed directory pointer. Periodic recovery needs review because it may synchronously cancel its own work.

Runtime sections and most raw function bytes differ. Logs, concurrency, kernel acceptance and hardware remain unverified. Two clean builds produced the same SHA-256. Nothing was signed or installed.

## Evidências / Evidence

[Fontes / Sources](../references/nx809j-awp1921/SOURCE.md) · [Resumo / Summary](../validation/awp1921-trial.json) · [Ghidra](../validation/awp1921-ghidra-review.json) · [Emulação / Emulation](../validation/awp1921-offline-emulation.json) · [CRCs](../validation/awp1921-offline-versions.json) · [KCFI](../validation/awp1921-offline-kcfi.json) · [Funções / Functions](../validation/awp1921-offline-functions.json) · [Runtime](../validation/awp1921-offline-runtime.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/awp1921.ko OUT=/tmp/new-awp-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_awp1921_review.sh
~~~

Use o Clang Android do projeto, Python com pyelftools e Unicorn, e um diretório de saída novo. / Use the project's Android Clang, Python with pyelftools and Unicorn, and a new output directory. The script has no device operations.
