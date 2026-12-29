# qcom_ipc_logging · Reconstrução / Reconstruction

## Português

A comparação mais recente gera os dois CRCs de minidump a partir da fonte do provedor parcial. A cadeia permanece sem teste no aparelho. [Novo relatório](qualcomm-partial-providers.md) · [Manifesto](../references/nx809j-boot-candidates/qcom_ipc_logging.json).

**Candidata validada offline.** A compilação ARM64 reproduziu os bytes das 31 funções nomeadas, os 49 CRCs de importação e os 20 CRCs de exportação do módulo original. As seções e relocações comparadas coincidiram após normalização. Os campos `depends`, `vermagic` e `license` coincidem.

O código usa [ipc_logging.c da OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2) e o objeto de depuração e cabeçalhos da [árvore LineageOS SM8850](https://github.com/LineageOS/android_kernel_qcom_sm8850/tree/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4). O código OnePlus preserva a conversão de endereço observada no original. A configuração de 16 buffers de minidump foi inferida da comparação de limite em `register_minidump` e do código público.

Dos 49 CRCs importados, 47 foram reproduzidos de objetos compilados do kernel. Os outros dois coincidem tanto com os exports originais de `minidump` quanto com uma sondagem de tipos compilada a partir do cabeçalho LineageOS. A sondagem usa corpos vazios apenas para gerar informações de tipo e nunca é ligada como provedor. A implementação completa de minidump permanece sem validação. O [registro por símbolo](../validation/qcom-ipc-logging-import-providers.json) identifica a origem. O [relatório de funções](../validation/qcom-ipc-logging-functions.json) e as [seções](../validation/qcom-ipc-logging-runtime.json) preservam a comparação.

A candidata está sem assinatura. O BTF foi omitido por falta de `vmlinux`. A aceitação pelo kernel, o comportamento em execução e a integração com o hardware permanecem sem teste. Nenhum módulo foi instalado ou carregado no aparelho.

## English

The latest comparison generates both minidump CRCs from the partial provider source. The dependency chain remains untested on hardware. [Updated report](qualcomm-partial-providers.md).

**Offline-verified candidate.** The ARM64 build reproduced the bytes of all 31 named functions, 49 import CRCs and 20 export CRCs of the original module. Compared sections and relocations matched after normalization. The `depends`, `vermagic` and `license` fields match.

The source combines [OnePlus SM8850 ipc_logging.c](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2) with the debug object and headers from the [LineageOS SM8850 tree](https://github.com/LineageOS/android_kernel_qcom_sm8850/tree/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4). The OnePlus code preserves the address conversion observed in stock. The 16-buffer minidump setting was inferred from the limit comparison in `register_minidump` and the public source.

Of the 49 import CRCs, 47 were reproduced from source-built kernel objects. The other two match both the original `minidump` exports and a compiled type probe using the LineageOS header. The probe uses placeholder bodies solely to emit type information and is never linked as a provider. The full minidump implementation remains unverified. The [per-symbol record](../validation/qcom-ipc-logging-import-providers.json) identifies their origins. The [function report](../validation/qcom-ipc-logging-functions.json) and [sections](../validation/qcom-ipc-logging-runtime.json) preserve the comparison.

The candidate is unsigned. BTF was omitted because `vmlinux` was unavailable. Kernel acceptance, runtime behavior and hardware integration remain untested. No module was installed or loaded on the device.

## Evidências / Evidence

[Código](../drivers/qcom_ipc_logging/) · [Fontes e hashes](../references/nx809j-sm8850-vendor-providers/sources.json) · [Provedores de kernel](../references/nx809j-ipc-kernel-providers/sources.json) · [Resumo](../validation/qcom-ipc-logging-candidate.json) · [Revisão REA](../validation/qcom-ipc-logging-rea-review.json)

## Reproduzir / Reproduce

Use uma árvore ARM64 preparada, Clang Android r536225, kmod e Python com pyelftools. O diretório de saída deve ser novo e sem espaços ou parênteses. / Use a prepared ARM64 tree, Android Clang r536225, kmod and Python with pyelftools. Use a new output directory without spaces or parentheses.

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
VENDOR_BOOT=/path/full_vendor_boot BOOT_MANIFEST=/path/FULL_VENDOR_BOOT_MANIFEST.json \
OUT=/path/new-ipc-build TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qcom_ipc_logging.sh
~~~

O script usa os relatórios de CRC versionados para preparar a ligação. / The script uses the versioned CRC reports for linking.

[Sondagem de tipos / Type probe](../tools/probes/minidump_type_probe.c) · [CRCs gerados / Generated CRCs](../validation/qcom-ipc-logging-minidump-type-versions.txt).
