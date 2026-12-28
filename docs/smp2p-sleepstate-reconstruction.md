# smp2p_sleepstate · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](smp2p-sleepstate-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência binária offline.** As quatro funções e as seções e relocações comparadas coincidem. Os 16 CRCs de importação coincidem com a tabela diagnóstica. A assinatura PKCS#7 local foi verificada. Oito cenários de emulação do notificador compararam atualizações SMEM e gravações no registro sintético.

A fonte pública foi adaptada com as operações observadas no módulo original. A estrutura compartilhada de 32 bytes e os nomes de campos foram inferidos. O contrato com o firmware remoto permanece sem confirmação. A compilação do provedor Linux 6.12.23 reproduziu os 4/4 CRCs SMEM, incluindo `qcom_smem_state_get` com `0x0e5e7e55`. A sondagem anterior, baseada no cabeçalho, reproduzia 3/4 e gerava `0x7240e7f3` para essa função. O [resultado anterior](../validation/smp2p-sleepstate-header-abi-comparison.json) foi preservado. O contrato com o firmware remoto continua sem confirmação independente. O prefixo de release de `vermagic` difere. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-smp2p-sleepstate/SOURCE.md) · [Código](../drivers/smp2p_sleepstate/) · [Auditoria](../validation/smp2p-sleepstate-candidate.json) · [Funções](../validation/smp2p-sleepstate-function-comparison.json) · [Seções](../validation/smp2p-sleepstate-runtime-comparison.json) · [Emulação](../validation/smp2p-sleepstate-notifier-emulation.json) · [CRC dos provedores](../validation/smp2p-sleepstate-abi-comparison.json) · [Verificação offline](../validation/smp2p-sleepstate-offline-verification.json) · [Certificado](../certificates/coding-br-smp2p-sleepstate.pem).

## English

**Offline binary match.** All four functions and the compared sections and relocations match. All 16 import CRCs match the diagnostic table. The existing local PKCS#7 signature was verified. Eight notifier emulation cases compared SMEM updates and writes to a synthetic record.

The public source was adapted with operations observed in the stock module. The 32-byte shared structure and field names are inferred. The remote firmware contract remains unverified. Compiling the Linux 6.12.23 provider reproduced all four SMEM CRCs, including `qcom_smem_state_get` at `0x0e5e7e55`. The earlier header-only probe reproduced 3/4 and generated `0x7240e7f3` for that function. The [earlier result](../validation/smp2p-sleepstate-header-abi-comparison.json) is preserved. The remote firmware contract remains independently unverified. The release prefix of `vermagic` differs. The offline assessment predates the device trial.

[Sources](../references/nx809j-smp2p-sleepstate/SOURCE.md) · [Code](../drivers/smp2p_sleepstate/) · [Audit](../validation/smp2p-sleepstate-candidate.json) · [Functions](../validation/smp2p-sleepstate-function-comparison.json) · [Sections](../validation/smp2p-sleepstate-runtime-comparison.json) · [Emulation](../validation/smp2p-sleepstate-notifier-emulation.json) · [Provider CRCs](../validation/smp2p-sleepstate-abi-comparison.json) · [Offline verification](../validation/smp2p-sleepstate-offline-verification.json) · [Certificate](../certificates/coding-br-smp2p-sleepstate.pem).

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/smp2p_sleepstate.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_smp2p_sleepstate.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The private signing key stays local.
