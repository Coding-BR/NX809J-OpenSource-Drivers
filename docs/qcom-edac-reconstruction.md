# qcom_edac · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Candidato offline com revisão de ABI pendente.** Seis de sete funções coincidem byte a byte. A diferença em `llcc_ecc_irq_handler` envolve a posição de uma gravação na pilha e os deslocamentos de código e relocações correspondentes. Seis cenários em emulação compararam leituras, registros de eventos e retorno com chamadas do kernel simuladas. Os 17 CRCs de importação coincidem com a tabela diagnóstica e a assinatura PKCS#7 local foi verificada.

O candidato lê a contagem de bancos no deslocamento `0x64` observado no módulo original. A estrutura real do provedor LLCC ainda precisa ser confirmada. A emulação usa memória sintética e não demonstra funcionamento no kernel ou no hardware. O prefixo de release de `vermagic` difere. Nada foi instalado ou carregado.

[Fontes e alterações](../references/linux-qcom-edac/SOURCE.md) · [Código](../drivers/qcom_edac/) · [Auditoria](../validation/qcom-edac-candidate.json) · [Funções](../validation/qcom-edac-function-comparison.json) · [Seções](../validation/qcom-edac-runtime-comparison.json) · [Emulação](../validation/qcom-edac-irq-emulation.json) · [Certificado](../certificates/coding-br-qcom-edac.pem).

## English

**Offline candidate with ABI review pending.** Six of seven functions match byte for byte. The difference in `llcc_ecc_irq_handler` involves the position of a stack store and the corresponding code and relocation offsets. Six emulated scenarios compared reads, event logs and return values with mocked kernel calls. All 17 import CRCs match the diagnostic table and the local PKCS#7 signature was verified.

The candidate reads the bank count at offset `0x64` observed in the stock module. The actual LLCC provider structure remains unverified. Emulation uses synthetic memory and does not establish kernel or hardware behavior. The release prefix of `vermagic` differs. Nothing was installed or loaded.

[Sources and changes](../references/linux-qcom-edac/SOURCE.md) · [Code](../drivers/qcom_edac/) · [Audit](../validation/qcom-edac-candidate.json) · [Functions](../validation/qcom-edac-function-comparison.json) · [Sections](../validation/qcom-edac-runtime-comparison.json) · [Emulation](../validation/qcom-edac-irq-emulation.json) · [Certificate](../certificates/coding-br-qcom-edac.pem).

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_edac.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qcom_edac.sh
~~~

Use Android Clang 12833971 in `PATH` and a Python environment with pyelftools and Unicorn. The private signing key stays local.
