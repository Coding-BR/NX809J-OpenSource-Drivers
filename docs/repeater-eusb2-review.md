# Repetidor eUSB2 · Reconstrução parcial / Partial reconstruction

## Português

A candidata adapta a fonte Qualcomm ao ELF do NX809J e reconstrói a interface de ajuste por sysfs. Inclui alimentação, inicialização, acesso aos registradores, callbacks, leitura e escrita de parâmetros, inicialização do dispositivo e remoção.

A emulação ARM64 comparou 2.929 cenários sem divergências. Foram 705 de alimentação e registradores, 432 de ajustes, 1.760 de inicialização e 32 de remoção. Os serviços do kernel, os reguladores e os registradores foram simulados.

Os 44 CRCs de importação coincidem. Dois dos três CRCs de exportação coincidem. O CRC de `eusb2_repeater_register_tune_register` permanece divergente. As cinco etiquetas KCFI verificadas coincidem. As seções de execução e a maioria das funções brutas diferem. A versão embutida do kernel e o compilador diferem, e o build não gerou BTF.

A candidata continua parcial. A integração real, a concorrência e o USB físico permanecem sem validação. Nada foi assinado ou instalado.

## English

The candidate adapts Qualcomm source to the NX809J ELF and reconstructs the sysfs tuning interface. It includes power, initialization, register access, callbacks, parameter reads and writes, probe and removal.

ARM64 emulation compared 2,929 scenarios with no differences. These cover 705 power and register, 432 tuning, 1,760 probe and 32 removal scenarios. Kernel services, regulators and registers were mocked.

All 44 import CRCs match. Two of three export CRCs match. The CRC for `eusb2_repeater_register_tune_register` differs. All five checked KCFI tags match. Runtime sections and most raw functions differ. Kernel release and compiler metadata differ, and BTF was unavailable.

The candidate remains partial. Real kernel integration, concurrency and physical USB remain unverified. Nothing was signed or installed.

## Evidências / Evidence

[Fontes / Sources](../references/nx809j-repeater-qti-pmic-eusb2/SOURCE.md) · [Resumo / Summary](../validation/repeater-qti-pmic-eusb2-trial.json) · [Ghidra](../validation/repeater-eusb2-ghidra-review.json) · [Alimentação / Power](../validation/repeater-eusb2-offline-emulation.json) · [Ajustes / Tuning](../validation/repeater-eusb2-offline-tune_emulation.json) · [Probe](../validation/repeater-eusb2-offline-probe_emulation.json) · [Remoção / Removal](../validation/repeater-eusb2-offline-remove_emulation.json) · [CRCs](../validation/repeater-eusb2-offline-versions.json) · [KCFI](../validation/repeater-eusb2-offline-kcfi.json) · [Funções / Functions](../validation/repeater-eusb2-offline-functions.json) · [Runtime](../validation/repeater-eusb2-offline-runtime.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/repeater-qti-pmic-eusb2.ko REPEATER_PROVIDER=/path/repeater.ko \
OUT=/tmp/new-repeater-review TEST_PYTHON=/path/venv/bin/python \
bash tools/build_repeater_eusb2_review.sh
~~~

Use o Clang Android do projeto e Python com pyelftools e Unicorn. `OUT` deve ser novo. / Use the project's Android Clang and Python with pyelftools and Unicorn. Two clean builds produced the same SHA-256.
