# Fontes da compilação / Build sources

[Fontes dos candidatos / Candidate sources](sources.json) · [Unidades do kernel e CRCs / Kernel units and CRCs](kernel-providers.json) · [Artefatos originais e provedores / Original artifacts and providers](inputs.json)

## Português

Os 57 arquivos do kernel têm os mesmos SHA-256 dos arquivos em `kernel_platform/common` do projeto original NX809J Android 16, versão 6.12.23. Os caminhos `file:` identificam a cópia local original. O compilador gera os CRCs a partir dos objetos, incluindo as unidades ARM64 em assembly. O manifesto fixa os arquivos de entrada e os símbolos esperados.

As origens públicas e adaptações dos candidatos estão nos relatórios de [sysmon](../nx809j-qcom-sysmon/SOURCE.md), [QMI](../nx809j-qmi-helpers/SOURCE.md) e [remoteproc](../nx809j-rproc-qcom-common/SOURCE.md). Os oito imports de GLINK, SMD e SMEM de `rproc_qcom_common` usam CRCs conferidos nos módulos originais. Os hashes desses módulos estão em [inputs.json](inputs.json). Esses provedores ainda exigem validação de implementação neste encadeamento.

## English

The 57 kernel files match the SHA-256 hashes of the original NX809J Android 16 kernel 6.12.23 project's `kernel_platform/common` files. The `file:` paths identify the local original copy. CRCs are generated from compiled objects, including ARM64 assembly units. The manifest pins input files and expected symbols.

Public origins and adaptations are documented for [sysmon](../nx809j-qcom-sysmon/SOURCE.md), [QMI](../nx809j-qmi-helpers/SOURCE.md) and [remoteproc](../nx809j-rproc-qcom-common/SOURCE.md). Eight GLINK, SMD and SMEM imports of `rproc_qcom_common` use CRCs checked against original modules. Their hashes are in [inputs.json](inputs.json). These providers still require implementation validation in this chain.
