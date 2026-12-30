# Sysmon · Cadeia de fontes / Source chain

## Português

O `qcom_sysmon` foi recompilado usando as exportações do QMI e do Remoteproc reconstruídos. A comparação encontrou 21/21 funções idênticas em bytes, runtime normalizado coincidente, 50/50 CRCs de importação, 4/4 de exportação e quatro prefixos KCFI coincidentes. Duas compilações produziram o mesmo SHA-256.

Os 50 CRCs incluem 40 de objetos do kernel e dez exportações de provedores compilados de fonte. A cadeia do Remoteproc ainda depende do GLINK principal, cuja correção de limites altera uma função em relação ao original. A equivalência integral da cadeia permanece pendente. Nenhum módulo foi instalado nesta rodada.

## English

`qcom_sysmon` was rebuilt using exports from the reconstructed QMI and Remoteproc modules. Comparison matched 21/21 raw function bodies, normalized runtime, 50/50 import CRCs, 4/4 export CRCs and four KCFI prefixes. Two builds produced the same SHA-256.

The 50 CRCs include 40 kernel object symbols and ten exports from source-built providers. Remoteproc still depends on the main GLINK module, whose bounds correction changes one function relative to stock. Full chain equivalence remains pending. No module was installed in this round.

## Evidências / Evidence

[Relatório / Report](../validation/qcom-sysmon-chain-candidate.json) · [Funções / Functions](../validation/qcom-sysmon-chain-functions.json) · [CRCs](../validation/qcom-sysmon-chain-source-crcs.json) · [Runtime](../validation/qcom-sysmon-chain-runtime.json) · [Reprodutibilidade / Reproducibility](../validation/qcom-sysmon-chain-reproducibility.json) · [Remoteproc](rproc-qcom-common-ssr-order.md)

## Reproduzir / Reproduce

~~~sh
python3 tools/build_sysmon_source_chain_review.py \
  --kernel-source /path/kernel --kernel-out /path/prepared-writable-build \
  --stock /path/qcom_sysmon.ko --qmi /path/source-built/qmi_helpers.ko \
  --rproc /path/source-built/rproc_qcom_common.ko \
  --test-python /path/venv/bin/python --output /path/new-output
~~~

O script atualiza arquivos gerados em `--kernel-out` e verifica os hashes dos provedores. Requer Clang Android 19 r536225 e pyelftools. / The script updates generated files in `--kernel-out` and verifies provider hashes. Requires Android Clang 19 r536225 and pyelftools.
