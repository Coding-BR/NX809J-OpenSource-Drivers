# OnePlus QCACLD3 137C · fonte / source

## Português

Fonte pública [OnePlus SM8850, revisão c368834](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/c36883418ca9ecd2c1e6e4a917ee319e3adaa6be/vendor/qcom/opensource/wlan/qcacld-3.0), fixada no [manifesto](manifest.json). A árvore declara WLAN release `5.2.1.137C`, a mesma versão interna observada no módulo stock do NX809J. As árvores de dependência e seis alterações locais estão registradas no manifesto e em [compatibility.patch](compatibility.patch).

A compilação limpa mais recente usou Android Clang build `12833971 (r536225)`, `CHIP_NAME=peach_v2` e gerou `qca_cld3_peach_v2.ko`, SHA-256 `5d68781d8ae4d32722d789f06798b385af3d91ee5c16265492f223405d930900`. Os 595 CRCs de importação e os metadados coincidem com o stock; diferenças de código mantêm o estado parcial. A comparação isolada dos defines SMMU/IOMMU apoia o perfil inferido, sem confirmar o comando ZTE.

O artefato anterior `84c3e005…e3571` teve uma pontuação maior no comparador de relocações, mas uma compilação limpa com as fontes registradas e a versão exata do Clang não reproduziu essa pontuação. Ele fica preservado no manifesto como referência anterior, não como build canônico. Nenhum candidato foi instalado ou testado em Wi-Fi real.

Os arquivos C preservam o aviso permissivo ISC do fornecedor. O Kbuild não contém aviso de licença próprio; consulte os termos do repositório de origem.

## English

Public [OnePlus SM8850 source at revision c368834](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/c36883418ca9ecd2c1e6e4a917ee319e3adaa6be/vendor/qcom/opensource/wlan/qcacld-3.0), pinned in the [manifest](manifest.json). The tree declares WLAN release `5.2.1.137C`, the same internal release observed in the NX809J stock module. Dependency trees and six local changes are recorded in the manifest and [compatibility.patch](compatibility.patch).

The latest clean build used Android Clang build `12833971 (r536225)` and `CHIP_NAME=peach_v2`, producing `qca_cld3_peach_v2.ko`, SHA-256 `5d68781d8ae4d32722d789f06798b385af3d91ee5c16265492f223405d930900`. All 595 import CRCs and module metadata match stock; code differences keep the status partial. The isolated SMMU/IOMMU probe supports the inferred profile without confirming the ZTE command.

The earlier artifact `84c3e005…e3571` scored higher in the relocation comparator, but a clean build from the recorded source and exact Clang version did not reproduce that score. It remains in the manifest as a prior reference, not the canonical build. No candidate was installed or tested with real Wi-Fi.

C files retain the vendor's permissive ISC notice. Kbuild has no in-file license notice; consult the upstream repository terms.

Os arquivos consultados sem alterações, seus caminhos locais, revisões, licenças e hashes constam em `reviewed_files` no manifesto. A [comparação de perfis](../../validation/qcacld3-iommu-profile-comparison.json) registra a falha sem overrides e a sondagem isolada. / Unmodified reviewed files and their provenance are listed in `reviewed_files`. The profile comparison records the failed build and isolated probe.

A análise de `wmi_ready` e do fluxo de limpeza está em [comparação de fluxo](../../validation/qcacld3-137c-control-flow.json). / The boolean mapping remains an assumption.
