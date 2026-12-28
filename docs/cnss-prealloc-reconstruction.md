# cnss_prealloc · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](cnss_prealloc-device-trial.md)

## Português

**Aprovado na comparação offline.** 19/19 entradas de versão, 9/9 funções com bytes iguais e 7/7 exportações. As seções normalizadas coincidem. Sete verificações simuladas cobrem a tabela de alocação. A assinatura PKCS#7 foi verificada com o certificado Coding-BR.

O módulo mantém pools de memória usados pelo subsistema CNSS. A fonte OnePlus SM8850 coincide após usar Android Clang 12833971. Os CRCs de importação foram fornecidos pela tabela diagnóstica. O prefixo de release de `vermagic` difere. A aceitação pelo kernel e o funcionamento físico continuam sem teste. Nenhum módulo foi instalado ou carregado.

[Fontes](../references/nx809j-cnss-prealloc/SOURCE.md) · [Código](../drivers/cnss_prealloc/) · [Auditoria](../validation/cnss_prealloc-candidate.json) · [Funções](../validation/cnss_prealloc-function-comparison.json) · [Seções](../validation/cnss_prealloc-runtime-comparison.json) · [Teste](../validation/cnss_prealloc-host-test.txt) · [Certificado](../certificates/coding-br-cnss_prealloc.pem).

## English

**Offline comparison passed.** 19/19 version entries, 9/9 matching function byte sequences and 7/7 exports. Normalized sections match. Seven simulated checks cover the allocation table. The PKCS#7 signature was verified with the Coding-BR certificate.

The module maintains memory pools used by CNSS. OnePlus SM8850 source matches with Android Clang 12833971. Import CRCs were supplied by the diagnostic table. The `vermagic` release prefix differs. Kernel acceptance and physical behavior remain untested. No module was installed or loaded.

[Sources](../references/nx809j-cnss-prealloc/SOURCE.md) · [Code](../drivers/cnss_prealloc/) · [Audit](../validation/cnss_prealloc-candidate.json) · [Functions](../validation/cnss_prealloc-function-comparison.json) · [Sections](../validation/cnss_prealloc-runtime-comparison.json) · [Test](../validation/cnss_prealloc-host-test.txt) · [Certificate](../certificates/coding-br-cnss_prealloc.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/cnss_prealloc.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh cnss_prealloc
~~~
