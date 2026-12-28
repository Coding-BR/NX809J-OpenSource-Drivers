# st54jnfc · Revisão isolada de ping / Scoped ping review

Registro histórico. A [candidata posterior](st54jnfc-review.md) inclui outros caminhos simulados. / Historical record. The later candidate covers additional simulated paths.

## Português

Foi reconstruída a rotina `st21nfc_ping`, com uma estrutura diagnóstica que representa os campos acessados por ela. O objeto gerado não registra um driver I2C. Ele não representa o módulo completo e não deve ser instalado.

A emulação ARM64 comparou 1.872 cenários de respostas I2C, GPIO, esperas e falhas. Os valores de retorno, o buffer e os eventos observados coincidiram. Duas compilações limpas produziram o mesmo SHA-256. A condição de sucesso foi conferida nas instruções ARM64 após uma divergência com o pseudocódigo do descompilador.

O registro I2C, a interface com `st54jese`, os comandos ioctl, as interrupções, a leitura e escrita e a energia ainda precisam de reconstrução e validação. Os serviços foram simulados. Nada foi assinado ou instalado.

## English

The `st21nfc_ping` routine was reconstructed with a diagnostic structure containing the fields it accesses. The resulting object does not register an I2C driver. It is not a complete module and must not be installed.

ARM64 emulation compared 1,872 scenarios of I2C responses, GPIO, delays and failures. Return values, buffers and observed events matched. The success condition was checked against ARM64 instructions after a discrepancy with decompiler pseudocode.

I2C registration, the `st54jese` interface, ioctls, interrupts, read/write and power paths still require reconstruction and validation. Services were mocked. Nothing was signed or installed.

## Evidências / Evidence

[Source record](../references/nx809j-st54jnfc/SOURCE.md) · [Diagnostic code](../drivers/st54jnfc/) · [Emulation](../validation/st54jnfc-offline-ping.json) · [Summary](../validation/st54jnfc-ping-candidate.json) · [Ghidra](../validation/st54jnfc-ghidra-review.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/st54jnfc.ko OUT=/tmp/new-nfc-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_st54jnfc_ping_review.sh
~~~

Use o ambiente Clang Android do projeto. A emulação exige pyelftools e Unicorn. `OUT` deve ser novo. / Use the project's Android Clang environment. Emulation requires pyelftools and Unicorn. `OUT` must be new.
