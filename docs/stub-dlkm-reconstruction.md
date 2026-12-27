# stub_dlkm · Reconstrução / Reconstruction

> **Atualização / Update** [Ensaio no NX809J / NX809J trial](stub-dlkm-device-trial.md) confirmou boot, identidade e registros ALSA. A reprodução e a captura físicas permanecem sem teste. / Physical playback and capture remain untested.

> **Atualização / Update** [Imagens e pré-verificação / Images and preflight](stub-dlkm-image-preflight.md) preparados localmente. / Prepared locally. O original continua ativo. / The original remains live.

[Português](#português) · [English](#english)

## Português

**Candidato offline.** A comparação encontrou 5/5 entradas de versão e 4/4 funções com bytes iguais. As seções e relocações selecionadas coincidem. O módulo original não possui exportações. Os testes simulados cobrem o retorno do registro do componente.

A fonte pública SM8850 recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento físico permanecem sem teste. Na etapa offline, nada foi instalado ou carregado no smartphone.

[Fontes](../references/nx809j-codec-source-review/SOURCE.md) · [Código](../drivers/stub_dlkm/) · [Auditoria](../validation/stub_dlkm-candidate.json) · [Funções](../validation/stub_dlkm-function-comparison.json) · [Seções](../validation/stub_dlkm-runtime-comparison.json) · [Teste](../validation/stub_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-stub_dlkm.pem).

## English

**Offline candidate.** Comparison found 5/5 version entries and 4/4 matching function byte sequences. Selected sections and relocations match. The original module has no exports. Simulated tests cover component registration return values.

Public SM8850 source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. Nothing was installed or loaded during the offline stage.

[Sources](../references/nx809j-codec-source-review/SOURCE.md) · [Code](../drivers/stub_dlkm/) · [Audit](../validation/stub_dlkm-candidate.json) · [Functions](../validation/stub_dlkm-function-comparison.json) · [Sections](../validation/stub_dlkm-runtime-comparison.json) · [Test](../validation/stub_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-stub_dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/stub_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh stub_dlkm
~~~
