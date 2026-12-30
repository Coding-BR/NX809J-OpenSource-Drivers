# GLINK SMEM · Provedores de fonte / Source-built providers

## Português

A compilação offline de `qcom_glink_smem` encontrou 13/13 funções idênticas em bytes, runtime normalizado coincidente e metadados coincidentes. As versões de importação e exportação coincidem com o original. Os 35 CRCs de importação vêm de 26 símbolos de objetos do kernel e nove exportações de provedores compilados de fonte.

O provedor GLINK principal usa a [correção de limites documentada](qcom-glink-reconstruction.md). A função corrigida difere do original e o provedor continua parcial. Os provedores IPC e SMEM passaram na comparação offline estrita. Duas compilações do GLINK SMEM produziram o mesmo SHA-256.

Nenhum módulo foi assinado ou instalado nesta rodada. A integração com firmware e o funcionamento físico seguem sem teste.

## English

The offline `qcom_glink_smem` build matched 13/13 raw function bodies, normalized runtime and metadata. Import and export versions match stock. The 35 import CRCs come from 26 kernel object symbols and nine source-built provider exports.

The main GLINK provider retains the [documented bounds correction](qcom-glink-reconstruction.md). The corrected function differs from stock, and the provider remains partial. IPC and SMEM passed strict offline comparison. Two GLINK SMEM builds produced the same SHA-256.

No module was signed or installed in this round. Firmware integration and physical operation remain untested.

## Evidências / Evidence

[Relatório / Report](../validation/qcom-glink-smem-source-review-candidate.json) · [Funções / Functions](../validation/qcom-glink-smem-source-review-functions.json) · [Runtime](../validation/qcom-glink-smem-source-review-runtime.json) · [CRCs](../validation/qcom-glink-smem-source-review-source-crcs.json) · [Reprodutibilidade / Reproducibility](../validation/qcom-glink-smem-source-review-reproducibility.json)

## Reproduzir / Reproduce

~~~sh
python3 tools/build_glink_smem_source_review.py \
  --kernel-source /path/kernel --kernel-out /path/prepared-writable-build \
  --stock /path/qcom_glink_smem.ko --glink /path/source-built/qcom_glink.ko \
  --ipc /path/source-built/qcom_ipc_logging.ko --smem /path/source-built/smem.ko \
  --test-python /path/venv/bin/python --output /path/new-output
~~~

O script atualiza arquivos gerados em `--kernel-out`. Os hashes dos provedores são conferidos contra os relatórios do projeto. Requer Clang Android 19 r536225 e pyelftools. / The script updates generated files in `--kernel-out`. Provider hashes are checked against project reports. Requires Android Clang 19 r536225 and pyelftools.
