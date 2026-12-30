# Provedores reconstruídos · comparação offline / Rebuilt providers · offline comparison

Os resultados desta rodada usam CRCs de kernel e de módulos gerados das fontes fixadas. Os relatórios anteriores permanecem disponíveis como histórico. Nenhum módulo desta rodada foi instalado, assinado ou testado no aparelho.

These comparisons use kernel and module CRCs generated from pinned sources. Earlier reports remain available as history. No module in this round was signed, installed or tested on the phone.

| Módulo | Funções | CRCs kernel + módulo | Evidências |
|---|---:|---:|---|
| msm_gpi | 53/53 | 78 + 6 | [Relatório](../validation/msm-gpi-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-msm-gpi-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/msm-gpi/) |
| ufshcd-crypto-qti | 5/5 | 12 + 3 | [Relatório](../validation/ufshcd-crypto-qti-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-ufshcd-crypto-qti-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/ufshcd-crypto-qti/) |

As seções normalizadas, as dependências e as exportações coincidiram nos dois módulos. msm_gpi usa provedores IPC e SMEM com comparação estrita. UFS usa a cadeia ICE/SCM reconstruída. Os testes emulados de UFS cobriram 56 casos de callbacks e 64 de inicialização, sem diferenças observadas. Esses testes não verificam o hardware.

Both modules matched normalized sections, dependencies and exports. UFS emulation covered 56 callback and 64 initialization cases without observed differences. Hardware operation remains unverified.

## Reprodução / Reproduction

Prepare o ambiente conforme a [comparação em lote](offline-provider-batch.md). Use um cache novo e as referências indicadas nos relatórios. O índice dos resultados está em [strict-provider-upgrades](../validation/strict-provider-upgrades/index.json).

## Cadeia GLINK em análise / GLINK chain under review

A tentativa estrita de [qcom_glink](../validation/qcom-glink-strict-attempt.json) coincidiu em 49/50 funções e nos CRCs de importação e exportação. Uma adaptação local existente mantém uma diferença de código. As seções normalizadas ainda divergem. As candidatas de `qcom_glink_smem`, `rproc_qcom_common` e `qcom_sysmon` aguardam a validação do provedor. A [proveniência das fontes e do kernel](../references/glink-chain-source-provenance.json) fixa as entradas. Os arquivos em [registro](../tools/register_strict_glink_chain.py) preparam a tentativa e as fontes de referência estão em [GLINK](../references/nx809j-qcom-glink/sources.json), [GLINK SMEM](../references/nx809j-qcom-glink-smem/sources.json), [remoteproc](../references/nx809j-rproc-qcom-common/SOURCE.md) e [sysmon](../references/nx809j-qcom-sysmon/SOURCE.md).

The strict GLINK attempt matched 49/50 functions and import/export CRCs. An existing local adaptation leaves a code difference, and normalized sections still differ. Its three dependent candidates remain unverified. No device installation occurred.
