# qcom_edac · Source / Fonte

## Used / Usada

| File | Source | Revision | License | Git blob | SHA-256 |
|---|---|---|---|---|---|
| `qcom_edac.c` | [Linux upstream](https://github.com/torvalds/linux/blob/98f7e32f20d28ec452afb208f9cffc08448a2652/drivers/edac/qcom_edac.c) | v6.11, `98f7e32f20d28ec452afb208f9cffc08448a2652` | GPL-2.0 | `d3cd4cc54ace9d31e8af583e8e75bd6d3cf5d81b` | `b39262ff46acb9980b4eac270202b252c2f16caa8a654b568d89444c16c5d0d3` |

Local copy / Cópia local `references/linux-qcom-edac/qcom_edac.c`.
The [candidate](../../drivers/qcom_edac/qcom_edac.c) changes the common interrupt register member to `cmn_interrupt_0_enable`, uses the unconditional setup from v6.11, and adds Coding-BR metadata. Its provisional bank-count accessor reads offset `0x64`, as observed in the stock module. This is an inferred private layout and must be checked against the actual LLCC provider before any deployment. [Patch](changes.patch).

O [candidato](../../drivers/qcom_edac/qcom_edac.c) usa `cmn_interrupt_0_enable`, mantém a configuração incondicional do v6.11 e acrescenta metadados Coding-BR. O acesso provisório à contagem de bancos lê o deslocamento `0x64` observado no módulo original. A disposição privada foi inferida e precisa ser verificada no provedor LLCC antes de qualquer implantação.

## Build input / Entrada de compilação

The prepared user-supplied kernel tree supplied `include/linux/soc/qcom/llcc-qcom.h` (GPL-2.0, SHA-256 `a50b0a22804440c59c496f16a602276422eb8172895d90315d6a9b86db2976f9`) and the EDAC headers. The header is not evidence of the running provider layout. The [diagnostic symbol table](../../docs/qcom-edac-reconstruction.md) supplies import CRCs.

A árvore de kernel fornecida forneceu o cabeçalho acima e os cabeçalhos EDAC. O cabeçalho não comprova a disposição do provedor em execução. A tabela diagnóstica fornece os CRCs de importação.

## Reviewed / Consultada

[Linux v6.12](https://github.com/torvalds/linux/blob/v6.12/drivers/edac/qcom_edac.c) and the local kernel's `drivers/edac/qcom_edac.c` were reviewed. Their conditional setup differs from the stock probe. The stock module was read from the existing local device-evidence extraction, SHA-256 `17fbc975929d9db7d452a0803290fc8ef4cf873e8c774c1b965d9a6f523951a0`. No device access was performed.
