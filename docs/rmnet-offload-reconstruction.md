# rmnet_offload · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](rmnet_offload-device-trial.md)

## Português

**Candidato offline.** A fonte OnePlus SM8850 reproduziu 33/33 CRCs, 38/38 funções e 0/0 exportações. As seções e relocações comparadas coincidem.

12 verificações simuladas de protocolo. Seleção do protocolo conforme o modo do mecanismo. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica e o prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento no aparelho permanecem sem teste. Nada foi instalado ou carregado.

[Fontes](../references/oneplus-sm8850-rmnet-offload/SOURCE.md) · [Código](../drivers/rmnet_offload/) · [Auditoria](../validation/rmnet_offload-candidate.json) · [Funções](../validation/rmnet_offload-function-comparison.json) · [Seções](../validation/rmnet_offload-runtime-comparison.json) · [Teste](../validation/rmnet_offload-host-test.txt) · [Certificado](../certificates/coding-br-rmnet_offload.pem).

## English

**Offline candidate.** OnePlus SM8850 source reproduced 33/33 CRCs, 38/38 functions and 0/0 exports. Compared sections and relocations match.

12 simulated protocol checks. Protocol selection according to engine mode. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table and the vermagic release prefix differs. Kernel acceptance and device behavior remain untested. Nothing was installed or loaded.

[Sources](../references/oneplus-sm8850-rmnet-offload/SOURCE.md) · [Code](../drivers/rmnet_offload/) · [Audit](../validation/rmnet_offload-candidate.json) · [Functions](../validation/rmnet_offload-function-comparison.json) · [Sections](../validation/rmnet_offload-runtime-comparison.json) · [Test](../validation/rmnet_offload-host-test.txt) · [Certificate](../certificates/coding-br-rmnet_offload.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/rmnet_offload.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh rmnet_offload
~~~
