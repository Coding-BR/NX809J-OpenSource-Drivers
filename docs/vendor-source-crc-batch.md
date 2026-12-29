# Módulos vendor_dlkm · Comparação offline

As candidatas foram compiladas localmente a partir das fontes fixadas nos manifestos. As funções em bytes brutos, as seções e relocações normalizadas, os metadados e os CRCs de importação e exportação coincidiram. Os CRCs de importação foram calculados de objetos do kernel.

| Módulo | Funções | CRCs de importação | CRCs de exportação |
| --- | ---: | ---: | ---: |
| governor_msm_adreno_ro | 6/6 | 4/4 | 0 |
| boot_stats | 3/3 | 9/9 | 0 |
| qti_userspace_cdev | 6/6 | 12/12 | 0 |
| ddr_cdev | 7/7 | 12/12 | 0 |
| reboot-mode | 7/7 | 16/16 | 4/4 |
| qti_devfreq_cdev | 7/7 | 18/18 | 0 |
| phy-qcom-emu | 7/7 | 20/20 | 0 |
| qcom-pmic-ecid | 5/5 | 22/22 | 0 |
| governor_gpubw_mon | 9/9 | 15/15 | 0 |
| cpu_hotplug | 10/10 | 28/28 | 0 |
| qcom-rng | 12/12 | 26/26 | 0 |
| qti_cpufreq_cdev | 9/9 | 29/29 | 0 |
| msm_show_epoch | 3/3 | 5/5 | 0 |
| redriver | 10/10 | 8/8 | 10/10 |

As candidatas permanecem sem assinatura. Nenhum módulo foi instalado ou carregado. A aceitação pelo kernel e o funcionamento físico seguem sem teste. A correspondência offline não prova equivalência completa.

As [fontes e hashes](../references/nx809j-vendor-candidates) e os [relatórios](../validation) permitem repetir a comparação. Configure o ambiente conforme o [processo de compilação](boot-qseecom-dma-reconstruction.md). Defina também `CANDIDATE_SCOPE=vendor` e `VENDOR_DLK` para a pasta dos módulos originais verificados. Execute `tools/build_boot_candidate.sh NOME` com `OUT` apontando para uma pasta nova.

Para `reboot-mode`, o CRC de `strncmp` foi gerado pelo objeto de tipos produzido pelo Kbuild para a implementação ARM64 em assembly. A tentativa com a implementação C genérica não reproduziu o CRC.

## English

All listed candidates matched raw function bytes, normalized runtime sections and relocations, metadata and symbol versions offline. Import CRCs were generated from kernel objects. The modules are unsigned and were not loaded or installed. Kernel acceptance and physical operation remain untested. Set `CANDIDATE_SCOPE=vendor` and `VENDOR_DLK` to reproduce using the verified original modules.
