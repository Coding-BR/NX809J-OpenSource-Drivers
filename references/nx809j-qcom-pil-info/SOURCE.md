# qcom_pil_info · Sources / Fontes

## Used / Usadas

| File | Source | License | Git blob | SHA-256 |
|---|---|---|---|---|
| `qcom_pil_info.c` | [Linux v6.12.23](https://github.com/gregkh/linux/blob/v6.12.23/drivers/remoteproc/qcom_pil_info.c) | GPL-2.0 | `aca21560e20b8ae07fc9c1048b311fad67ff4d7f` | `18fb7e5d8c1c0fed21b2a083aa63833f28de6bddb67ed334802b3dc46e82068a` |
| `qcom_pil_info.h` | [Linux v6.12.23](https://github.com/gregkh/linux/blob/v6.12.23/drivers/remoteproc/qcom_pil_info.h) | GPL-2.0 | `0dce6142935ee7a1551c03453624dffe62411a61` | `c82c7fb7e81431919d95e8cc58f611e78dc16649e4294414d547616ee5f652ec` |

Local copies / Cópias locais `references/nx809j-qcom-pil-info/`. Original SPDX notices are preserved.

[Candidate](../../drivers/qcom_pil_info/) · [Patch](changes.patch) · [Symbol map](symbol-map.json). The stock module supplied the additional timeout flag lookup, its magic value, the resource mapping helper and the cleanup path. The reconstructed source uses a compiler barrier to preserve the observed initialization order. The record format follows the public Linux source and the stock instructions.

O módulo original forneceu a consulta adicional da opção de timeout, seu valor mágico, o auxiliar de mapeamento e a limpeza. O candidato usa uma barreira de compilação para manter a ordem de inicialização observada. O formato do registro segue a fonte pública e as instruções do original.

## Reviewed / Consultadas

[Linux device I/O documentation](https://docs.kernel.org/6.12/driver-api/device-io.html) and [device tree API](https://docs.kernel.org/6.12/devicetree/kernel-api.html) were used as reference for mapping and resource handling. The target device tree and firmware contract remain untested.

Stock module SHA-256 `f0faabd14200fcff04f186fe6f6ef51d729c39167ff485fca5c0d6633e717d07`. The diagnostic symbol table supplies import CRCs. The two exports are removed from that table before building to allow their independent CRC generation.
