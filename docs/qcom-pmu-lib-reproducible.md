# qcom-pmu-lib · verificação offline / offline verification

Duas compilações independentes produziram o mesmo módulo. Os 34 corpos de função, 56 CRCs de importação, 9 exportações e 26 marcas KCFI coincidiram. Os CRCs de importação vieram de 54 símbolos compilados do kernel e de duas exportações dos módulos SCMI e LLCC PMU compilados de fontes. O runtime normalizado coincidiu. A simulação comparou 240 consultas com máscaras de CPU e tabelas de eventos sintéticas.

O teste cobre consultas de identificação e disponibilidade de eventos. Contadores físicos, inicialização e suspensão da biblioteca ainda exigem ensaio específico. Nenhuma instalação da biblioteca foi feita neste trabalho offline.

Two independent builds were identical. All 34 function bodies, 56 import CRCs, 9 exports and 26 KCFI tags matched. The import CRCs came from 54 kernel symbols and two source-built module exports. Normalized runtime matched. The 240 simulated lookup cases used synthetic CPU masks and event tables. Hardware counters, probe and suspend remain untested.

- [Fontes e hashes](../references/nx809j-qcom-pmu-lib-source-abi/) · [Resultado](../validation/qcom-pmu-lib-reproducible-20270102.json) · [Comparações](../validation/qcom-pmu-lib-preflight-20270102/)
- [Compilação](../tools/rebuild_qcom_pmu_lib_preflight.py) · [Simulação](../tools/test_qcom_pmu_lib_arm64.py) · [Geração dos CRCs](../tools/build_kernel_import_crcs.py)
- [Pendências do inventário](../inventory/offline-remaining.md)
