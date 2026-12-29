# Instalação no NX809J / NX809J installation

## Português

A auditoria final em 29/12/2026 confirmou 252 módulos ativos com identidade Coding-BR. Outros dois arquivos foram instalados e conferidos após o boot, mantendo os módulos inativos como no estado original. São [icnss2](icnss2-device-trial.md) e [ipclite_test](ipclite-test-device-trial.md). A aceitação desses dois pelo carregador permanece sem teste.

A leitura final conferiu os 305 hashes de arquivos de `vendor_dlkm`, as identidades registradas, o slot A e o boot concluído. Não houve divergências em relação ao snapshot registrado. A validação de identidade e boot não comprova o funcionamento de todos os recursos físicos.

O [cnss2](cnss2-device-trial.md) passou após a estabilização da portadora Wi-Fi. Na primeira tentativa a portadora estava baixa na leitura inicial e o par anterior foi restaurado. Na segunda, a portadora subiu na observação de 5 segundos. Tráfego prolongado, suspensão e recuperação continuam sem teste.

Restam 51 entradas sem reconstrução integral validada. Quatro estão em revisão de ABI ou de comparação, `fp_goodix`, `pci-msm-drv`, `pm_debug` e `stm_core`. A revisão de `qti_pmic_glink` tem CRC de exportação divergente. As demais estão classificadas no inventário como parciais, fontes de referência ou tentativas sem sucesso. Esses candidatos não foram instalados neste lote.

## English

The final audit on December 29, 2026 confirmed 252 live modules with Coding-BR identity. Two additional files were installed and checked after boot, while the modules remained inactive as in the original state. They are [icnss2](icnss2-device-trial.md) and [ipclite_test](ipclite-test-device-trial.md). Loader acceptance for these two remains untested.

The final read checked all 305 `vendor_dlkm` file hashes, recorded identities, slot A and completed boot. No differences from the recorded snapshot were found. Boot and identity checks do not establish every hardware function.

[cnss2](cnss2-device-trial.md) passed after Wi-Fi carrier stabilization. The previous partition pair was restored after the first observation found carrier down. On the second attempt carrier was up at the five-second observation. Sustained traffic, suspend and recovery remain untested.

51 entries remain without a fully validated reconstruction. Four are under ABI or comparison review, `fp_goodix`, `pci-msm-drv`, `pm_debug` and `stm_core`. The `qti_pmic_glink` review has a differing export CRC. The inventory classifies the remainder as partial, source leads or failed trials. These candidates were not installed in this batch.

[Auditoria final / Final audit](../validation/installation-batch-20261229-audit.json) · [Inventário / Inventory](../inventory/reconstruction-status.md) · [Estado no aparelho / Device status](../inventory/device-status.md)
