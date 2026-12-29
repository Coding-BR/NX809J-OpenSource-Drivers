# QSEECom e DMA · Reconstrução / Reconstruction

## Português

As candidatas `qseecom_proxy` e `msm_dma_iommu_mapping` passaram na comparação offline. As funções nomeadas coincidem em bytes brutos, as seções e relocações normalizadas coincidem e os CRCs conferem.

| Módulo | Funções | Importações | Exportações | Evidências |
|---|---:|---:|---:|---|
| `qseecom_proxy` | 5/5 | 3/3 | 5/5 | [Resumo](../validation/boot-qseecom_proxy-candidate.json) · [Seções](../validation/boot-qseecom_proxy-runtime.json) |
| `msm_dma_iommu_mapping` | 6/6 | 28/28 | 4/4 | [Resumo](../validation/boot-msm_dma_iommu_mapping-candidate.json) · [Seções](../validation/boot-msm_dma_iommu_mapping-runtime.json) |

As fontes vêm da LineageOS SM8850. Os CRCs de importação foram reproduzidos de objetos do kernel, incluindo a árvore rubro-negra e as listas scatter-gather para o módulo DMA. Os manifestos registram os hashes e os provedores.

As candidatas estão sem assinatura e sem BTF por falta de `vmlinux`. A comunicação com o ambiente seguro, o DMA físico e a aceitação pelo kernel permanecem sem teste. Nada foi instalado ou carregado no aparelho.

## English

The `qseecom_proxy` and `msm_dma_iommu_mapping` candidates passed offline comparison. Named functions match in raw bytes, normalized sections and relocations match, and CRCs match.

| Module | Functions | Imports | Exports |
|---|---:|---:|---:|
| `qseecom_proxy` | 5/5 | 3/3 | 5/5 |
| `msm_dma_iommu_mapping` | 6/6 | 28/28 | 4/4 |

The sources come from LineageOS SM8850. Import CRCs were reproduced from kernel objects, including red-black trees and scatter-gather lists for the DMA module. The manifests record hashes and providers.

Both candidates are unsigned and lack BTF because `vmlinux` was unavailable. Secure-environment communication, physical DMA and kernel acceptance remain untested. Nothing was installed or loaded on the device.

## Fontes / Sources

[qseecom_proxy](../references/nx809j-boot-candidates/qseecom_proxy.json) · [msm_dma_iommu_mapping](../references/nx809j-boot-candidates/msm_dma_iommu_mapping.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
VENDOR_BOOT=/path/full_vendor_boot BOOT_MANIFEST=/path/FULL_VENDOR_BOOT_MANIFEST.json \
OUT=/path/new-dma-build TEST_PYTHON=/path/venv/bin/python \
bash tools/build_boot_candidate.sh msm_dma_iommu_mapping
~~~

Use `qseecom_proxy` para a outra candidata. Use uma saída nova sem espaços ou parênteses, Clang Android r536225, kmod e Python com pyelftools. / Use `qseecom_proxy` for the other candidate. Use a new output directory without spaces or parentheses, Android Clang r536225, kmod and Python with pyelftools.
