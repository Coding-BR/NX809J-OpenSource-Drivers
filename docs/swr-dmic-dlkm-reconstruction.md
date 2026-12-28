# swr_dmic_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](swr-dmic-dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A interface de microfone digital SoundWire apresentou 43/43 entradas de versão, 15/15 funções com bytes iguais e 0/0 exportações. As seções e relocações selecionadas coincidem após normalização. Foram aprovadas 5 verificações simuladas dos controles. O mapa normaliza símbolos gerados pelo compilador.

A fonte do fornecedor recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e a operação no hardware permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/coding-br-swr-dmic/SOURCE.md) · [Código](../drivers/swr_dmic_dlkm/) · [Auditoria](../validation/swr-dmic-dlkm-candidate.json) · [Funções](../validation/swr-dmic-dlkm-function-comparison.json) · [Seções](../validation/swr-dmic-dlkm-runtime-comparison.json) · [Teste](../validation/swr-dmic-dlkm-host-test.txt) · [Certificado](../certificates/coding-br-swr-dmic-dlkm.pem).

## English

**Offline candidate.** The SoundWire digital microphone interface matched 43/43 version entries, 15/15 function byte sequences and 0/0 exports. Selected sections and relocations match after normalization. The host test passed 5 simulated control checks. The map normalizes compiler-generated symbols.

Vendor source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and hardware behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/coding-br-swr-dmic/SOURCE.md) · [Code](../drivers/swr_dmic_dlkm/) · [Audit](../validation/swr-dmic-dlkm-candidate.json) · [Functions](../validation/swr-dmic-dlkm-function-comparison.json) · [Sections](../validation/swr-dmic-dlkm-runtime-comparison.json) · [Test](../validation/swr-dmic-dlkm-host-test.txt) · [Certificate](../certificates/coding-br-swr-dmic-dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/swr_dmic_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh swr_dmic_dlkm
~~~
