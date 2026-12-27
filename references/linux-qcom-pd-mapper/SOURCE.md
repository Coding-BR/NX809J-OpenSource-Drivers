# qcom_pd_mapper · Fontes / Sources

| Arquivo local / Local file | Origem / Origin | Revisão / Revision | Licença / License | Git blob | SHA-256 |
|---|---|---|---|---|---|
| `qcom_pd_mapper.c` | [Linux stable](https://github.com/gregkh/linux/blob/v6.12.23/drivers/soc/qcom/qcom_pd_mapper.c) | v6.12.23 | GPL-2.0-only | `6e30f08761aa43da131a00885b2cc5e95960bc7c` | `097b468aab7478e95eba3a469d038cfe67fb1fc71cadce8cee4a27eed274976a` |
| `pdr_internal.h` | [Linux stable](https://github.com/gregkh/linux/blob/v6.12.23/drivers/soc/qcom/pdr_internal.h) | v6.12.23 | GPL-2.0-only | `8d17f7fb79e782a9ab0696666c39de3cfc989795` | `5d111abefbee3bd794dc1a3fe73b961bb2a67bfbf5cec843abb08810dc0cc80f` |

Ambos os arquivos coincidem com a cópia local preservada em `kernel_platform/common/drivers/soc/qcom/`. A fonte original tem uma tabela com sete entradas de compatibilidade ausentes no módulo observado. O [preparador](../../tools/prepare_qcom_pd_mapper.py) remove essas entradas e a tabela exclusiva de x1e80100. A lista foi inferida dos dados ELF do módulo original. A comparação cobre os dados e relocações selecionados. O candidato acrescenta os metadados Coding-BR.

Both files match the preserved local copy under `kernel_platform/common/drivers/soc/qcom/`. The original source table has seven compatible entries absent from the observed module. The [preparation script](../../tools/prepare_qcom_pd_mapper.py) removes them and the x1e80100-only domain table. The list was inferred from the original module's ELF data. Selected data and relocations were compared. The candidate adds Coding-BR metadata.
