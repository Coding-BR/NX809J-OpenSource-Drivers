# Auxiliares Qualcomm · QCOM helpers

[Português](#português) · [English](#english)

## Português

| Módulo | Funções idênticas | CRCs de importação | Exportações |
|---|---:|---:|---:|
| `coresight-csr` | 38/38 | 37/37 | 11/11 |
| `cpu_mpam` | 19/19 | 46/46 | 0 |
| `dcc_v2` | 47/47 | 51/51 | 0 |
| `qcom_va_minidump` | 15/15 | 48/48 | 4/4 |

Os módulos CoreSight CSR e CPU MPAM tiveram os CRCs dos provedores locais `coresight` e `mpam` conferidos. Para DCC e VA Minidump, o provedor `minidump` foi inferido das dependências e dos CRCs de importação. O binário desse provedor não estava na coleta local. Ambos permanecem com revisão de ABI pendente.

As comparações cobrem código, seções de execução, relocações, exportações e metadados. Duas compilações limpas de cada candidata produziram arquivos idênticos. O prefixo de `vermagic` difere. Nenhuma candidata foi assinada ou instalada. A aceitação pelo kernel e o funcionamento físico continuam sem teste.

[Fontes e hashes](../references/nx809j-offline-qcom-helpers/sources.json) · [Código](../drivers/offline_qcom_helpers/) · [CSR](../validation/coresight-csr-candidate.json) · [CPU MPAM](../validation/cpu-mpam-candidate.json) · [DCC](../validation/dcc-v2-candidate.json) · [VA Minidump](../validation/qcom-va-minidump-candidate.json)

Para repetir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e `TEST_PYTHON`. Para CSR e CPU MPAM, defina também `PROVIDER_DIR` com a pasta dos módulos originais. Execute `tools/build_qcom_helpers.sh NOME` com uma saída nova.

## English

| Module | Identical functions | Import CRCs | Exports |
|---|---:|---:|---:|
| `coresight-csr` | 38/38 | 37/37 | 11/11 |
| `cpu_mpam` | 19/19 | 46/46 | 0 |
| `dcc_v2` | 47/47 | 51/51 | 0 |
| `qcom_va_minidump` | 15/15 | 48/48 | 4/4 |

The local `coresight` and `mpam` provider CRCs were verified for CoreSight CSR and CPU MPAM. For DCC and VA Minidump, the `minidump` provider was inferred from dependencies and import CRCs. Its binary was absent from the local collection. Both remain under ABI review.

The comparisons cover code, runtime sections, relocations, exports and metadata. Two clean builds of each candidate produced identical files. The `vermagic` prefix differs. No candidate was signed or installed. Kernel acceptance and physical behavior remain untested.

[Sources and hashes](../references/nx809j-offline-qcom-helpers/sources.json) · [Code](../drivers/offline_qcom_helpers/) · [CSR](../validation/coresight-csr-candidate.json) · [CPU MPAM](../validation/cpu-mpam-candidate.json) · [DCC](../validation/dcc-v2-candidate.json) · [VA Minidump](../validation/qcom-va-minidump-candidate.json)

To repeat, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` and `TEST_PYTHON`. For CSR and CPU MPAM, also set `PROVIDER_DIR` to the original module directory. Run `tools/build_qcom_helpers.sh NAME` with a new output directory.
