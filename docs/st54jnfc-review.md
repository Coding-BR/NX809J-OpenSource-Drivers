# st54jnfc · Reconstrução parcial / Partial reconstruction

## Português

A candidata registra o driver I2C e implementa as operações de arquivo, ioctl, interrupção, recuperação, energia, suspensão e atributos sysfs. O layout privado foi inferido do ELF original. A [fonte Google preservada](../references/nx809j-st54jnfc/SOURCE.md) foi usada para adaptar as estatísticas de energia.

A emulação ARM64 comparou 14.808 cenários sem divergências nos serviços simulados. Foram 1.872 de ping, 10.752 de controle e ioctl, 1.008 de leitura e escrita, 576 de energia e suspensão, 120 de sysfs e 480 de inicialização. A inicialização simula o resultado do ping, que foi testado separadamente.

A candidata continua parcial. Os 54 CRCs compartilhados coincidem, mas os conjuntos de importações diferem. Apenas 6 de 26 funções originais tiveram bytes coincidentes na comparação usada. As seções de execução diferem. A versão de kernel embutida, o compilador e os metadados de build também diferem. O ambiente não gerou BTF. O ciclo de remoção, a concorrência e a integração real com o kernel e o hardware seguem sem validação.

A limpeza utiliza GPIOs gerenciados pelo dispositivo e destrói explicitamente a fila de trabalho. Essas diferenças exigem revisão. Nada foi assinado, carregado ou instalado no aparelho.

## English

The candidate registers an I2C driver and implements file operations, ioctls, interrupts, recovery, power handling, suspend and sysfs attributes. The private layout was inferred from the stock ELF. The [preserved Google source](../references/nx809j-st54jnfc/SOURCE.md) was used to adapt power statistics.

ARM64 emulation compared 14,808 scenarios with no differences under mocked services. These cover 1,872 ping, 10,752 control and ioctl, 1,008 read/write, 576 power and suspend, 120 sysfs and 480 probe scenarios. Probe mocks the ping result, which is tested separately.

The candidate remains partial. All 54 shared CRCs match, but the import sets differ. Six of 26 stock functions matched in the raw comparison. Runtime sections differ, as do kernel release, compiler and build metadata. BTF was unavailable. Removal, concurrency and real kernel and hardware integration remain unverified.

Cleanup uses device-managed GPIOs and explicitly destroys the workqueue. These differences require review. Nothing was signed, loaded or installed on the device.

## Evidências / Evidence

[Resumo / Summary](../validation/st54jnfc-trial.json) · [Ping](../validation/st54jnfc-offline-full-ping.json) · [Controle / Control](../validation/st54jnfc-offline-control.json) · [I/O](../validation/st54jnfc-offline-io.json) · [Energia / Power](../validation/st54jnfc-offline-power.json) · [Sysfs](../validation/st54jnfc-offline-sysfs.json) · [Probe](../validation/st54jnfc-offline-probe.json) · [CRCs](../validation/st54jnfc-offline-versions.json) · [Funções / Functions](../validation/st54jnfc-offline-functions.json) · [Runtime](../validation/st54jnfc-offline-runtime.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/st54jnfc.ko OUT=/tmp/new-nfc-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_st54jnfc_review.sh
~~~

Use o Clang Android do projeto e um ambiente Python com pyelftools e Unicorn. `OUT` deve ser novo. Duas compilações limpas produziram o mesmo SHA-256. / Use the project's Android Clang and Python with pyelftools and Unicorn. `OUT` must be new. Two clean builds produced the same SHA-256.


## 2026-12-30 · Ensaio preparado / Trial prepared

Duas compilações idênticas passaram nos 14.808 casos simulados. A candidata assinada e as imagens passaram na pré-verificação local. O original permanece ativo no aparelho. Os CRCs do provedor de log na imagem atual conferem. [Ensaio](st54jnfc-device-trial.md). / The signed candidate passed local preflight. The original remains active and physical NFC is untested.


O [ensaio autorizado](st54jnfc-device-trial.md) confirmou boot, identidade e vínculo I2C. Transações NFC e suspensão permanecem sem teste. / The authorized trial confirmed boot, identity and I2C binding. Physical transactions and suspend remain unverified.
