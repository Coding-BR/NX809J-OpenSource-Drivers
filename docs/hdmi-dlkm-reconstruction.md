# hdmi_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](hdmi-dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A interface de áudio HDMI apresentou 24/24 entradas de versão, 16/16 funções com bytes iguais e 0/0 exportações. As seções e relocações selecionadas coincidem após normalização. Foram aprovadas 2 verificações simuladas de metadados dos controles. O comparador verifica também os 8 bytes finais sem nome de .rodata.

A fonte do fornecedor recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e a operação no hardware permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/coding-br-hdmi/SOURCE.md) · [Código](../drivers/hdmi_dlkm/) · [Auditoria](../validation/hdmi-dlkm-candidate.json) · [Funções](../validation/hdmi-dlkm-function-comparison.json) · [Seções](../validation/hdmi-dlkm-runtime-comparison.json) · [Teste](../validation/hdmi-dlkm-host-test.txt) · [Certificado](../certificates/coding-br-hdmi-dlkm.pem).

## English

**Offline candidate.** The HDMI audio interface matched 24/24 version entries, 16/16 function byte sequences and 0/0 exports. Selected sections and relocations match after normalization. The host test passed 2 simulated control metadata checks. The comparator also checks the 8 unnamed trailing .rodata bytes.

Vendor source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and hardware behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/coding-br-hdmi/SOURCE.md) · [Code](../drivers/hdmi_dlkm/) · [Audit](../validation/hdmi-dlkm-candidate.json) · [Functions](../validation/hdmi-dlkm-function-comparison.json) · [Sections](../validation/hdmi-dlkm-runtime-comparison.json) · [Test](../validation/hdmi-dlkm-host-test.txt) · [Certificate](../certificates/coding-br-hdmi-dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/hdmi_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh hdmi_dlkm
~~~
