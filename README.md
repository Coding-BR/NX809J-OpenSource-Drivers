# NX809J Open Source Drivers

[![Doar / Donate via PayPal](https://img.shields.io/badge/Doar%20%2F%20Donate-PayPal-00457C?logo=paypal&logoColor=white)](https://www.paypal.com/donate/?business=adrianojr59%40gmail.com&no_recurring=0&item_name=NX809J%20Kernel%20Driver%20Reconstruction&currency_code=USD)

[English](#english) · [Português](#portugues)

**Reconstrução offline / Offline reconstruction.** [271 de 416 módulos únicos estão na categoria de CRCs de fontes](inventory/offline-remaining.md). Outros 145 ainda estão fora dessa categoria. A classificação não comprova equivalência integral ou funcionamento físico. / 271 of 416 unique modules are in the source-CRC category. Full equivalence and hardware operation require separate evidence. [PDR de áudio](docs/q6-pdr-source-chain-offline.md) · [Cadeia parcial](validation/q6-pdr-source-review/audit.json).

**PMIC GLINK · parcial / partial.** [14/14 prefixos KCFI e 11.144 cenários ARM64 simulados coincidem](docs/qti-pmic-glink-reconstruction.md). O CRC de registro permanece divergente após [680 pares de nomes](docs/pmic-glink-btf-visibility-review.md). Sem instalação nesta revisão. / The registration CRC still differs. No installation in this review.

**QTI GLINK ADC · cadeia parcial / partial chain.** [8/8 funções e 14 casos simulados coincidem](docs/qti-glink-adc-source-chain-review.md). A ligação usa o CRC divergente do PMIC. Sem instalação. / The link uses the differing PMIC CRC. No installation.

**GLINK debug · cadeia parcial / partial chain.** [PMIC debug e battery debug coincidem em 12/12 e 21/21 funções](docs/qti-glink-debug-source-chain-review.md). O CRC de registro do PMIC permanece divergente. Sem instalação. / The PMIC registration CRC remains different. No installation.

**IPA late init · diagnóstico parcial.** [Duas fontes OnePlus reproduzem os tamanhos e chamadas de ipanetm, com diferenças nos offsets](docs/ipanetm-source-review.md). Nenhum módulo foi instalado. / Two OnePlus sources match function sizes and calls, with differing offsets. No module was installed.

**IPA `ipam` · parcial offline.** [Objeto ARM64 reproduzido em duas compilações](docs/ipam-source-review.md). Faltam duas exportações e a ABI segue em revisão. / Two WDI exports remain missing.


**GLINK SPSS · parcial offline.** [13/13 funções, 40/40 CRCs e 10 verificações simuladas](docs/qcom-glink-spss-source-offline.md) coincidem. O provedor GLINK permanece parcial. / The GLINK provider remains partial.

**GLINK probe · parcial offline.** [9/9 funções, 27/27 CRCs e 11 verificações simuladas](docs/glink-probe-source-offline.md). A cadeia de provedores permanece parcial. / The provider chain remains partial.

**GLINK packet · parcial offline.** [30/30 funções, 98/98 CRCs e 6 verificações simuladas](docs/glink-pkt-source-offline.md). O provedor GLINK permanece parcial. / The GLINK provider remains partial.

**QCE50 · comparação offline.** [59/59 funções, 78/78 CRCs e 19/19 exportações](docs/qce50-source-offline.md). A operação física segue sem validação nesta revisão. / Physical operation was not verified in this review.

**QCE device · comparação offline.** [46/46 funções e 91/91 CRCs](docs/qcedev-source-offline.md). Os provedores QCE e memória foram recompilados. / QCE and memory providers were rebuilt.

**QCrypto · comparação offline.** [130/130 funções, 89/89 CRCs e 12/12 exportações](docs/qcrypto-source-offline.md). A operação física segue sem teste nesta revisão. / Physical operation was not tested in this review.

**GLINK · diagnóstico parcial.** [792 cenários simulados coincidiram](docs/qcom-glink-stock-behavior.md). Duas instruções e o runtime ainda diferem. A variante de comparação não deve ser instalada. / Comparison variant is not for installation.

**Pinctrl LPI · parcial offline.** [30/30 funções, 49/49 CRCs e 29 verificações simuladas](docs/pinctrl-lpi-source-offline.md) coincidem. Provedores transitivos parciais. / Transitive providers remain partial.

**Audio PRM · parcial offline.** [14/14 funções, 26/26 CRCs e 5/5 exportações](docs/audio-prm-source-offline.md) coincidem em duas compilações. A cadeia de provedores permanece parcial. / The provider chain remains partial.

**Áudio GPR, SPF e ADSP · parcial offline.** [45 corpos de função e 125 CRCs de importação coincidem](docs/audio-gpr-spf-adsp-source-offline.md). A cadeia Q6 e Remoteproc permanece parcial. / Three modules match normalized runtime; the transitive chain remains partial.

**Coletor microdump / Microdump collector · parcial offline.** [4/4 funções, 14/14 CRCs e 15 cenários simulados](docs/microdump-collector-source-offline.md) coincidiram. Dois ELF idênticos. Remoteproc permanece parcial. / Two identical builds; Remoteproc remains partial.

**`zte_ramdisk_reboot` · parcial offline / offline partial.** [9/13 funções e 12/12 marcas KCFI coincidem](docs/zte-ramdisk-reboot-reconstruction.md). Passaram 1.484 casos básicos e 5.472 ampliados em simulação. O Kbuild reproduziu o `vermagic`. Quatro corpos e o layout seguem divergentes. Sem instalação. / Kbuild reproduced vermagic. Four raw bodies and layout still differ. No installation.

**Notificador Q6 / Q6 notifier · parcial offline.** [14/14 funções e 32/32 CRCs coincidem](docs/q6-notifier-source-offline.md). Dois ELF idênticos, com provedores PDR e Remoteproc ainda parciais. / Two identical builds, with partial PDR and Remoteproc providers.

**Inventário no aparelho / Device inventory** · 518 nomes únicos no slot ativo, 510 carregados. O painel Coding-BR cobre 305 arquivos de `vendor_dlkm`. / 518 unique active-slot names, 510 loaded. [Contagem e método / Count and method](inventory/device-module-counts.md).

**Configuração do kernel / Kernel configuration.** [A preparação com ferramentas Android coincide nos valores Kconfig comparáveis](docs/kernel-config-device-review.md). `modules_prepare` passou. A ligação final ainda precisa da lista original de módulos protegidos. / Preparation passed. The original protected-module list is still required for final linking.

**GSI `gsim` · ativo no ensaio / live in trial.** [Boot, identidade, vínculo com ipam e Wi-Fi confirmados](docs/gsim-device-preflight.md). Suspensão e retomada pendentes. / Boot, identity, ipam binding and Wi-Fi confirmed. Suspend and resume remain untested.

**Touchscreen `zte_tpd` · parcial offline / offline partial.** [919.435 verificações em 203 suítes](docs/zte-tpd-reconstruction.md). A candidata permanece sem instalação. A equivalência completa e o funcionamento físico seguem pendentes. / The candidate remains uninstalled. Full equivalence and physical operation remain unverified.

[Guia de instalação no NX809J / Installation guide](docs/guia-instalacao-drivers-nx809j.md) · [Lista dos drivers restantes mais difíceis / Hardest remaining drivers](docs/remaining-driver-difficulty.md) · [Revalidação estrita / Strict revalidation](docs/strict-revalidation-2026-12-31.md)

**FastRPC `frpc-adsprpc` · parcial offline / offline partial.** [184/184 CRCs diretos e 3/3 exportações coincidem](docs/frpc-adsprpc-offline-review.md). [28.976 cenários de seleção de sessão](validation/fastrpc-adsprpc-create-20270101/session-arm64.json) e 60 de criação [20.736 de conexão integrada](validation/fastrpc-adsprpc-create-20270101/attach-session-arm64.json) e 22.400 de espera passaram em simulação. [224/225 corpos coincidem na auditoria de relocações revisada](validation/fastrpc-adsprpc-create-20270101/functions-reviewed-regions.json). [Inicialização e encerramento](validation/fastrpc-adsprpc-create-20270101/init-exit-arm64.json) também foram comparados. [1.200 cenários de montagem de mensagens](validation/fastrpc-adsprpc-create-20270101/send-arm64.json) coincidiram até o transporte. [648 cenários de retorno e histórico TX](validation/fastrpc-adsprpc-create-20270101/tx-log-arm64.json) coincidiram com serviços simulados. [11.250 transições de espera e 81 entradas de salto normalizadas](docs/frpc-adsprpc-offline-review.md) também coincidiram. Uma função e o runtime permanecem pendentes. Sem instalação. / Creation and wait scenarios passed in simulation. One function still differs in bytes and runtime remains pending. No installation.
**CoreSight · compilação reproduzível / reproducible build.** [172/172 funções, 113 CRCs e 56 exportações coincidem](docs/coresight-repro-live.md). Há 16 dependentes ativos e uma cópia no ramdisk. Sem instalação. / Sixteen live dependents and a ramdisk copy require review. No installation.


**LLCC `llcc-qcom` · correspondência offline / offline match.** [27/27 CRCs de fontes, 8/8 exportações, 17/17 funções e 14/14 marcas KCFI](docs/llcc-qcom-offline-review.md). Runtime normalizado coincidente em duas compilações. Sem instalação ou teste físico. / Two builds match normalized runtime. No installation or hardware test.

**MMRM `msm-mmrm` · correspondência offline / offline match.** [44/44 CRCs de fontes, 7/7 exportações, 51/51 funções e 43/43 marcas KCFI](docs/msm-mmrm-offline-review.md). Runtime normalizado coincidente em duas compilações. Sem instalação ou teste físico. / No installation or hardware test.

**EVA `msm-eva` · parcial offline / offline partial.** [252/252 CRCs diretos de fontes e 491/491 corpos brutos](docs/msm-eva-offline-review.md). Uma exportação e partes do runtime ainda divergem. Sem instalação. / One export and parts of runtime still differ. No installation.

**Áudio `machine_dlkm` · runtime normalizado / normalized runtime.** [103/103 CRCs diretos de fontes, 42/42 corpos brutos e 3.122 casos simulados](docs/machine-dlkm-offline-review.md). Dependências transitivas e equivalência funcional integral pendentes. Sem instalação. / Direct CRCs are source-generated. Transitive dependencies and full functional equivalence remain unverified. No installation.

**Wi-Fi · ligação de fontes / source link.** [595/595 CRCs têm origem em fontes compiladas](docs/qcacld3-ipa-source-audit.md). [A revisão atual](docs/qcacld3-source-triage.md) registra 18.416 nomes coincidentes e 800 pendentes. Sem instalação. / Full equivalence remains unverified.

**CNSS2 · provedores recompilados / rebuilt providers.** [372/372 CRCs de importação vêm de fontes compiladas](docs/cnss2-source-audit.md). As duas compilações coincidem e 511/511 funções correspondem após normalização. Sem instalação ou teste físico nesta rodada. / Two identical builds, no installation or hardware test in this round.

**BAM DMA · correspondência offline / offline match.** [33/33 funções, 82/82 CRCs, 5.088 cenários de controle e 4.992 cenários de descritores e 1.008 de alocação e preparação simulados](docs/bam-dma-reconstruction.md). Duas compilações idênticas. Sem instalação nesta rodada. / Two identical builds. No installation in this round.

**Sensor de sensibilidade · correspondência offline / offline match.** [21/21 funções, 19/19 CRCs e 560 cenários simulados](docs/zte-sensor-sensitivity-stock-review.md). O tratamento de falhas original exige revisão antes de ensaio. Sem instalação. / Stock failure handling needs review before a trial. No installation.

**Remoteproc Qualcomm · comparação offline / offline comparison.** [48/48 funções e runtime normalizado coincidem](docs/rproc-qcom-common-ssr-order.md). Os 82 CRCs vêm de fontes compiladas. O GLINK principal permanece parcial. Sem instalação. / All 82 CRCs come from source builds. Main GLINK remains partial. No installation.

**GLINK SMEM · revisão offline / offline review.** [13/13 funções e runtime normalizado coincidem](docs/qcom-glink-smem-source-review.md). O provedor GLINK principal conserva a correção de limites. Sem instalação. / Main GLINK retains its bounds correction. No installation.

**Sysmon · cadeia de fontes / source chain.** [21/21 funções e 50/50 CRCs coincidem](docs/qcom-sysmon-source-chain.md). A cadeia ainda inclui GLINK parcial. Sem instalação. / The chain still includes partial GLINK. No installation.

**HDCP · ativo em ensaio / live in trial.** [Boot, identidade, vínculo com msm_drm e tela comum confirmados](docs/hdcp-device-trial.md). Reprodução protegida e retomada pendentes. / Protected playback and resume remain unverified.

**I³C GENI · ativo em ensaio / live in trial.** [74 funções, 134 CRCs e 42 prefixos KCFI coincidem; imagens atuais verificadas](docs/i3c-master-review.md). [Boot, identidade e registro confirmados](validation/i3c-master-device-result.json). Sem controlador vinculado; transferências e retomada pendentes. / No controller bound, transfers and resume unverified.

**AWP1921 · revisão offline / offline review.** [A variante evita espera pelo próprio trabalho](docs/awp1921-worker-review.md). Os testes simulados passaram com diferenças documentadas. Sem instalação. / Simulated tests passed with documented differences. No installation.

**ZLOG · revisão protegida / Protected review.** [zlog_common e zlog_test passaram no teste funcional limitado no aparelho](docs/zlog-protected-device-trial.md). A equivalência integral segue sem comprovação. / Both passed scoped device testing. Full equivalence remains unproven.

**QPaCE · revisão de ordenação / ordering review.** [1.728 cenários adicionais coincidiram](docs/qpace-urgent-ordering-review.md). Duas rotinas ainda diferem em bytes e a ordenação física permanece sem comprovação. / Two routines still differ in bytes; physical ordering remains unverified.

**zte_reboot_ext · revisão offline / offline review.** [A variante experimental coincidiu em 11/14 funções](docs/zte-reboot-stock-cleanup-review.md). A proteção após falha de registro permanece na fonte principal. Sem instalação. / The main source retains the registration-failure guard. No installation.

**zte_ramdisk_reboot · revisão de ciclo de vida / lifecycle review.** [1.484 casos simulados coincidiram](docs/zte-ramdisk-reboot-reconstruction.md). O ponteiro global após remoção exige revisão. Sem instalação. / The global pointer after removal needs review. No installation.

[Instruções de continuidade / Continuation instructions](PROMPT_RECONSTRUCAO_NX809J.md)

**LLCC e MMRM · revisão offline / offline review.** [Duas compilações idênticas de cada módulo](docs/llcc-mmrm-device-config-review.md) com a configuração do aparelho. Os 27 e 44 CRCs de importação coincidem. O `vermagic` difere e a validação física permanece pendente. Sem instalação nesta rodada. / Device validation remains pending.

**gh_msgq · revisão offline / offline review.** [Duas compilações idênticas](docs/gh-msgq-offline-review.md) com a configuração do aparelho. 24/24 CRCs de importação coincidem. O `vermagic` difere. Sem instalação nesta rodada. / Physical validation remains pending.

**Vermagic · análise / review.** [A função histórica compara as flags e ignora o primeiro campo quando há CRCs](docs/module-vermagic-provenance.md). O comportamento no kernel do aparelho permanece sem confirmação. / Device behavior remains unverified.

**msm-eva · revisão offline / offline review.** [491/491 corpos e 252/252 CRCs de importação coincidem](docs/msm-eva-offline-review.md). Uma exportação e o runtime ainda diferem. Sem instalação. / One export and runtime still differ.

**Provedores EVA · aparelho / device.** [Consulta somente de leitura](docs/eva-live-provider-status.md) registrou identidades e as limitações do inventário de partições. Sem instalação. / Read-only identity check.

**FastRPC · configuração do aparelho / device configuration.** [184 CRCs e 13 testes simulados coincidem](docs/frpc-adsprpc-offline-review.md). O runtime permanece diferente. Sem instalação. / Full equivalence remains pending.

## Integração do kernel / Kernel integration

Os drivers e as evidências estão organizados por módulo em `drivers/`, `inventory/`, `validation/` e `docs/`. A configuração e a compilação do kernel completo com todos os candidatos integrados ainda não foram concluídas. A identidade de um módulo ativo não comprova equivalência integral com o original.

Drivers and evidence are organized per module. A complete kernel configuration and build integrating all candidates remains pending. See the [kernel configuration audit](docs/kernel-config-audit-2026-12-30.md) for the Wi-Fi build differences.

**pm_debug · ativo em teste / live in trial.** [Boot, identidade e leitura dos parâmetros passaram](docs/pm-debug-device-trial.md). A validação funcional completa permanece pendente. / Full functional validation remains pending.

**SPCOM · revisão offline / offline review.** [31/31 funções e 73 CRCs de importação](docs/spcom-source-abi.md). Sem instalação nesta rodada. / No installation in this round.

**WCD Core · revisão offline / offline review.** [53/53 funções, 57 CRCs de importação e 27 exportações](docs/wcd-core-dlkm-source-abi.md). Sem instalação nesta rodada. / No installation in this round.

**stub_dlkm · revisão offline / offline review.** [4/4 funções e 5/5 CRCs de kernel gerados de fonte](docs/stub-dlkm-source-abi.md). Sem instalação nesta rodada. / No installation in this round.

**WALT · objeto parcial / partial object.** [744 corpos em bytes e 24 CRCs coincidentes / 744 byte-matching bodies and 24 matching CRCs](docs/sched-walt-nbia-reconstruction.md). Há 752 correspondências após normalização e 68 diferenças restantes. A [espera de quadro](docs/sched-walt-nbia-reconstruction.md#espera-de-quadro--frame-sleep-injection) recebeu uma proteção aritmética testada offline. O [registro SAFG](validation/sched-walt-safg-init.json) agora precede o NBIA. O [rastreamento SAFG](docs/sched-walt-nbia-reconstruction.md#rastreamento-safg-habilitado--enabled-safg-tracing) foi testado offline, com diferenças de argumentos documentadas. Configuração por SoC, frequência inteligente, despertar e limpeza NBIA, seleção de CPU ociosa, estado de desajuste, entrada na fila, migração, histórico e contabilização têm testes emulados. O módulo completo segue pendente de validação. Sem instalação nesta rodada. / 752 normalized matches, with 68 differences remaining. SoC configuration, smart frequency, NBIA wakeup, idle CPU selection, task clearing, misfit status, enqueue, migration, history and accounting have emulated tests. Full module validation remains pending. No installation in this round.

**Bluetooth codec e RMNET control · auditoria de fontes offline.** [btfmcodec](docs/btfmcodec-reconstruction.md) tem 64/64 CRCs em objetos de fonte. [rmnet_ctl](docs/rmnet-ctl-reconstruction.md) tem 23/27 em objetos e três em sondagens de tipos. Um CRC IPA só coincide com o provedor original. / One IPA CRC remains without a matching source probe.

**SMMU proxy · sondagem de tipos offline.** [38/38 CRCs](docs/smmu-proxy-dlkm-reconstruction.md) têm evidência de fontes ou sondagem de tipo. A implementação completa de SMInvoke segue pendente. / Full SMInvoke implementation remains unverified.

**QSEE IPC IRQ bridge · auditoria offline.** [37/37 CRCs](docs/qsee-ipc-irq-bridge-legacy-reconstruction.md) coincidem com fontes compiladas. Duas compilações idênticas passaram na comparação normalizada. Provedores completos e hardware seguem pendentes. / Full providers and hardware remain unverified.

## Painel do projeto

**DWC3 MSM · módulo parcial offline / partial offline module.** [Variante 2 com 210 CRCs de importação e 10 de exportação coincidentes](docs/dwc3-msm-source-probe.md). 63/129 funções normalizadas, runtime divergente, sem instalação. / Runtime differs, no installation.

**Haptic AW86938 · parcial offline / partial offline.** [Limpeza, callbacks, mapeamento, FIFO, reprodução RTP e comandos RichTap simulados, com operações de chip verificadas](docs/haptic-86938-source-probe.md). Integração e CRCs pendentes. / RichTap cleanup, playback, selected commands and chip operations simulated. Integration and CRCs remain pending.

**SLIMbus NGD · ativo em ensaio / live in trial.** [44/44 funções, 118 CRCs e 33 prefixos KCFI coincidem](docs/slim-ngd-trial.md). [Boot e registro confirmados](validation/slim-ngd-device-result.json). Sem controlador vinculado. / No controller bound.

**qcom_q6v5 · parcial / partial.** [Sysmon e Remoteproc compilados de fonte, 47/47 CRCs de importação e 13/13 KCFI](docs/qcom-q6v5-source-remoteproc.md). Runtime divergente, sem instalação. / Runtime differs, no installation.

**KGSL · parcial / partial.** [Objeto ARM64 da fonte NX809J](docs/kgsl-nubia-source-review.md), 1.275 símbolos coincidentes com HFI v2. [472 CRCs conferidos em fontes e módulos](docs/kgsl-provider-coverage.md). Ligação e runtime pendentes. Sem instalação. / No installation.

**QRTR · parcial / partial.** [Variante OnePlus ajustada](docs/qrtr-source-review.md) compilada com 141/145 CRCs de importação e 5/8 de exportação. Sem instalação. / No installation. [Fonte do kernel compilada em objeto ARM64](docs/qrtr-source-review.md), com 27/54 funções brutas coincidentes. Módulo e CRCs pendentes, sem instalação. / Module and CRCs pending, no installation.

**ZTE Stats · máscaras de CPU / CPU masks.** [A variante local](docs/zte-stats-wide-mask-review.md) passou nos testes de limites e preserva os 45 CRCs. Sem instalação da variante. / The variant remains uninstalled.

**IMEM ZTE · revisão inline / inline review.** [Dois builds idênticos e 1.896 leituras simuladas](docs/zte-imem-inline-review.md). A variante não foi instalada. A identidade do módulo anterior foi conferida em modo somente leitura. / The experimental variant was not installed. The previously deployed module identity was checked read-only.

**IMEM ZTE · parcial / partial.** [1.896 leituras simuladas coincidiram](docs/zte-imem-info-source-abi.md). Runtime e hardware permanecem pendentes. Sem instalação. / Runtime and hardware remain unverified. No installation.

**ZRAM · funções coincidentes offline / offline function match.** [58/58 funções, 127 CRCs e 1.050 relocações](docs/zram-oneplus-source-probe.md). A variante experimental reproduz o comportamento de tamanho zero do original. QPaCE permanece parcial. Sem instalação. / QPaCE remains partial. No installation.

**AW9620x · parcial / partial.** [Fonte NX769J compilada, 63 CRCs coincidentes e 10/80 funções na comparação estrita](docs/aw9620x-nx769j-source-review.md). Runtime divergente, sem instalação. / Runtime differs, no installation.

**Áudio e rede · nova rodada offline.** [Resultados, fontes e pendências](docs/offline-source-wave-2026-12-31.md). Nenhuma instalação nesta rodada. / No device installation.

**Módulos independentes · seis comparações adicionais.** [Resultados e fontes](docs/independent-strict-2026-12-30.md). Sem instalação. / No installation.

**Áudio · oito comparações offline adicionais.** [Resultados e fontes](docs/audio-strict-offline-2026-12-30.md). Sem instalação no aparelho. / No device installation.

**CoreSight STM · parcial / partial.** [29/29 funções e 26/26 KCFI coincidem](docs/coresight-stm-provider-review.md). O provedor STM permanece parcial. Sem instalação. / STM provider remains partial. No installation.

**Display Helper · parcial / partial.** [198/219 funções e 160/160 CRCs de exportação](docs/drm-display-helper-mixed-review.md). Sem instalação. / No installation.

**CoreSight dummy · offline.** [9/9 funções, KCFI e 29 CRCs coincidem](docs/coresight-dummy-prefix-source-abi.md). Sem instalação. / No installation.

**Índice estrito / Strict index.** [261 módulos com evidências de comparação](docs/strict-provider-upgrades.md), incluindo revalidações de módulos já contados. Sem instalação nesta rodada. / Includes revalidation of previously counted modules. No device installation.

**UFS Qualcomm · parcial / partial.** [Objeto ARM64 revisado](docs/ufs-qcom-source-review.md) com 174 nomes compartilhados, 104 funções brutas e 112 normalizadas coincidentes. Ligação, CRCs e hardware pendentes. Sem instalação. / Linking, CRCs and hardware remain unverified. No installation.

**Progresso offline / Offline progress.** 271 de 416 módulos passaram no critério de fontes e CRCs do [inventário](inventory/offline-progress.csv). Isso não comprova funcionamento integral no aparelho. [Rodada recente](docs/strict-provider-upgrades.md). / Hardware equivalence remains unverified.

**Provedores / Providers.** [Nove revisões estritas adicionais](docs/provider-revalidation-2026-12-31.md) documentam módulos já contados no inventário. Sem instalação. / No installation.

**SPS ativo.** [sps_drv](docs/sps-drv-device-preflight.md) passou no boot, vínculo e quatro casos AES. Retomada e uso de DMA em cada operação seguem sem comprovação. / Boot, binding and four AES cases passed.

**GSI.** [gsim](docs/gsim-source-abi.md) passou em 214/214 funções, 76 CRCs de importação e 81 exportações offline. Sem instalação. / No installation.

**QRTR.** [Seis fontes públicas revisadas](docs/qrtr-public-source-review-2026-12-31.md) ainda divergem nas importações. Sem instalação. / Six public sources still differ in imports. No installation.

**Rádio FM / FM radio.** [RTC6226](docs/radio-rtc6226-trial.md) está ativo com identidade Coding-BR e registro I²C confirmados. Sem sintonizador vinculado; recepção pendente. / Live and registered, reception unverified.

**Revisão adicional / Additional review.** [stub_dlkm](validation/stub-dlkm-strict-upgrade-candidate.json) passou em 4/4 funções e 5 CRCs. O [vídeo](docs/drm-display-helper-source-review-2026-12-31.md) permanece parcial. Sem instalação. / Video remains partial. No installation.

[Fontes e hashes do lote LLCC, PMU e componentes de sistema / LLCC, PMU and system source provenance](docs/offline-llcc-pmu-core-sources.md). Comparações offline, sem instalação. / Offline comparisons, no installation.

[Provedores reconstruídos e revisões estritas / Rebuilt providers and strict reviews](docs/strict-provider-upgrades.md). Comparação offline, sem instalação. / Offline comparison, no installation.

**Novas comparações offline / New offline comparisons.** [Provedores e módulos](docs/offline-provider-batch.md) · [Reconstrução offline de clk-qcom](docs/clk-qcom-lineage-probe.md). Sem instalação no aparelho / No device installation.

**Lote offline / Offline batch.** [79 candidatas com comparação normalizada e CRCs gerados de fonte](docs/source-abi-existing-candidate-batch.md). Sem instalação ou teste físico / No installation or physical test.

**zte_reboot_ext · parcial / partial.** [32/32 CRCs coincidem com Q6V5 reconstruído](docs/zte-reboot-ext-q6-rebuilt.md). 4.453 cenários emulados passaram. Runtime divergente, sem instalação. / Runtime differs. No installation.

**qcom_q6v5 · parcial / partial.** [47/47 CRCs de importação, 13/13 de exportação e KCFI coincidem](docs/qcom-q6v5-zlog-rebuilt.md). ZLOG recompilado sem ponte de metadados. Runtime divergente, sem instalação. / No installation.

**zlog_common · ABI reconstruída / rebuilt ABI.** [5/5 CRCs e prefixos KCFI coincidem sem sobrescrever metadados](docs/zlog-common-abi-rebuilt.md). Runtime divergente, sem instalação. / Runtime differs. No installation.

**zte_led · parcial / partial.** [61/62 CRCs originais coincidem com o ZLOG reconstruído](docs/zte-led-abi-rebuilt.md). O carregamento de firmware continua síncrono. Sem instalação. / Firmware loading remains synchronous. No installation.

**msm_show_resume_irq · parcial / partial.** [41 CRCs originais e seis adicionais gerados do kernel](docs/msm-show-resume-source-abi.md). 906 cenários emulados e 12 de ciclo de vida passaram. Runtime divergente, sem instalação. / Runtime differs. No installation.

**zte_charger_policy · parcial / partial.** [CRC de exportação e KCFI coincidem](docs/zte-charger-policy-protected-source-abi.md). Dependências ZTE geradas de fonte. Runtime divergente, sem instalação nesta revisão. / Runtime differs. No installation in this review.

**zte_misc protegido · parcial / protected partial.** [24 importações originais e 13 adicionais geradas do kernel](docs/zte-misc-protected-source-abi.md). Três exportações legadas coincidem e duas são novas. Sem instalação nesta revisão. / Three legacy exports match and two are new. No installation in this review.

**zte_power_supply · parcial / partial.** [Variante U30 reconstruída com 66 CRCs de importação e 28/28 exportações coincidentes](docs/zte-power-supply-u30-source-abi.md). Runtime divergente. Sem instalação nesta revisão. / Runtime differs. No installation in this review.

**zte_ir · correspondência offline / offline match.** [A variante NX769J coincide em 8/8 funções e 28 CRCs](docs/zte-ir-reconstruction.md), com runtime normalizado igual. Sem instalação nesta revisão. / No installation in this review.

**zte_imem_info · parcial / partial.** [12 CRCs de importação e a exportação coincidem](docs/zte-imem-info-source-abi.md). 33 cenários emulados sem diferenças observadas nas leituras. Runtime divergente. Sem instalação. / Runtime differs. No installation.

**zlog_common · parcial / partial.** [31 CRCs do kernel e um do provedor gerados de fonte](docs/zlog-common-source-abi.md). As cinco exportações ainda divergem. Sem instalação. / All five export CRCs differ. No installation.

**Sensor sensitivity · parcial / partial.** [19 CRCs originais gerados do kernel e 560 cenários de callbacks sem diferenças observadas](docs/zte-sensor-sensitivity-source-abi.md). O layout e o ciclo de vida ainda exigem revisão. Sem instalação. / Layout and lifecycle still need review. No installation.

**Watchdog Qualcomm · parcial / partial.** [qcom_soc_wdt e núcleo candidato](docs/qcom-soc-wdt-reconstruction.md) coincidem em 9/9 funções do módulo SoC; o núcleo passou emulação de bite e pet, com layout ainda divergente. / SoC matches 9/9 using candidate core CRCs. Sem instalação.

**Ramdisk reboot · parcial / partial.** [30 CRCs de importação, CRC de exportação e 1.464 casos emulados](docs/zte-ramdisk-reboot-reconstruction.md) coincidem. Layout divergente, sem instalação. / CRCs match; layout differs. No installation.

**Fontes ZTE em investigação / ZTE source leads.** [Cinco ensaios diagnósticos](docs/zte-source-leads.md) continuam divergentes. / Five diagnostic probes remain divergent.

**Qualcomm DCVS.** [69 funções e 95 CRCs coincidem offline](docs/qcom-dcvs-source-recovery.md). Sem instalação. / Offline comparison, uninstalled.

**Depuração de clocks / Clock debugging.** [Duas candidatas offline](docs/clock-debug-source-recovery.md) com provedor parcial, sem instalação. / Two offline candidates with a partial provider, uninstalled.

**Controladores de clock / Clock controllers.** [Nove candidatas comparadas offline](docs/clock-controller-source-batch.md) com `clk-qcom` parcial, sem instalação. / Nine offline candidates with a partial provider, uninstalled.

**TCSR Canoe.** [Comparação offline com provedor parcial](docs/tcsrcc-canoe-source-recovery.md), sem instalação. / Offline comparison with a partial provider, uninstalled.

**RPMh regulator.** [Candidato comparado offline](docs/rpmh-regulator-source-recovery.md), sem instalação. / Offline candidate, uninstalled.

**DCVS fast path.** [Candidato comparado offline](docs/dcvs-fp-source-recovery.md), sem instalação. / Offline candidate, uninstalled.

**Pinctrl Qualcomm / Qualcomm pinctrl.** [Quatro módulos comparados offline](docs/pinctrl-msm-source-recovery.md), sem instalação. / Four modules compared offline, uninstalled.

**Interconexão e RPMh / Interconnect and RPMh.** [Cinco módulos comparados offline com provedores de fonte](docs/icc-rpmh-source-recovery.md). Sem instalação ou teste no aparelho. / No device installation or testing.

**Clocks e estatísticas Qualcomm / Qualcomm clocks and statistics.** [Recuperação offline de `qcom_stats` e diagnóstico de `clk-qcom`](docs/clk-qcom-stats-recovery.md). O provedor de clocks permanece parcial. / The clock provider remains partial. Nenhuma instalação nesta rodada. / No installation in this round.

**Memória e Gunyah / Memory and Gunyah.** [Resultados e limites da comparação offline](docs/memory-source-batch.md). Resultados atualizados na [recuperação de CRCs do escalonador](docs/scheduler-kbuild-provider-recovery.md). Sem instalação ou teste no aparelho nesta rodada. / Scheduler CRC recovery and rebuilt dependency chain. No device installation or testing in this round.

**Instalação no NX809J / NX809J installation.** [Auditoria final de 29/12/2026 / Final audit](docs/installation-batch-20261229.md) · 252 ativos com identidade Coding-BR / 252 live with Coding-BR identity · 2 arquivos instalados sem carregamento / 2 files installed without loading.

**Reconstrução offline / Offline reconstruction.** [Índice dos 416 módulos](inventory/offline-progress.csv) · [Gunyah e SCM](docs/gunyah-source-batch.md) · [Minidump e dependentes](docs/minidump-source-batch.md) · [Auditoria Kbuild](docs/kbuild-crc-audit.md). A reconstrução completa permanece pendente. Nesta rodada não houve instalação ou teste no aparelho. / Full reconstruction remains pending. No device installation or testing in this round.


**Sete candidatas de vendor_dlkm / Seven vendor candidates.** [Resultados, dependências e fontes](docs/vendor-mixed-provider-batch.md). Sem instalação / No installation.

**Oito candidatas de sistema e energia / Eight system and power candidates.** [Comparações offline e fontes](docs/boot-small-source-batch.md). Sem instalação / No installation.

**IPC, AOSS e energia / IPC, AOSS and power.** [Cinco candidatas com dependências parciais e diagnóstico de stats](docs/qualcomm-partial-providers.md). Sem instalação / No installation.

**Qualcomm · Comparação offline com dependências parciais / Offline comparison with partial providers.** [Quatro candidatas e duas investigações de provedores](docs/qualcomm-partial-providers.md). Os resultados posteriores de SCM e regmap estão no painel de reconstrução offline. Nada foi instalado / No installation.

**Socinfo.** [67/67 funções e 31/31 CRCs de importação](references/nx809j-boot-candidates/socinfo.json) coincidem offline. Sem instalação / No installation.

**SCSI e UFS / SCSI and UFS.** [Quatro candidatas e auditoria de CRCs do Kbuild](docs/kbuild-crc-audit.md) concluídas offline. Sem instalação / No installation.

**stub-regulator · Comparação offline / Offline comparison.** [13/13 funções e 12/12 CRCs de importação](validation/boot-stub-regulator-candidate.json) coincidem. Depende de `debug-regulator`. Sem instalação / No installation.

**Logbuf · Provedor parcial / Partial provider.** [Duas candidatas coincidem offline](docs/logbuf-source-reconstruction.md) em funções e CRCs de importação. O provedor `minidump` permanece parcial. Sem instalação / No installation.

**QSEECom e DMA offline.** [qseecom_proxy e msm_dma_iommu_mapping](docs/boot-qseecom-dma-reconstruction.md) coincidem em funções e CRCs. Sem assinatura ou instalação / Unsigned and uninstalled.

**Três candidatas adicionais / Three additional candidates.** [qnoc-qos, debug_symbol e icc-clk](docs/boot-qnoc-debug-icc-reconstruction.md) coincidem em funções, seções e CRCs. Sem assinatura ou instalação / Unsigned and uninstalled.

**Três candidatas offline / Three offline candidates.** [NVMEM SDAM](docs/nvmem-spmi-sdam-reconstruction.md) coincide em 5/5 funções e 12/12 CRCs. [Hardware spinlock](docs/qcom-hwspinlock-reconstruction.md) coincide em 6/6 e 17/17. [Reboot reason](docs/qcom-reboot-reason-reconstruction.md) coincide em 5/5 e 9/9 após recuperar duas entradas da tabela original. Sem assinatura ou instalação / Unsigned and uninstalled.

**gh_mem_notifier · comparação offline aprovada / offline match.** [5/5 funções, 6/6 CRCs de importação e 2/2 de exportação](docs/gh-mem-notifier-reconstruction.md). Provedor conferido por sondagem e módulo original. Sem instalação / Provider checked by source probe and stock module. No installation.

**deferred-free-helper · comparação offline parcial / partial offline comparison.** [6/6 funções e 18/18 CRCs coincidem](docs/deferred-free-helper-reconstruction.md). Um CRC do escalonador usa o valor original por divergência na fonte local. Sem instalação / One scheduler CRC uses the stock value because the local source differs. No installation.

**gh_msgq · comparação offline aprovada / offline match.** [13/13 funções, 24/24 CRCs de importação e 7/7 de exportação](docs/gh-msgq-reconstruction.md). Sem assinatura ou teste no aparelho / Unsigned and untested on the device.

**qcom_ipc_logging · comparação offline aprovada / offline match.** [31/31 funções, 49/49 CRCs de importação e 20/20 de exportação](docs/qcom-ipc-logging-reconstruction.md). Candidata sem assinatura, sem teste no aparelho. / Unsigned and untested on the device.

**Inventário ampliado / Expanded inventory.** [416 módulos distintos nas coletas originais / distinct modules in the stock snapshots](docs/stock-boot-provider-index.md), incluindo 111 exclusivos de vendor_boot / including 111 boot-only modules. A reconstrução de todos permanece pendente / Full reconstruction remains pending.

**Provedores offline.** [Lote de objetos do kernel](docs/kernel-provider-batch.md) compara CRCs calculados de fontes com as importações dos módulos. Uma alternativa QMI reproduziu 10 CRCs divergentes da árvore local. A candidata [qcom_spss](docs/qcom-spss-reconstruction.md) usa 41 CRCs do lote e seis de provedores Qualcomm compilados. `qmp_get` permanece inferido. Nenhum módulo foi instalado. / No modules were installed.


**qca_cld3_peach_v2 · ativo em teste / live in trial.** A [v10](docs/qcacld3-chain-mask-v10.md) assinada Coding-BR passou no boot, reconexão e transferência em 5 GHz. Os 595 CRCs de importação coincidem. A equivalência integral permanece sem comprovação. / Signed v10 passed selected Wi-Fi checks. Full equivalence remains unproven.

**Pilha Wi-Fi · ABI revisada offline / Offline ABI review.** [cfg80211 e mac80211](docs/wireless-stack-review.md) coincidem em 161/161 e 142/142 CRCs de exportação. A candidata mac80211 usa um símbolo adicional conferido no provedor original. O funcionamento no aparelho ainda não foi testado. / Device behavior remains untested.

**Wi-Fi · revisão em andamento / review in progress.** O [teste WMI](docs/qcacld3-review.md) confirmou a decisão local para booleanos e ponteiros nulos. O [MHI público](docs/mhi-wifi-review.md) compilou offline com diferenças de ABI. O Wi-Fi segue com o módulo stock ativo na sondagem. Nenhum candidato foi instalado. / Both candidates remain partial.

**cnss2 · comparação offline aprovada / offline comparison passed.** [511/511 funções normalizadas e 450/450 CRCs](docs/cnss2-review.md) coincidem. Duas compilações limpas coincidiram. O aparelho foi sondado apenas para leitura. A candidata não foi assinada nem instalada, e o Wi-Fi real permanece sem teste. / The candidate is unsigned and was not installed. Physical Wi-Fi remains untested.

**pm_debug · ensaio no aparelho / device trial.** [Boot e identidade confirmados](docs/pm-debug-device-trial.md). Os 18.382 cenários simulados passaram. Suspensão, eventos de rede e concorrência permanecem sem teste. / Suspend, network events and concurrency remain untested.

**fp_goodix candidato offline / offline candidate.** [30/30 funções presentes, 25/30 idênticas em bytes brutos](docs/fp-goodix-review.md), 74/74 CRCs de importação e 23/23 etiquetas KCFI. O sensor real permanece sem teste. / The physical sensor remains untested.

**pci-msm-drv · revisão offline / offline review.** [27 verificações normalizadas anteriores passaram](docs/pci-msm-drv-review.md). Com a configuração do aparelho, 189/189 CRCs do kernel e o CRC SSR foram regenerados. Duas ligações diagnósticas idênticas passaram em 27 verificações normalizadas e 512 casos simulados. Três atribuições IPC continuam inferidas. O `vermagic` difere e o PCIe físico permanece sem teste. / Diagnostic links reproduced. Vermagic differs and physical PCIe is untested.

**icnss2 · comparação offline aprovada / offline comparison passed.** [238/238 funções e 358 CRCs](docs/icnss2-review.md) coincidem. A comparação normalizada passou em duas compilações reproduzíveis. O Wi-Fi real permanece sem teste. / Physical Wi-Fi remains untested.

**wcd_usbss_i2c · ativo no aparelho / live on device.** [Ensaio](docs/wcd-usbss-i2c-device-trial.md) confirmou boot, identidade Coding-BR, vínculo I²C e USB de dados conectado. A alimentação USB aparece online. O usuário confirmou áudio e carga. Troca de papéis e suspensão permanecem sem teste. / Audio and charging were user-confirmed.

**qpace_drv · ativo no aparelho / live on device.** [Boot, identidade Coding-BR e vínculo de plataforma confirmados](docs/qpace-drv-device-trial.md). O uso real do acelerador permanece sem comprovação. / Hardware data-path use remains unverified.

**snd-usb-audio-qmi · ativo no aparelho / live on device.** [Boot, identidade Coding-BR e vínculo conferidos](docs/snd-usb-audio-qmi-device-trial.md). O áudio USB real permanece sem teste. / Real USB audio remains unverified.

**aw86320 parcial / partial.** [2.084 cenários simulados e 23/23 etiquetas KCFI](docs/aw86320-core-review.md) coincidem. A equivalência integral e o hardware permanecem pendentes. / Full equivalence and hardware remain unverified.

**zlog_exception · parcial.** [28 CRCs do kernel e a exportação coincidem](docs/zlog-exception-source-abi.md). Sem instalação nesta revisão. / Partial offline review.

**kmparam · correspondência offline.** [13/13 funções](docs/kmparam-reconstruction.md), 6/6 CRCs de importação e 11/11 de exportação coincidem. Sem teste físico. / Offline match, hardware untested.

**zte_reboot_ext parcial.** [8/14 funções](docs/zte-reboot-ext-partial.md) coincidem em bytes e 4.453 cenários simulados passaram. A equivalência integral permanece pendente. / Partial, with full equivalence pending.

**gpio_keys_nubia · ativo em ensaio / live in trial.** [56.592 cenários simulados](docs/gpio-keys-nubia-review.md) coincidiram nos campos observados, com 64/64 CRCs e 21/21 etiquetas KCFI. [Boot, identidade e chave Game Space validados](docs/gpio-keys-nubia-device-trial.md). Despertar e equivalência integral permanecem sem validação. / Boot, identity and Game Space switch verified; wakeup and full equivalence remain unverified.

**nubia_hw_version · ativo no aparelho / live on device.** [Boot, identidade e quatro atributos da placa confirmados](docs/nubia-hw-version-device-trial.md). A precisão independente dos GPIOs e a concorrência permanecem sem teste. / Independent GPIO accuracy and concurrency remain unverified.

**AWP1921 parcial.** [1.064 cenários simulados e 85 de diagnósticos](docs/awp1921-review.md), 35/35 CRCs de importação e 14/14 etiquetas KCFI coincidem. Apenas 2/21 funções coincidem em bytes. Hardware pendente. Nada foi instalado. / Partial, with ten documented safety differences.

**Repetidor eUSB2 parcial.** [2.929 cenários simulados](docs/repeater-eusb2-review.md) coincidiram. Os 44 CRCs de importação e dois de três de exportação conferem. A integração real permanece pendente. Nada foi instalado. / Partial, with one export CRC and real integration pending.

**st54jnfc parcial.** [14.808 cenários simulados](docs/st54jnfc-review.md) coincidiram e 54 CRCs compartilhados conferem. A equivalência integral e o hardware permanecem sem validação. Nada foi instalado. / Partial, with full equivalence and hardware unverified.

**st54jese parcial.** [Comparações e correções offline](docs/st54jese-review.md) cobrem alimentação, SPI, ioctl e ciclo de vida. A candidata trata falhas e libera GPIOs. 49 CRCs coincidem, com um import adicional. Hardware pendente. Nada foi instalado. / Partial, with hardware unverified.

**soc_fan · ativo no aparelho / live on device.** O [ensaio após reinstalação](docs/soc-fan-owned-trial.md) confirmou boot, identidade Coding-BR e vínculo. O usuário confirmou rotação no nível 2. RPM e desempenho térmico permanecem sem medição. / Rotation was user-confirmed.

**ftmmod parcial.** [768 cenários de comportamento e diagnósticos](docs/ftmmod-review.md) coincidiram após corrigir o tamanho do buffer SCM. 16/16 CRCs e 9/9 etiquetas KCFI conferem. Hardware pendente. Nada foi instalado. / Partial, with firmware and hardware unverified.

**zlog_test parcial.** [960 sequências simuladas](docs/zlog-test-review.md) coincidiram. A integração com zte_misc e o ciclo de vida das filas permanecem pendentes. Nada foi instalado. / Partial, with integration and workqueue lifetime under review.

**Nubia hardware version · ensaio no aparelho / device trial.** [Boot, identidade e atributos da placa confirmados](docs/nubia-hw-version-device-trial.md). Os 8.545 cenários simulados passaram e o CRC RF coincide. A equivalência integral permanece sem comprovação. / Full equivalence remains unproven.


**ADSP sleep monitor offline.** [9.184 casos simulados](docs/adsp-sleepmon-review.md) coincidiram e a sondagem SMEM reproduziu o CRC original. A origem do provedor permanece inferida. Nada foi instalado. / The SMEM probe reproduced the stock CRC. Provider ownership remains inferred.

**Dezenove candidatas Qualcomm e periféricos.** [Comparação offline](docs/qcom-batch-reconstruction.md) concluída. Doze permanecem com revisão de ABI pendente. Nada foi instalado.

**Auxiliares Qualcomm offline.** [Quatro candidatas](docs/qcom-helpers-reconstruction.md) coincidem nas comparações. DCC e VA Minidump mantêm revisão de ABI pendente. Nada foi instalado.

**CoreSight e MPAM offline.** [Cinco candidatas](docs/extended-reconstruction.md) foram comparadas. TMC mantém uma revisão de ABI pendente. Nada foi instalado.

**Quatro candidatas de exibição e diagnóstico.** [Relatório offline](docs/display-debug-reconstruction.md) cobre LT9611UXC, SPMI, configuração térmica e EUD. EUD tem revisão de ABI pendente. Nada foi instalado.

**Auxiliares do sistema offline.** [hung_task_enh e qcom_ramdump](docs/system-helpers-reconstruction.md) coincidem em 6/6 e 8/8 funções e 22/22 e 35/35 CRCs. Nada foi instalado.

**BCL SoC offline.** [bcl_soc](docs/bcl-soc-legacy-reconstruction.md) coincide em 10/10 funções e 20/20 CRCs após adaptar o cabeçalho térmico. Nada foi instalado.

**CoreSight TPDA offline.** [coresight-tpda](docs/core-thermal-reconstruction.md) coincide em 29/29 funções e 34/34 CRCs. Nada foi instalado.

**CoreSight e térmica offline.** [coresight-tgu e qcom-spmi-temp-alarm](docs/core-thermal-reconstruction.md) coincidem em 9/9 e 20/20 funções e 17/17 e 27/27 CRCs. Nada foi instalado.

**GSI preparado para ensaio.** [gsim](docs/gsim-device-preflight.md) passou na comparação estática e na sondagem de identidade do original. As imagens locais foram verificadas. Nenhuma partição foi gravada.

**Touchscreen em reconstrução.** A desconexão e a falha da fila passaram em 1.932 casos simulados. O conjunto soma 421.003 verificações offline. O layout das filas foi conferido no BTF do aparelho. O [relatório](docs/zte-tpd-reconstruction.md) registra as limitações. O driver não foi instalado.

Na etapa anterior, a leitura e a escrita brutas passaram em 23.040 casos simulados. O total é de 49.367 verificações.  O [zte_tpd](docs/zte-tpd-reconstruction.md) passou em 499 comparações de toque, 182 testes do observador da bateria, 3 testes de filas, 94 ensaios SPI, 911 ensaios TouchComm v1, 1.728 combinações de limites e 812 ensaios de controle e reinício em ARM64, 11 comparações de inicialização, 138 cenários de energia e 13 critérios de layout ELF. Os cinco CRCs de exportação coincidem. A compilação rigorosa ainda falha. O NX809J segue com o touchscreen original.

**Quatro correções verificadas offline.** Os quatro módulos somam 47/47 funções idênticas, 95/95 CRCs de importação e 2.497 cenários ARM64 aprovados. O NX809J continua usando os quatro originais. [Fontes SM8850 e reprodução](references/oneplus-sm8850-recovery/SOURCE.md) · [Inventário de 305 módulos](inventory/reconstruction-status.md).

[qti_dynamic_hw_trip](docs/qti-dynamic-hw-trip-reconstruction.md) · [qcom_voltage_adj](docs/qcom-voltage-adj-reconstruction.md) · [leds-qcom-lpg](docs/leds-qcom-lpg-reconstruction.md) · [qcom_edac](docs/qcom-edac-reconstruction.md)

**Memória offline.** [mem-offline](docs/mem-offline-reconstruction.md). Nenhum módulo instalado.

**QFPROM offline.** [nvmem_qfprom](docs/nvmem-qfprom-reconstruction.md). Nenhum módulo instalado.

**CNSS offline.** [cnss_prealloc](docs/cnss-prealloc-reconstruction.md). **ABI do notificador conferida.** [qti_amoled_ecm](docs/qti-amoled-ecm-reconstruction.md). Nenhum foi instalado.

**`heap_mem_ext_v01` Coding-BR ativo.** [Boot, identidade e vínculo com o consumidor aprovados](docs/heap-mem-ext-v01-device-trial.md). A troca de mensagens QMI permanece sem teste físico.

**`qcom-pmic-ecid` Coding-BR ativo.** [Boot, identidade e dez atributos conferidos](docs/qcom-pmic-ecid-managed-device-trial.md).

**Dois candidatos offline.** [rdbg](docs/rdbg-reconstruction.md) · [leds-qpnp-vibrator-ldo](docs/leds-qpnp-vibrator-ldo-reconstruction.md). Nenhum foi instalado.

**Sete candidatos offline.** Comparações e assinaturas locais verificadas. [phy-qcom-emu](docs/phy-qcom-emu-reconstruction.md) · [qcom_dynamic_ramoops](docs/qcom-dynamic-ramoops-reconstruction.md) · [qcom-pmic-ecid](docs/qcom-pmic-ecid-reconstruction.md) · [llcc_heuristics](docs/llcc-heuristics-reconstruction.md) · [msm_sharedmem](docs/msm-sharedmem-reconstruction.md) · [qcom-i2c-pmic](docs/qcom-i2c-pmic-reconstruction.md) · [qcom-amoled-regulator](docs/qcom-amoled-regulator-reconstruction.md). Nenhum foi instalado.

[Pesquisa nas árvores públicas](references/nx809j-public-tree-review/SOURCE.md).

**Regulador offline.** [qti-fixed-regulator](docs/qti-fixed-regulator-reconstruction.md).

**CDSP offline.** [cdsprm](docs/cdsprm-reconstruction.md).

[Pesquisa de fontes antigas e ensaios](references/nx809j-legacy-source-review/SOURCE.md).

**GLINK SPSS offline.** [qcom_glink_spss](docs/qcom-glink-spss-reconstruction.md).

**Controle térmico offline.** [qti_cpufreq_cdev](docs/qti-cpufreq-cdev-reconstruction.md).

**Controle térmico offline.** [qti_userspace_cdev](docs/qti-userspace-cdev-reconstruction.md).

**CPU hotplug offline.** [cpu_hotplug](docs/cpu-hotplug-reconstruction.md).

**LPASS RX offline.** [lpass_cdc_rx_macro_dlkm](docs/lpass-cdc-rx-macro-dlkm-reconstruction.md).

**Monitoramento offline.** [hwmon](docs/hwmon-reconstruction.md).

**Codec WCD offline.** [wcd9xxx_dlkm](docs/wcd9xxx-dlkm-reconstruction.md).

**Detecção de fones offline.** [mbhc_dlkm](docs/mbhc-dlkm-reconstruction.md).

**Sete candidatos de áudio offline.** [lpass_bt_swr_dlkm](docs/lpass-bt-swr-dlkm-reconstruction.md) · [swr_haptics_dlkm](docs/swr-haptics-dlkm-reconstruction.md) · [swr_ctrl_dlkm](docs/swr-ctrl-dlkm-reconstruction.md) · [qmp_dlkm](docs/qmp-dlkm-reconstruction.md) · [simple_amp_dlkm](docs/simple-amp-dlkm-reconstruction.md) · [spf_core_dlkm](docs/spf-core-dlkm-reconstruction.md) · [lpass_cdc_dlkm](docs/lpass-cdc-dlkm-reconstruction.md).

[Candidatos pendentes e fontes consultadas](references/nx809j-offline-round-review/SOURCE.md).

**Quatro módulos LPASS offline.** [TX](docs/lpass-cdc-tx-macro-dlkm-reconstruction.md) · [VA](docs/lpass-cdc-va-macro-dlkm-reconstruction.md) · [WSA](docs/lpass-cdc-wsa-macro-dlkm-reconstruction.md) · [WSA2](docs/lpass-cdc-wsa2-macro-dlkm-reconstruction.md).

**Memória e codec offline.** [audpkt_ion_dlkm](docs/audpkt-ion-dlkm-reconstruction.md) · [wcd939x_dlkm](docs/wcd939x-dlkm-reconstruction.md).

**Codecs offline.** [wcd938x_dlkm](docs/wcd938x-dlkm-reconstruction.md) · [wcd9378_dlkm](docs/wcd9378-dlkm-reconstruction.md).

**Amplificadores offline.** [wsa884x_dlkm](docs/wsa884x-dlkm-reconstruction.md) · [wsa883x_dlkm](docs/wsa883x-dlkm-reconstruction.md).

**Pacotes de áudio offline.** [audio_pkt_dlkm](docs/audio-pkt-dlkm-reconstruction.md).

**Dois candidatos de áudio offline.** [q6_notifier_dlkm](docs/q6-notifier-dlkm-reconstruction.md) · [pinctrl_lpi_dlkm](docs/pinctrl-lpi-dlkm-reconstruction.md).

**Novo candidato de áudio offline.** Comparações e assinatura verificadas. [audio_prm_dlkm](docs/audio-prm-dlkm-reconstruction.md).

**Novo candidato GPR offline.** Comparações e assinatura verificadas. [gpr_dlkm](docs/gpr-dlkm-reconstruction.md).

**Dois candidatos RMNET offline.** Comparações e assinaturas verificadas. [rmnet_wlan](docs/rmnet-wlan-reconstruction.md) ·  [rmnet_shs](docs/rmnet-shs-reconstruction.md).

**Novo candidato RMNET offline.** Comparações e assinaturas verificadas. [rmnet_mem](docs/rmnet-mem-reconstruction.md).

**Três candidatos RMNET offline.** Comparações e assinaturas verificadas. [rmnet_aps](docs/rmnet-aps-reconstruction.md) ·  [rmnet_offload](docs/rmnet-offload-reconstruction.md) ·  [rmnet_perf](docs/rmnet-perf-reconstruction.md).

**Dois candidatos RMNET offline.** Comparações e assinaturas verificadas. [rmnet_sch](docs/rmnet-sch-reconstruction.md) · [rmnet_perf_tether](docs/rmnet-perf-tether-reconstruction.md).

**Novo candidato MMRM offline.** `msm-mmrm` passou nas comparações locais e na verificação de assinatura. [Reconstrução](docs/msm-mmrm-reconstruction.md).

**Novo candidato CNSS IPC offline.** `cnss_plat_ipc_qmi_svc` passou nas comparações e na verificação de assinatura. [Reconstrução](docs/cnss-plat-ipc-qmi-svc-reconstruction.md).

**Novo candidato WLAN offline.** `wlan_firmware_service` passou nas comparações locais e na verificação de assinatura. [Reconstrução](docs/wlan-firmware-service-reconstruction.md).

**Quatro candidatos offline.** Comparações e assinaturas verificadas. Nenhum foi instalado. [smem-mailbox](docs/smem-mailbox-reconstruction.md) · [cnss_nl](docs/cnss-nl-reconstruction.md) · [cnss_utils](docs/cnss-utils-reconstruction.md) · [qbt_handler](docs/qbt-handler-reconstruction.md).

**`qcom_pdr_msg` Coding-BR ativo.** [Boot, identidade e dependentes conferidos](docs/qcom-pdr-msg-device-trial.md). As transações QMI permanecem sem teste.

**`stub_dlkm` Coding-BR ativo.** [Boot, identidade e ALSA conferidos](docs/stub-dlkm-device-trial.md). O áudio físico permanece sem teste.

**Três candidatos de áudio offline.** Comparações locais e assinaturas verificadas. Nenhum foi instalado. [wcd938x_slave_dlkm](docs/wcd938x-slave-dlkm-reconstruction.md) · [wcd9378_slave_dlkm](docs/wcd9378-slave-dlkm-reconstruction.md) · [stub_dlkm](docs/stub-dlkm-reconstruction.md).

**Novo candidato USB offline.** `redriver` passou nas comparações selecionadas e na verificação de assinatura. [Reconstrução](docs/redriver-reconstruction.md).

**Novo candidato USB offline.** `repeater` passou nas comparações selecionadas e na verificação de assinatura. [Reconstrução](docs/repeater-reconstruction.md).


[Estado da reconstrução dos 305 módulos](inventory/reconstruction-status.md) · [CSV](inventory/reconstruction-status.csv).

**Novo candidato SoundWire offline.** `swr_dlkm` passou nas comparações selecionadas e na verificação de assinatura. O hardware permanece sem teste. [Reconstrução](docs/swr-dlkm-reconstruction.md).


**Novo candidato ADSP offline.** `adsp_loader_dlkm` passou nas comparações selecionadas e na verificação de assinatura. O aparelho permanece sem alterações. [Reconstrução](docs/adsp-loader-dlkm-reconstruction.md) · [Revisão em lote](references/nx809j-batch-review/SOURCE.md).


[Revisão adicional de fontes e tentativas](references/nx809j-additional-review/SOURCE.md).

**Dois novos candidatos de áudio offline.** `hdmi_dlkm` e `swr_dmic_dlkm` passaram nas comparações selecionadas e na verificação de assinatura. Nenhum foi instalado. [HDMI](docs/hdmi-dlkm-reconstruction.md) · [SWR DMIC](docs/swr-dmic-dlkm-reconstruction.md).


**Dois novos candidatos Qualcomm offline.** `qcrypto-msm_dlkm` e `qrng_dlkm` passaram nas comparações selecionadas e na verificação de assinatura. O hardware permanece sem teste. [QCrypto](docs/qcrypto-msm-dlkm-reconstruction.md) · [QRNG](docs/qrng-dlkm-reconstruction.md).

**Dois candidatos de áudio offline.** `snd_event_dlkm` e `wcd939x_slave_dlkm` passaram nas comparações selecionadas e na verificação de assinatura. Nenhum foi instalado. [Eventos](docs/snd-event-dlkm-reconstruction.md) · [PDR](docs/q6-pdr-dlkm-reconstruction.md) · [WCD939x](docs/wcd939x-slave-dlkm-reconstruction.md) · [Índice de funções](references/nx809j-function-index/SOURCE.md).

**Dois candidatos offline do fornecedor.** `sync_fence` e `sdca_registers_dlkm` passaram nas comparações selecionadas e na verificação de assinatura. Nenhum foi instalado. [Sync](docs/sync-fence-reconstruction.md) · [SDCA](docs/sdca-registers-dlkm-reconstruction.md) · [SmartPA](docs/smartpa-stat-dlkm-reconstruction.md) · [Pesquisa](references/nx809j-vendor-build-review/SOURCE.md).

**Três novos candidatos offline.** `pinctrl-spmi-mpp`, `qcom-pon` e `qcom_smd` passaram nas comparações locais selecionadas e na verificação de assinatura. Nenhum foi instalado. [MPP](docs/pinctrl-spmi-mpp-reconstruction.md) · [PON](docs/qcom-pon-reconstruction.md) · [SMD](docs/qcom-smd-reconstruction.md) · [Fontes revisadas](references/nx809j-kbuild-review/SOURCE.md).



**panel_event_notifier Coding-BR ativo.** [Boot e identidade conferidos](docs/panel-event-notifier-device-trial.md). A entrega real de eventos do painel permanece sem teste.

**q6_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/q6-dlkm-device-trial.md). A entrega de notificações e a saída de áudio permanecem sem teste.

**snd_event_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/snd-event-dlkm-device-trial.md). A saída física de áudio permanece sem teste.

**sdca_registers_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/sdca-registers-dlkm-device-trial.md). A leitura e escrita dos registradores SDCA permanecem sem teste físico.

**cnss_nl Coding-BR ativo.** [Boot e identidade conferidos](docs/cnss_nl-device-trial.md). O tráfego Wi-Fi e as mensagens netlink permanecem sem teste funcional.

**qcom_pd_mapper Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-pd-mapper-device-trial.md). A comunicação com os domínios de proteção não foi exercitada.

**sync_fence Coding-BR ativo.** [Boot e identidade conferidos](docs/sync-fence-device-trial.md). A espera por fences e a carga gráfica não foram exercitadas.

**governor_gpubw_mon Coding-BR ativo.** [Boot e identidade conferidos](docs/governor-gpubw-mon-device-trial.md). A votação de largura de banda da GPU permanece sem teste funcional.

**cnss_prealloc Coding-BR ativo.** [Boot e identidade conferidos](docs/cnss_prealloc-device-trial.md). A alocação de memória sob carga Wi-Fi permanece sem teste.

**qmi_helpers Coding-BR ativo.** [Boot e identidade conferidos](docs/qmi-helpers-device-trial.md). A comunicação QMI real e a concorrência permanecem sem teste.

**rmnet_sch Coding-BR ativo.** [Boot e identidade conferidos](docs/rmnet_sch-device-trial.md). O tráfego e a seleção de filas não foram exercitados.

**rmnet_perf_tether Coding-BR ativo.** [Boot e identidade conferidos](docs/rmnet_perf_tether-device-trial.md). O caminho de desempenho de rede não foi medido sob tráfego.

**cnss_utils Coding-BR ativo.** [Boot e identidade conferidos](docs/cnss_utils-device-trial.md). As operações de rádio e os eventos de firmware não foram exercitados de forma dedicada.

**rmnet_offload Coding-BR ativo.** [Boot e identidade conferidos](docs/rmnet_offload-device-trial.md). O encaminhamento e a aceleração sob tráfego ainda precisam de teste dedicado.

**rmnet_perf Coding-BR ativo.** [Boot e identidade conferidos](docs/rmnet_perf-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**rmnet_wlan Coding-BR ativo.** [Boot e identidade conferidos](docs/rmnet_wlan-device-trial.md). O caminho WLAN sob tráfego exige teste dedicado.

**rmnet_mem Coding-BR ativo.** [Boot e identidade conferidos](docs/rmnet_mem-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**cnss_plat_ipc_qmi_svc Coding-BR ativo.** [Boot e identidade conferidos](docs/cnss_plat_ipc_qmi_svc-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qrtr-mhi Coding-BR ativo.** [Boot e identidade conferidos](docs/qrtr-mhi-device-trial.md). O transporte MHI sob carga exige teste dedicado.

**mhi_dev_uci Coding-BR ativo.** [Boot e identidade conferidos](docs/mhi-dev-uci-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qbt_handler Coding-BR ativo.** [Boot e identidade conferidos](docs/qbt_handler-device-trial.md). O funcionamento do transporte Bluetooth exige teste dedicado.

**msm_ext_display Coding-BR ativo.** [Boot e identidade conferidos](docs/msm-ext-display-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**leds-qcom-lpg Coding-BR ativo.** [Boot e identidade conferidos](docs/leds-qcom-lpg-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom_dynamic_ramoops Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom_dynamic_ramoops-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti_userspace_cdev Coding-BR ativo.** [Boot e identidade conferidos](docs/qti_userspace_cdev-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**llcc_heuristics Coding-BR ativo.** [Boot e identidade conferidos](docs/llcc_heuristics-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**tmecom-intf_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/tmecom-intf-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**adsp_loader_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/adsp-loader-dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**audio_prm_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/audio_prm_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**audpkt_ion_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/audpkt_ion_dlkm-device-trial.md). A comunicação com o DSP exige teste dedicado.

**cdsprm Coding-BR ativo.** [Boot e identidade conferidos](docs/cdsprm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**lpass_bt_swr_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/lpass_bt_swr_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**lpass_cdc_rx_macro_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/lpass_cdc_rx_macro_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**spf_core_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/spf_core_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**swr_ctrl_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/swr_ctrl_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wcd9378_slave_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/wcd9378_slave_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wcd938x_slave_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/wcd938x_slave_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wcd939x_slave_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/wcd939x-slave-dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**audio_pkt_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/audio_pkt_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**cpu_hotplug Coding-BR ativo.** [Boot e identidade conferidos](docs/cpu_hotplug-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**ddr_cdev Coding-BR ativo.** [Boot e identidade conferidos](docs/ddr-cdev-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**leds-qpnp-vibrator-ldo Coding-BR ativo.** [Boot e identidade conferidos](docs/leds-qpnp-vibrator-ldo-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**mbhc_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/mbhc_dlkm-device-trial.md). A detecção física de acessórios e botões exige teste dedicado.

**nvmem_qfprom Coding-BR ativo.** [Boot e identidade conferidos](docs/nvmem_qfprom-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**pcie-pdc Coding-BR ativo.** [Boot e identidade conferidos](docs/pcie-pdc-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**phy-qcom-emu Coding-BR ativo.** [Boot e identidade conferidos](docs/phy-qcom-emu-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom-amoled-regulator Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-amoled-regulator-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom-i2c-pmic Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-i2c-pmic-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom-pon Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-pon-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom-rng Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-rng-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom_edac Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-edac-device-trial.md). A resposta a eventos de erro de memória exige teste dedicado.

**qcom_fdcvs Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-fdcvs-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom_glink_spss Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom_glink_spss-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom_smd Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-smd-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom_voltage_adj Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-voltage-adj-device-trial.md). A resposta de ajuste de tensão sob carga exige teste dedicado.

**qti-fixed-regulator Coding-BR ativo.** [Boot e identidade conferidos](docs/qti-fixed-regulator-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti-glink-adc Coding-BR ativo.** [Boot e identidade conferidos](docs/qti-glink-adc-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti-ocp-notifier Coding-BR ativo.** [Boot e identidade conferidos](docs/qti-ocp-notifier-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti_devfreq_cdev Coding-BR ativo.** [Boot e identidade conferidos](docs/qti-devfreq-cdev-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti_dynamic_hw_trip Coding-BR ativo.** [Boot e identidade conferidos](docs/qti-dynamic-hw-trip-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti_thermal_vendor_hooks Coding-BR ativo.** [Boot e identidade conferidos](docs/qti-thermal-vendor-hooks-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**rdbg Coding-BR ativo.** [Boot e identidade conferidos](docs/rdbg-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**redriver Coding-BR ativo.** [Boot e identidade conferidos](docs/redriver-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**repeater Coding-BR ativo.** [Boot e identidade conferidos](docs/repeater-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**gpr_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/gpr_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**hdmi_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/hdmi-dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**hwmon Coding-BR ativo.** [Boot e identidade conferidos](docs/hwmon-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**lpass_cdc_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/lpass_cdc_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**lpass_cdc_tx_macro_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/lpass_cdc_tx_macro_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**lpass_cdc_va_macro_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/lpass_cdc_va_macro_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**lpass_cdc_wsa2_macro_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/lpass_cdc_wsa2_macro_dlkm-device-trial.md). A operação física do áudio exige teste dedicado.

**lpass_cdc_wsa_macro_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/lpass_cdc_wsa_macro_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**mem-offline Coding-BR ativo.** [Boot e identidade conferidos](docs/mem-offline-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**mhi_dev_satellite Coding-BR ativo.** [Boot e identidade conferidos](docs/mhi-dev-satellite-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**microdump_collector Coding-BR ativo.** [Boot e identidade conferidos](docs/microdump-collector-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**msm-mmrm Coding-BR ativo.** [Boot e identidade conferidos](docs/msm-mmrm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**msm_sharedmem Coding-BR ativo.** [Boot e identidade conferidos](docs/msm_sharedmem-device-trial.md). O acesso à memória compartilhada exige teste dedicado.

**phy-qcom-eusb2-repeater Coding-BR ativo.** [Boot e identidade conferidos](docs/phy-qcom-eusb2-repeater-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**pinctrl-spmi-mpp Coding-BR ativo.** [Boot e identidade conferidos](docs/pinctrl-spmi-mpp-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**pinctrl_lpi_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/pinctrl_lpi_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**q6_notifier_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/q6_notifier_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcrypto-msm_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/qcrypto-msm-dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qmp_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/qmp_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qrng_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/qrng-dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti_cpufreq_cdev Coding-BR ativo.** [Boot e identidade conferidos](docs/qti_cpufreq_cdev-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti_qmi_cdev Coding-BR ativo.** [Boot e identidade conferidos](docs/qti-qmi-cdev-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti_qmi_sensor_v2 Coding-BR ativo.** [Boot e identidade conferidos](docs/qti-qmi-sensor-v2-device-trial.md). A leitura de sensores exige teste físico dedicado.

**rmnet_aps Coding-BR ativo.** [Boot e identidade conferidos](docs/rmnet_aps-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**rmnet_shs Coding-BR ativo.** [Boot e identidade conferidos](docs/rmnet_shs-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**simple_amp_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/simple_amp_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**smem-mailbox Coding-BR ativo.** [Boot e identidade conferidos](docs/smem-mailbox-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**swr_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/swr-dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**swr_dmic_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/swr-dmic-dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**swr_haptics_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/swr_haptics_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wcd9378_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/wcd9378_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wcd938x_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/wcd938x_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wcd939x_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/wcd939x_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wcd9xxx_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/wcd9xxx_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wsa883x_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/wsa883x_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wsa884x_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/wsa884x_dlkm-device-trial.md). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**bcl_soc Coding-BR ativo.** [Boot e identidade conferidos](docs/bcl-soc-device-trial.md). Os testes físicos específicos continuam pendentes.

**coresight-csr Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-csr-device-trial.md). Os testes físicos específicos continuam pendentes.

**coresight-dummy Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-dummy-device-trial.md). Os testes físicos específicos continuam pendentes.

**coresight-funnel Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-funnel-device-trial.md). Os testes físicos específicos continuam pendentes.

**coresight-qmi Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-qmi-device-trial.md). Os testes físicos específicos continuam pendentes.

**coresight-remote-etm Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-remote-etm-device-trial.md). Os testes físicos específicos continuam pendentes.

**coresight-replicator Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-replicator-device-trial.md). Os testes físicos específicos continuam pendentes.

**coresight-stm Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-stm-device-trial.md). Os testes físicos específicos continuam pendentes.

**coresight-tgu Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-tgu-device-trial.md). Os testes físicos específicos continuam pendentes.

**coresight-tpda Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-tpda-device-trial.md). Os testes físicos específicos continuam pendentes.

**coresight-trace-noc Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-trace-noc-device-trial.md). Os testes físicos específicos continuam pendentes.

**cpu_mpam Coding-BR ativo.** [Boot e identidade conferidos](docs/cpu-mpam-device-trial.md). Os testes físicos específicos continuam pendentes.

**gh_ctrl Coding-BR ativo.** [Boot e identidade conferidos](docs/gh-ctrl-device-trial.md). Os testes físicos específicos continuam pendentes.

**hung_task_enh Coding-BR ativo.** [Boot e identidade conferidos](docs/hung-task-enh-device-trial.md). Os testes físicos específicos continuam pendentes.

**leds-qcom-flash Coding-BR ativo.** [Boot e identidade conferidos](docs/leds-qcom-flash-device-trial.md). Os testes físicos específicos continuam pendentes.

**lt9611uxc Coding-BR ativo.** [Boot e identidade conferidos](docs/lt9611uxc-device-trial.md). Os testes físicos específicos continuam pendentes.

**mem-hooks Coding-BR ativo.** [Boot e identidade conferidos](docs/mem-hooks-device-trial.md). Os testes físicos específicos continuam pendentes.

**mpam_msc Coding-BR ativo.** [Boot e identidade conferidos](docs/mpam-msc-device-trial.md). Os testes físicos específicos continuam pendentes.

**nb7vpq904m Coding-BR ativo.** [Boot e identidade conferidos](docs/nb7vpq904m-device-trial.md). Os testes físicos específicos continuam pendentes.

**phy-generic Coding-BR ativo.** [Boot e identidade conferidos](docs/phy-generic-device-trial.md). Os testes físicos específicos continuam pendentes.

**pinctrl-spmi-gpio Coding-BR ativo.** [Boot e identidade conferidos](docs/pinctrl-spmi-gpio-device-trial.md). Os testes físicos específicos continuam pendentes.

**platform_mpam Coding-BR ativo.** [Boot e identidade conferidos](docs/platform-mpam-device-trial.md). Os testes físicos específicos continuam pendentes.

**qcom-spmi-temp-alarm Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-spmi-temp-alarm-device-trial.md). Os testes físicos específicos continuam pendentes.

**qcom-vadc-common Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-vadc-common-device-trial.md). Os testes físicos específicos continuam pendentes.

**qcom_cpuss_sleep_stats_v4 Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-cpuss-sleep-stats-v4-device-trial.md). Os testes físicos específicos continuam pendentes.

**qcom_ramdump Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-ramdump-device-trial.md). Os testes físicos específicos continuam pendentes.

**slc_mpam Coding-BR ativo.** [Boot e identidade conferidos](docs/slc-mpam-device-trial.md). Os testes físicos específicos continuam pendentes.

**spmi-pmic-arb-debug Coding-BR ativo.** [Boot e identidade conferidos](docs/spmi-pmic-arb-debug-device-trial.md). Os testes físicos específicos continuam pendentes.

**thermal_config Coding-BR ativo.** [Boot e identidade conferidos](docs/thermal-config-device-trial.md). Os testes físicos específicos continuam pendentes.

**adsp_sleepmon Coding-BR ativo.** [Boot e identidade conferidos](docs/adsp-sleepmon-device-trial.md). Os testes físicos específicos continuam pendentes.

**coresight-tmc-sec Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-tmc-sec-device-trial.md). Os testes físicos específicos continuam pendentes.

**coresight-uetm Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-uetm-device-trial.md). Os testes físicos específicos continuam pendentes.

**dcc_v2 Coding-BR ativo.** [Boot e identidade conferidos](docs/dcc-v2-device-trial.md). Os testes físicos específicos continuam pendentes.

**eud Coding-BR ativo.** [Boot e identidade conferidos](docs/eud-device-trial.md). Os testes físicos específicos continuam pendentes.

**f_fs_ipc_log Coding-BR ativo.** [Boot e identidade conferidos](docs/f-fs-ipc-log-device-trial.md). Os testes físicos específicos continuam pendentes.

**gh_irq_lend Coding-BR ativo.** [Boot e identidade conferidos](docs/gh-irq-lend-device-trial.md). Os testes físicos específicos continuam pendentes.

**gh_rm_booster Coding-BR ativo.** [Boot e identidade conferidos](docs/gh-rm-booster-device-trial.md). Os testes físicos específicos continuam pendentes.

**glink_pkt Coding-BR ativo.** [Boot e identidade conferidos](docs/glink-pkt-device-trial.md). Os testes físicos específicos continuam pendentes.

**memlat Coding-BR ativo.** [Boot e identidade conferidos](docs/memlat-device-trial.md). Os testes físicos específicos continuam pendentes.

**mpam_msc_slc Coding-BR ativo.** [Boot e identidade conferidos](docs/mpam-msc-slc-device-trial.md). Os testes físicos específicos continuam pendentes.

**msm_performance Coding-BR ativo.** [Boot e identidade conferidos](docs/msm-performance-device-trial.md). Os testes físicos específicos continuam pendentes.

**qcom_glink_smem Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-glink-smem-device-trial.md). Os testes físicos específicos continuam pendentes.

**qcom_va_minidump Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-va-minidump-device-trial.md). Os testes físicos específicos continuam pendentes.

**qsee_ipc_irq_bridge Coding-BR ativo.** [Boot e identidade conferidos](docs/qsee-ipc-irq-bridge-device-trial.md). Os testes físicos específicos continuam pendentes.

**smp2p Coding-BR ativo.** [Boot e identidade conferidos](docs/smp2p-device-trial.md). Os testes físicos específicos continuam pendentes.

**spi-msm-geni Coding-BR ativo.** [Boot e identidade conferidos](docs/spi-msm-geni-device-trial.md). Os testes físicos específicos continuam pendentes.

**thermal_pause Coding-BR ativo.** [Boot e identidade conferidos](docs/thermal-pause-device-trial.md). Os testes físicos específicos continuam pendentes.

**qcom_pil_info Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-pil-info-device-trial.md). O contrato de firmware e a árvore de dispositivos continuam sem teste dedicado.

**wlan_firmware_service Coding-BR ativo.** [Boot e identidade conferidos](docs/wlan_firmware_service-device-trial.md). Os valores de macros de comprimento máximo dos cabeçalhos não foram confirmados no original. As tabelas e o código em execução foram comparados.

**coresight-cti Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-cti-device-trial.md). A equivalência funcional integral exige testes específicos.

**gunyah_trace Coding-BR ativo.** [Boot e identidade conferidos](docs/gunyah-trace-device-trial.md). A equivalência funcional integral exige testes específicos.

**lmh_stats Coding-BR ativo.** [Boot e identidade conferidos](docs/lmh-stats-device-trial.md). A equivalência funcional integral exige testes específicos.

**pdr_interface Coding-BR ativo.** [Boot e identidade conferidos](docs/pdr-interface-device-trial.md). A equivalência funcional integral exige testes específicos.

**phy-msm-ssusb-qmp Coding-BR ativo.** [Boot e identidade conferidos](docs/phy-msm-ssusb-qmp-device-trial.md). A equivalência funcional integral exige testes específicos.

**phy-qcom-m31-eusb2 Coding-BR ativo.** [Boot e identidade conferidos](docs/phy-qcom-m31-eusb2-device-trial.md). A equivalência funcional integral exige testes específicos.

**phy-qcom-qmp-combo Coding-BR ativo.** [Boot e identidade conferidos](docs/phy-qcom-qmp-combo-device-trial.md). A equivalência funcional integral exige testes específicos.

**pmic-glink-debug Coding-BR ativo.** [Boot e identidade conferidos](docs/pmic-glink-debug-device-trial.md). A equivalência funcional integral exige testes específicos.

**qce50_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/qce50-dlkm-device-trial.md). A equivalência funcional integral exige testes específicos.

**qcom_cache_allocation Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-cache-allocation-device-trial.md). A equivalência funcional integral exige testes específicos.

**qcom_sysmon Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-sysmon-device-trial.md). A equivalência funcional integral exige testes específicos.

**qptf Coding-BR ativo.** [Boot e identidade conferidos](docs/qptf-device-trial.md). A equivalência funcional integral exige testes específicos.

**qti_amoled_ecm Coding-BR ativo.** [Boot e identidade conferidos](docs/qti_amoled_ecm-device-trial.md). A equivalência funcional integral exige testes específicos.

**qti_battery_debug Coding-BR ativo.** [Boot e identidade conferidos](docs/qti-battery-debug-device-trial.md). A equivalência funcional integral exige testes específicos.

**rmnet_core Coding-BR ativo.** [Boot e identidade conferidos](docs/rmnet-core-device-trial.md). A equivalência funcional integral exige testes específicos.

**slimbus Coding-BR ativo.** [Boot e identidade conferidos](docs/slimbus-device-trial.md). A equivalência funcional integral exige testes específicos.

**usb_f_ccid Coding-BR ativo.** [Boot e identidade conferidos](docs/usb-f-ccid-device-trial.md). A equivalência funcional integral exige testes específicos.

**usb_f_cdev Coding-BR ativo.** [Boot e identidade conferidos](docs/usb-f-cdev-device-trial.md). A equivalência funcional integral exige testes específicos.

**zsmalloc Coding-BR ativo.** [Boot e identidade conferidos](docs/zsmalloc-device-trial.md). A equivalência funcional integral exige testes específicos.

**btfmcodec Coding-BR ativo.** [Boot e identidade conferidos](docs/btfmcodec-device-trial.md). A equivalência funcional integral exige testes específicos.

**bt_fm_swr Coding-BR ativo.** [Boot e identidade conferidos](docs/bt_fm_swr-device-trial.md). A equivalência funcional integral exige testes específicos.

**btfm_slim_codec Coding-BR ativo.** [Boot e identidade conferidos](docs/btfm-slim-codec-device-trial.md). A equivalência funcional integral exige testes específicos.

**aw882xx_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/aw882xx-dlkm-device-trial.md). A equivalência funcional integral exige testes específicos.

**ipclite Coding-BR ativo.** [Boot e identidade conferidos](docs/ipclite-device-trial.md). A equivalência funcional integral exige testes específicos.

**msm_hfi_core Coding-BR ativo.** [Boot e identidade conferidos](docs/msm-hfi-core-device-trial.md). A equivalência funcional integral exige testes específicos.

**spss_utils Coding-BR ativo.** [Boot e identidade conferidos](docs/spss-utils-device-trial.md). A equivalência funcional integral exige testes específicos.

**smp2p_sleepstate Coding-BR ativo.** [Boot e identidade conferidos](docs/smp2p-sleepstate-device-trial.md). O contrato de memória compartilhada com o firmware permanece sem verificação independente.

**msm_hw_fence Coding-BR ativo.** [Boot e identidade conferidos](docs/msm-hw-fence-device-trial.md). A equivalência funcional integral exige testes específicos.

**bam_dma Coding-BR ativo.** [Boot e identidade conferidos](docs/bam_dma-device-trial.md). A equivalência funcional integral exige testes específicos.

**bcl_pmic5 Coding-BR ativo.** [Boot e identidade conferidos](docs/bcl-pmic5-device-trial.md). A equivalência funcional integral exige testes específicos.

**btpower Coding-BR ativo.** [Boot e identidade conferidos](docs/btpower-device-trial.md). A equivalência funcional integral exige testes específicos.

**bwmon Coding-BR ativo.** [Boot e identidade conferidos](docs/bwmon-device-trial.md). A equivalência funcional integral exige testes específicos.

**charger-ulog-glink Coding-BR ativo.** [Boot e identidade conferidos](docs/charger-ulog-glink-device-trial.md). A equivalência funcional integral exige testes específicos.

**coresight-tpdm Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-tpdm-device-trial.md). A equivalência funcional integral exige testes específicos.

**cpucp_log Coding-BR ativo.** [Boot e identidade conferidos](docs/cpucp-log-device-trial.md). A equivalência funcional integral exige testes específicos.

**cpuss_telemetry Coding-BR ativo.** [Boot e identidade conferidos](docs/cpuss-telemetry-device-trial.md). A equivalência funcional integral exige testes específicos.

**gh_tlmm_vm_mem_access Coding-BR ativo.** [Boot e identidade conferidos](docs/gh-tlmm-vm-mem-access-device-trial.md). A equivalência funcional integral exige testes específicos.

**glink_probe Coding-BR ativo.** [Boot e identidade conferidos](docs/glink-probe-device-trial.md). A equivalência funcional integral exige testes específicos.

**governor_msm_adreno_tz Coding-BR ativo.** [Boot e identidade conferidos](docs/governor-msm-adreno-tz-device-trial.md). A equivalência funcional integral exige testes específicos.

**hvc_gunyah Coding-BR ativo.** [Boot e identidade conferidos](docs/hvc-gunyah-device-trial.md). A equivalência funcional integral exige testes específicos.

**mpam Coding-BR ativo.** [Boot e identidade conferidos](docs/mpam-driver-device-trial.md). A equivalência funcional integral exige testes específicos.

**msm_geni_serial Coding-BR ativo.** [Boot e identidade conferidos](docs/msm-geni-serial-device-trial.md). A equivalência funcional integral exige testes específicos.

**msm_memshare Coding-BR ativo.** [Boot e identidade conferidos](docs/msm-memshare-device-trial.md). A equivalência funcional integral exige testes específicos.

**msm_sysstats Coding-BR ativo.** [Boot e identidade conferidos](docs/msm-sysstats-device-trial.md). A equivalência funcional integral exige testes específicos.

**qcedev-mod_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/qcedev-mod-dlkm-device-trial.md). A equivalência funcional integral exige testes específicos.

**qcom-spmi-adc5-gen3 Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-spmi-adc5-gen3-device-trial.md). A equivalência funcional integral exige testes específicos.

**qcom_glink Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-glink-device-trial.md). A equivalência funcional integral exige testes específicos.

**qcom_lpm Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-lpm-device-trial.md). A equivalência funcional integral exige testes específicos.

**qcom_lpm_monitor Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-lpm-monitor-device-trial.md). A equivalência funcional integral exige testes específicos.

**qcom_spss Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-spss-device-trial.md). A equivalência funcional integral exige testes específicos.

**qrtr-gunyah Coding-BR ativo.** [Boot e identidade conferidos](docs/qrtr-gunyah-device-trial.md). A equivalência funcional integral exige testes específicos.

**qti_btl Coding-BR ativo.** [Boot e identidade conferidos](docs/qti-btl-device-trial.md). A equivalência funcional integral exige testes específicos.

**qti_power_telemetry Coding-BR ativo.** [Boot e identidade conferidos](docs/qti-power-telemetry-device-trial.md). A equivalência funcional integral exige testes específicos.

**qti_ptd_share Coding-BR ativo.** [Boot e identidade conferidos](docs/qti-ptd-share-device-trial.md). A equivalência funcional integral exige testes específicos.

**slc_perfmon Coding-BR ativo.** [Boot e identidade conferidos](docs/slc-perfmon-device-trial.md). A equivalência funcional integral exige testes específicos.

**smmu_proxy_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/smmu-proxy-dlkm-device-trial.md). A equivalência funcional integral exige testes específicos.

**sys_pm_vx Coding-BR ativo.** [Boot e identidade conferidos](docs/sys-pm-vx-device-trial.md). A equivalência funcional integral exige testes específicos.

**sysmon_subsystem_stats Coding-BR ativo.** [Boot e identidade conferidos](docs/sysmon-subsystem-stats-device-trial.md). A equivalência funcional integral exige testes específicos.

**tz_log_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/tz-log-dlkm-device-trial.md). A equivalência funcional integral exige testes específicos.

**ucsi_qti_glink Coding-BR ativo.** [Boot e identidade conferidos](docs/ucsi-qti-glink-device-trial.md). A equivalência funcional integral exige testes específicos.

**usb_f_gsi Coding-BR ativo.** [Boot e identidade conferidos](docs/usb-f-gsi-device-trial.md). A equivalência funcional integral exige testes específicos.

**usb_f_qdss Coding-BR ativo.** [Boot e identidade conferidos](docs/usb-f-qdss-device-trial.md). A equivalência funcional integral exige testes específicos.

**wcd_core_dlkm Coding-BR ativo.** [Boot e identidade conferidos](docs/wcd-core-dlkm-device-trial.md). A equivalência funcional integral exige testes específicos.

**dmesg_dumper Coding-BR ativo.** [Boot e identidade conferidos](docs/dmesg-dumper-device-trial.md). A equivalência funcional integral exige testes específicos.

**gh_panic_notifier Coding-BR ativo.** [Boot e identidade conferidos](docs/gh-panic-notifier-device-trial.md). A equivalência funcional integral exige testes específicos.

**phy-msm-m31-eusb2 Coding-BR ativo.** [Boot e identidade conferidos](docs/phy-msm-m31-eusb2-device-trial.md). A equivalência funcional integral exige testes específicos.

**qcom_stats Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-stats-device-trial.md). A equivalência funcional integral exige testes específicos.

**rproc_qcom_common Coding-BR ativo.** [Boot e identidade conferidos](docs/rproc-qcom-common-device-trial.md). A equivalência funcional integral exige testes específicos.

**qcom_q6v5_pas Coding-BR ativo.** [Boot e identidade conferidos](docs/q6v5-pas-device-trial.md). A equivalência funcional integral exige testes específicos.

**altmode-glink Coding-BR ativo.** [Boot e identidade conferidos](docs/altmode-glink-device-trial.md). A equivalência funcional integral exige testes específicos.

**debugcc-alor Coding-BR ativo.** [Boot e identidade conferidos](docs/debugcc-alor-device-trial.md). A equivalência funcional integral exige testes específicos.

**ipanetm Coding-BR ativo.** [Boot e identidade conferidos](docs/ipanetm-device-trial.md). A equivalência funcional integral exige testes específicos.

**qcom_sdei Coding-BR ativo.** [Boot e identidade conferidos](docs/qcom-sdei-device-trial.md). A equivalência funcional integral exige testes específicos.

**qrtr-smd Coding-BR ativo.** [Boot e identidade conferidos](docs/qrtr-smd-device-trial.md). A equivalência funcional integral exige testes específicos.

**spcom Coding-BR ativo.** [Boot e identidade conferidos](docs/spcom-qualcomm-device-trial.md). A equivalência funcional integral exige testes específicos.

**rmnet_ctl Coding-BR ativo.** [Boot e identidade conferidos](docs/rmnet-ctl-device-trial.md). A equivalência funcional integral exige testes específicos.

**coresight-tmc Coding-BR ativo.** [Boot e identidade conferidos](docs/coresight-tmc-device-trial.md). A equivalência funcional integral exige testes específicos.

**cnss2 Coding-BR ativo.** [Boot e identidade conferidos](docs/cnss2-device-trial.md). A validação cobre a portadora e o carregamento. Suspensão, recuperação e tráfego prolongado permanecem sem teste.

**Q6 PDR Coding-BR ativo.** [Boot, identidade e dependente conferidos](docs/q6-pdr-dlkm-device-trial.md). A recuperação do domínio de áudio permanece sem teste.

**SmartPA Coding-BR ativo.** [Boot, identidade e status conferidos](docs/smartpa-stat-dlkm-device-trial.md). A saída física de áudio permanece sem teste.

**Governador Adreno Coding-BR ativo.** [Boot e identidade conferidos](docs/governor-msm-adreno-ro-device-trial.md). A frequência da GPU permanece sem teste.

**TMECom offline.** [tmecom-intf_dlkm](docs/tmecom-intf-reconstruction.md) passou em 8/8 funções, 27/27 CRCs de importação, 2/2 de exportação e 17 cenários simulados. A comunicação com o firmware permanece sem teste físico.

**Notificadores Q6 offline.** [q6_dlkm](docs/q6-dlkm-reconstruction.md) tem 8/8 funções, 7/7 CRCs de importação, 6/6 de exportação e 12 cenários simulados aprovados.

**Novo candidato FDCVS offline.** [qcom_fdcvs](docs/qcom-fdcvs-reconstruction.md) coincide em 8/8 funções e 18/18 CRCs. Dezenove cenários simulados passaram. Nada foi instalado.

**Novo candidato de sensores térmicos QMI offline.** [qti_qmi_sensor_v2](docs/qti-qmi-sensor-v2-reconstruction.md) coincide em 18/18 funções e 41/41 CRCs. Dez cenários simulados passaram. Nada foi instalado.

**Novo candidato QMI helpers offline.** [qmi_helpers](docs/qmi-helpers-reconstruction.md) coincide em 21/21 funções, 38/38 CRCs e 13/13 exportações. Oito cenários simulados passaram. Nada foi instalado.

**Novo candidato MHI satellite offline.** [mhi_dev_satellite](docs/mhi-dev-satellite-reconstruction.md) coincide em 11/11 funções e 51/51 CRCs. Sete cenários simulados passaram. Nada foi instalado.

**Novo candidato de refrigeração QMI offline.** [qti_qmi_cdev](docs/qti-qmi-cdev-reconstruction.md) coincide em 13/13 funções e 37/37 CRCs. Onze cenários simulados passaram. Nada foi instalado.

**Novo candidato MHI UCI offline.** [mhi_dev_uci](docs/mhi-dev-uci-reconstruction.md) coincide em 15/15 funções e 52/52 CRCs. Doze cenários simulados passaram. Nada foi instalado.

**Novo candidato QRTR offline.** [qrtr-mhi](docs/qrtr-mhi-reconstruction.md) coincide em 9/9 funções e 25/25 CRCs. Treze cenários simulados passaram. Nada foi instalado.

**Novo candidato ADC offline.** [qti-glink-adc](docs/qti-glink-adc-reconstruction.md) coincide em 8/8 funções e 22/22 CRCs. Quatorze cenários simulados passaram. Nada foi instalado.

**Novo candidato OCP offline.** [qti-ocp-notifier](docs/qti-ocp-notifier-reconstruction.md) coincide em 8/8 funções e 23/23 CRCs. Dezoito cenários simulados passaram. Nada foi instalado.

**Novo candidato microdump offline.** [microdump_collector](docs/microdump-collector-reconstruction.md) coincide em 4/4 funções e 14/14 CRCs. Quinze cenários simulados passaram. O ciclo de saída ainda requer revisão antes de uso real.

**Novo candidato PCIe PDC offline.** [pcie-pdc](docs/pcie-pdc-reconstruction.md) coincide em 5/5 funções e 9/9 CRCs. Passaram 105 cenários simulados. A limitação herdada no tratamento de erro de mapeamento está documentada.

**Novo candidato de frequência offline.** [qti_devfreq_cdev](docs/qti-devfreq-cdev-reconstruction.md) coincide em 7/7 funções e 18/18 CRCs. Dezesseis cenários emulados passaram. Nada foi instalado.

**Novo candidato DDR offline.** [ddr_cdev](docs/ddr-cdev-reconstruction.md) coincide em 7/7 funções e 12/12 CRCs. Sete cenários emulados passaram. Nada foi instalado.

**Novo candidato de painel offline.** [panel_event_notifier](docs/panel-event-notifier-reconstruction.md) coincide em 5/5 funções, 4/4 CRCs e três exportações. Doze cenários emulados passaram. Nada foi instalado.

**Novo candidato térmico offline.** [qti_thermal_vendor_hooks](docs/qti-thermal-vendor-hooks-reconstruction.md) coincide em 3/3 funções e 5/5 CRCs. Seis cenários emulados passaram. Nada foi instalado.

**Novo candidato PIL offline.** [qcom_pil_info](docs/qcom-pil-info-reconstruction.md) coincide em 5/5 funções, 17/17 CRCs de importação e duas exportações. A ordem das strings difere. Nada foi instalado.

**Ensaio CoreSight offline.** [coresight-dummy](docs/coresight-dummy-legacy-reconstruction.md) compila, mas 2/9 funções e uma importação adicional exigem revisão. Nada foi instalado.

**GLINK SMEM com revisão de ABI pendente.** [qcom_glink_smem](docs/qcom-glink-smem-legacy-reconstruction.md) coincide em 13/13 funções e 35 CRCs. Dois provedores foram inferidos. Nada foi instalado.

**SMP2P com revisão de ABI pendente.** [smp2p](docs/smp2p-legacy-reconstruction.md) coincide em 19/19 funções e 60 CRCs. A origem de dois provedores foi inferida. Nada foi instalado.

**MPAM com correspondência offline.** [platform_mpam](docs/platform-mpam-legacy-reconstruction.md) coincide em 11/11 funções e 34 CRCs. Nada foi instalado.

**CoreSight com correspondência offline.** [Replicator e funnel](docs/coresight-pm-reconstruction.md) coincidem em 19/19 e 22/22 funções, respectivamente. As dependências foram conferidas. Nada foi instalado.

**GPIO com correspondência offline.** [pinctrl-spmi-gpio](docs/pinctrl-spmi-gpio-legacy-reconstruction.md) coincide em 31/31 funções e 41 CRCs. Nada foi instalado.

**Estatísticas CPUSS com correspondência offline.** [qcom_cpuss_sleep_stats_v4](docs/qcom-cpuss-sleep-stats-v4-legacy-reconstruction.md) coincide em 17/17 funções, 22 CRCs e dependência de telemetria. Nada foi instalado.

**Conversor ADC com correspondência offline.** [qcom-vadc-common](docs/qcom-vadc-common-legacy-reconstruction.md) coincide em 33/33 funções, 11 exportações e seções de execução comparadas. Nada foi instalado.

**IRQ de retomada em reconstrução.** [msm_show_resume_irq](docs/msm-show-resume-irq-reconstruction.md) passou em 906 cenários emulados e 12 casos de ciclo de vida. Os 41 CRCs originais coincidem. A candidata permanece parcial e não foi instalada.

**Chave de energia em reconstrução.** [pm8941-pwrkey](docs/pm8941-pwrkey-reconstruction.md) passou em 455 cenários comparativos emulados, quatro verificações de diferença do temporizador e um teste de limpeza da candidata. Os 48 CRCs originais e 13/13 prefixos KCFI emitidos coincidem. A candidata está ativa no aparelho após [ensaio de boot e tecla](docs/pm8941-pwrkey-device-trial.md), com diferenças ainda documentadas.

**PHY USB/DP em reconstrução.** O [phy-qcom-qmp-combo](docs/phy-qcom-qmp-combo-reconstruction.md) reproduziu 61/61 CRCs de importação, 117 entradas USB e passou em 1.821 cenários emulados. DisplayPort, energia e outros caminhos seguem em revisão. Nada foi instalado.

**Novo candidato SMP2P offline.** `smp2p_sleepstate` coincide em 4/4 funções e 16/16 CRCs de importação. Os 4/4 CRCs SMEM dos provedores foram reproduzidos. O contrato de memória com o firmware exige revisão. Nada foi instalado. [Auditoria](docs/smp2p-sleepstate-reconstruction.md).

**Novo candidato QRTR offline.** `qrtr-smd` coincide em 6/6 funções e 23/23 CRCs de importação. Três CRCs do provedor continuam em revisão. Nada foi instalado. [Auditoria](docs/qrtr-smd-reconstruction.md).

**Onze candidatos offline nesta rodada.** As comparações locais foram registradas. `btpower` e `governor_msm_adreno_tz` têm revisão de ABI pendente. A [revisão posterior de btfm_slim_codec](docs/btfm-slim-codec-reconstruction.md) conferiu os CRCs SLIM. O `phy-generic` passou a coincidir em 14/14 funções com Clang 12833971. Nenhum foi instalado. [Resultados e limites](docs/offline-reconstruction-round.md) · [Pesquisa de fontes](validation/offline-source-review.json).

**`ledtrig-pattern` Coding-BR está ativo no NX809J.** Boot, identidade e registro do gatilho aprovados. O padrão físico dos LEDs permanece sem teste. [Ensaio](docs/ledtrig-pattern-device-trial.md) · [Reconstrução](docs/ledtrig-pattern-reconstruction.md).

**`reboot-mode` ativo no NX809J.** Boot e identidade Coding-BR confirmados com `qcom_pon` ativo. [Ensaio físico](docs/reboot-mode-device-trial.md) · [Reconstrução e fontes](docs/reboot-mode-reconstruction.md).

**`stm_p_ost` ativo no NX809J.** Boot e identidade Coding-BR confirmados. [Ensaio físico](docs/stm-p-ost-device-trial.md) · [Fontes e limites](docs/stm-p-ost-reconstruction.md).

**`stm_heartbeat` ativo no NX809J.** Boot e identidade Coding-BR confirmados. As quatro fontes STM estão sem vínculo. [Ensaio físico](docs/stm-heartbeat-device-trial.md) · [Reconstrução](docs/stm-heartbeat-reconstruction.md).

**`stm_ftrace` ativo no NX809J.** Boot e identidade Coding-BR confirmados. A fonte STM permanece sem vínculo. [Resultado físico](docs/stm-ftrace-device-trial.md).

**`stm_console` ativo no NX809J.** Boot, identidade Coding-BR e dependência `stm_core` confirmados. A fonte STM está registrada e sem vínculo. [Resultado físico](docs/stm-console-device-trial.md).

**`msm_show_epoch` ativo no NX809J.** Boot e identidade Coding-BR confirmados. Os hooks de suspensão e retomada ainda precisam de observação. [Reconstrução e limites](docs/msm-show-epoch-reconstruction.md) · [Resultado físico](docs/msm-show-epoch-device-trial.md).

**`boot_stats` ativo no NX809J.** Boot e identidade Coding-BR confirmados, com 9/9 CRCs coincidentes e 8/8 cenários ARM64 simulados. A precisão dos KPIs físicos continua sem confirmação. [Reconstrução e limites](docs/boot-stats-reconstruction.md) · [Auditoria](validation/boot-stats-candidate.json) · [Resultado físico](docs/boot-stats-device-trial.md)

**zte_power_supply · 28/28 CRCs · 20/20 ciclos em QEMU ARM64.** Os seis símbolos exigidos pelos dois dependentes coincidem. O candidato Coding-BR está ativo no NX809J após boot validado. [Resultado e reprodução](docs/zte-power-supply-crc-result.md) · [Resultado físico](docs/zte-power-supply-device-trial.md) · [Fontes da pesquisa](docs/zte-power-supply-research-sources.md) · [Código testado](variants/u30-reference/zte_power_supply/)

### Estado no smartphone

[🟢 Abrir painel visual dos 305 módulos / Open visual driver dashboard](inventory/device-status.md)

A coleta mais recente confirmou 18 módulos Coding-BR ativos, 284 originais ativos e três ausentes da lista de módulos carregados. [Como atualizar](docs/device-status-refresh.md) · [Exibir assinaturas no Termux](docs/termux-driver-signatures.md)

### Resultado mais recente no NX809J

**`zte_misc` e `zte_charger_policy` estão ativos no aparelho**, com versão `coding-br-protected-1`. O Android concluiu o boot, seis leituras de callbacks passaram e a bateria informou carregamento e saúde boa. O comportamento prolongado de carga ainda precisa de validação.

[Resultado físico e limites](docs/zte-misc-device-result.md) · [Evidências pós-boot](validation/zte-misc-device-result.json) · [Fontes protegidos](variants/protected/) · [Detalhes da implementação](docs/zte-misc-protected.md) · [Testes ARM64 em QEMU](docs/zte-misc-qemu.md) · [Preparação e recuperação](docs/zte-misc-device-trial.md)

Para consultar a versão no Termux com root

~~~sh
su -c 'cat /sys/module/zte_misc/version'
su -c 'cat /sys/module/zte_charger_policy/version'
~~~

Este é o ponto central do NX809J Android 16, kernel 6.12.23. Aqui ficam os fontes disponíveis, o inventário, a ordem de trabalho e as evidências. Os aplicativos têm seus próprios guias nos links abaixo.

| Aplicativo | Função | Acesso |
|---|---|---|
| NX809J Lab | Serviço sem tela para verificar root, ler atributos conhecidos e coletar eventos dos sensores | [Fonte e guia](https://github.com/Coding-BR/NX809J-OpenSource-Drivers/tree/main/lab-app) |
| NX809J Sensor Game | Jogo de teste com sensores e ganho local a partir da variante isolada | [Repositório e guia](https://github.com/Coding-BR/NX809J-Sensor-Game) |

- [Verificação funcional atual e remoção da sonda Magisk](docs/live-functional-check.md)
- [zlog_common ativo e teste funcional no kernel](docs/zlog-common-deployment.md) · [Notificação aprovada](docs/zlog-common-notification-test.md) · [Concorrência e entrega aprovadas](docs/zlog-common-concurrency-delivery.md) · [Notificações concorrentes](docs/zlog-common-notify-concurrency.md) · [Ensaio prolongado e falhas](docs/zlog-common-soak-faults.md) · [Preparação do teste e recuperação](docs/zlog-common-kernel-preflight.md) · [Emulação do ciclo de vida do zlog_common](docs/zlog-common-lifecycle-emulation.md) · [Ponte experimental de ABI](docs/zlog-common-abi-bridge.md) · [revisão inicial](docs/zlog-common-review.md)
- [zte_ir ativo no aparelho](docs/zte-ir-deployment.md), [transferência SPI aprovada](docs/zte-ir-transmission.md) e [testes e limites](docs/zte-ir-review.md)
- [zte_misc · CRC local compatível e plano de validação](docs/zte-misc-crc-plan.md)
- [Pipeline de reconstrução](docs/pipeline.md) · [Registro de drivers e fontes](docs/driver-validation-log.md)
- [Inventário dos módulos](inventory/pt.md) e [método](inventory/README.md)
- [zte_stats_info ativo no aparelho](docs/zte-stats-info-deployment.md), [comparação e limites](docs/zte-stats-info-equivalence.md) e [auditoria](docs/zte-stats-info-candidate.md)
- [zlog_exception ativo no aparelho](docs/zlog-exception-deployment.md), [auditoria](docs/zlog-exception-candidate.md) e [preparação da imagem](docs/zlog-exception-image-preflight.md)
- [Assinatura Coding-BR e método de gravação](docs/coding-br-signature-and-safe-install.md)
- [Resultado da substituição completa](docs/sensor-full-replacement-result.md)
- [Preparação da substituição completa](docs/sensor-full-replacement-test.md)
- [Auditoria da reconstrução e latência](docs/sensor-reconstruction-audit.md)
- [Integração do jogo com a variante isolada](docs/game-probe-integration.md)
- [Investigação dos sensores](docs/consumer-investigation.md) e [variante isolada](docs/sensor-sensitivity.md)
- [Validação do IMEM](docs/imem.md), [substituto completo assinado](docs/imem-full-candidate.md), [resultado do IMEM no aparelho](docs/imem-deployment-result.md) e [evidências](validation/)
- [Correção da inicialização do Lab](docs/boot-autostart.md) e [resultado do boot](validation/boot-autostart.json)

O Lab iniciou sozinho após reinicialização com o auxiliar Magisk instalado. A ROM bloqueou o evento de boot do aplicativo. A causa e a remoção do auxiliar estão documentadas no guia. O consumidor original foi identificado em `libsensorservice.so`. O serviço Android aplica ganho aos eventos do giroscópio. O jogo também permite testar ganho local. A [integração do jogo com a variante isolada](docs/game-probe-integration.md) foi validada em escala local. A substituição da HAL continua sem validação.

Para consultar o Lab pelo USB, execute na raiz do projeto

~~~bash
python3 lab-app/client.py status
python3 lab-app/client.py sample both --seconds 8
~~~

**Estado da reconstrução** · O inventário de 305 arquivos de fornecedor não significa 305 drivers reconstruídos. Na coleta de 31/12/2026, o painel registra 264 arquivos Coding-BR ativos em `vendor_dlkm`. Consulte a [contagem completa do slot ativo](inventory/device-module-counts.md). O zte_ir passou pelos testes de vínculo e controle; a emissão física continua pendente. Os demais candidatos ainda precisam de validação como substitutos completos. Consulte o [painel atual](inventory/device-status.md).

## English

**Nineteen Qualcomm and peripheral candidates.** [Offline comparison](docs/qcom-batch-reconstruction.md#english) completed. Twelve remain under ABI review. Nothing was installed.

**Qualcomm helpers offline.** [Four candidates](docs/qcom-helpers-reconstruction.md#english) match in the comparisons. DCC and VA Minidump remain under ABI review. Nothing was installed.

**CoreSight and MPAM offline.** [Five candidates](docs/extended-reconstruction.md#english) were compared. TMC has an ABI review pending. Nothing was installed.

**Four display and diagnostic candidates.** [Offline report](docs/display-debug-reconstruction.md#english) covers LT9611UXC, SPMI, thermal configuration and EUD. EUD has an ABI review pending. Nothing was installed.

**System helpers offline matches.** [hung_task_enh and qcom_ramdump](docs/system-helpers-reconstruction.md#english) match 6/6 and 8/8 functions and 22/22 and 35/35 CRCs. Nothing was installed.

**BCL SoC offline match.** [bcl_soc](docs/bcl-soc-legacy-reconstruction.md#english) matches 10/10 functions and 20/20 CRCs after adapting the thermal header. Nothing was installed.

**CoreSight TPDA offline match.** [coresight-tpda](docs/core-thermal-reconstruction.md#english) matches 29/29 functions and 34/34 CRCs. Nothing was installed.

**CoreSight and thermal offline matches.** [coresight-tgu and qcom-spmi-temp-alarm](docs/core-thermal-reconstruction.md#english) match 9/9 and 20/20 functions and 17/17 and 27/27 CRCs. Nothing was installed.

**GSI trial prepared.** [gsim](docs/gsim-device-preflight.md) passed static comparison and the stock identity probe. Local images were verified. No partition was written.

**Touchscreen reconstruction in progress.** Disconnect and queue allocation failure passed 1,932 simulated cases. The suite totals 421,003 offline checks. Queue layout was checked against device BTF. The [report](docs/zte-tpd-reconstruction.md) records the limitations. The driver was not installed.

In the previous stage, raw reads and writes passed 23,040 simulated cases, bringing the total to 49,367 checks.  [zte_tpd](docs/zte-tpd-reconstruction.md) passed 499 touch comparisons, 182 battery observer checks, 3 workqueue checks, 94 SPI tests, 911 TouchComm v1 tests, 1,728 transfer-limit cases and 3,116 control, reset and command cases 17,712 report FIFO cases and 1,920 disconnect cases, 11 device initialization comparisons and 138 power scenarios on emulated ARM64, plus 13 ELF layout checks. All five export CRCs match. The stricter build still fails. The original driver remains active on the NX809J.

**Four fixes verified offline.** All 47 functions, 95 import CRCs and 2,497 ARM64 cases matched. The NX809J still runs the four original modules. [SM8850 sources and reproduction](references/oneplus-sm8850-recovery/SOURCE.md#english) · [All 305 modules](inventory/reconstruction-status.md).

[qti_dynamic_hw_trip](docs/qti-dynamic-hw-trip-reconstruction.md#english) · [qcom_voltage_adj](docs/qcom-voltage-adj-reconstruction.md#english) · [leds-qcom-lpg](docs/leds-qcom-lpg-reconstruction.md#english) · [qcom_edac](docs/qcom-edac-reconstruction.md#english)

**Offline memory driver.** [mem-offline](docs/mem-offline-reconstruction.md#english). No module installed.

**Offline QFPROM.** [nvmem_qfprom](docs/nvmem-qfprom-reconstruction.md#english). No module installed.

**Offline CNSS.** [cnss_prealloc](docs/cnss-prealloc-reconstruction.md#english). **Notifier ABI checked.** [qti_amoled_ecm](docs/qti-amoled-ecm-reconstruction.md#english). Neither was installed.

**`heap_mem_ext_v01` Coding-BR is live.** [Boot, identity and consumer binding passed](docs/heap-mem-ext-v01-device-trial.md#english). Physical QMI message exchange remains untested.

**`qcom-pmic-ecid` Coding-BR is live.** [Boot, identity and ten attributes verified](docs/qcom-pmic-ecid-managed-device-trial.md#english).

**Two offline candidates.** [rdbg](docs/rdbg-reconstruction.md#english) · [leds-qpnp-vibrator-ldo](docs/leds-qpnp-vibrator-ldo-reconstruction.md#english). Neither was installed.

**Seven offline candidates.** Comparisons and local signatures verified. [phy-qcom-emu](docs/phy-qcom-emu-reconstruction.md#english) · [qcom_dynamic_ramoops](docs/qcom-dynamic-ramoops-reconstruction.md#english) · [qcom-pmic-ecid](docs/qcom-pmic-ecid-reconstruction.md#english) · [llcc_heuristics](docs/llcc-heuristics-reconstruction.md#english) · [msm_sharedmem](docs/msm-sharedmem-reconstruction.md#english) · [qcom-i2c-pmic](docs/qcom-i2c-pmic-reconstruction.md#english) · [qcom-amoled-regulator](docs/qcom-amoled-regulator-reconstruction.md#english). None were installed.

[Public tree research](references/nx809j-public-tree-review/SOURCE.md#english).

**Offline regulator.** [qti-fixed-regulator](docs/qti-fixed-regulator-reconstruction.md#english).

**Offline CDSP.** [cdsprm](docs/cdsprm-reconstruction.md#english).

[Legacy source research and trials](references/nx809j-legacy-source-review/SOURCE.md).

**Offline GLINK SPSS.** [qcom_glink_spss](docs/qcom-glink-spss-reconstruction.md#english).

**Offline thermal control.** [qti_cpufreq_cdev](docs/qti-cpufreq-cdev-reconstruction.md#english).

**Offline thermal control.** [qti_userspace_cdev](docs/qti-userspace-cdev-reconstruction.md#english).

**Offline CPU hotplug.** [cpu_hotplug](docs/cpu-hotplug-reconstruction.md#english).

### Project overview

**Offline LPASS RX.** [lpass_cdc_rx_macro_dlkm](docs/lpass-cdc-rx-macro-dlkm-reconstruction.md#english).

**Offline monitoring.** [hwmon](docs/hwmon-reconstruction.md#english).

**Offline WCD codec.** [wcd9xxx_dlkm](docs/wcd9xxx-dlkm-reconstruction.md#english).

**Offline headset detection.** [mbhc_dlkm](docs/mbhc-dlkm-reconstruction.md#english).

**Seven offline audio candidates.** [lpass_bt_swr_dlkm](docs/lpass-bt-swr-dlkm-reconstruction.md#english) · [swr_haptics_dlkm](docs/swr-haptics-dlkm-reconstruction.md#english) · [swr_ctrl_dlkm](docs/swr-ctrl-dlkm-reconstruction.md#english) · [qmp_dlkm](docs/qmp-dlkm-reconstruction.md#english) · [simple_amp_dlkm](docs/simple-amp-dlkm-reconstruction.md#english) · [spf_core_dlkm](docs/spf-core-dlkm-reconstruction.md#english) · [lpass_cdc_dlkm](docs/lpass-cdc-dlkm-reconstruction.md#english).

[Pending candidates and consulted sources](references/nx809j-offline-round-review/SOURCE.md#english).

**Four offline LPASS modules.** [TX](docs/lpass-cdc-tx-macro-dlkm-reconstruction.md#english) · [VA](docs/lpass-cdc-va-macro-dlkm-reconstruction.md#english) · [WSA](docs/lpass-cdc-wsa-macro-dlkm-reconstruction.md#english) · [WSA2](docs/lpass-cdc-wsa2-macro-dlkm-reconstruction.md#english).

**Offline memory and codec.** [audpkt_ion_dlkm](docs/audpkt-ion-dlkm-reconstruction.md#english) · [wcd939x_dlkm](docs/wcd939x-dlkm-reconstruction.md#english).

**Offline codecs.** [wcd938x_dlkm](docs/wcd938x-dlkm-reconstruction.md#english) · [wcd9378_dlkm](docs/wcd9378-dlkm-reconstruction.md#english).

**Offline amplifiers.** [wsa884x_dlkm](docs/wsa884x-dlkm-reconstruction.md#english) · [wsa883x_dlkm](docs/wsa883x-dlkm-reconstruction.md#english).

**Offline audio packets.** [audio_pkt_dlkm](docs/audio-pkt-dlkm-reconstruction.md#english).

**Two offline audio candidates.** [q6_notifier_dlkm](docs/q6-notifier-dlkm-reconstruction.md#english) · [pinctrl_lpi_dlkm](docs/pinctrl-lpi-dlkm-reconstruction.md#english).

**New offline audio candidate.** Comparisons and signature verified. [audio_prm_dlkm](docs/audio-prm-dlkm-reconstruction.md#english).

**New offline GPR candidate.** Comparisons and signature verified. [gpr_dlkm](docs/gpr-dlkm-reconstruction.md#english).

**Two offline RMNET candidates.** Comparisons and signatures verified. [rmnet_wlan](docs/rmnet-wlan-reconstruction.md#english) · [rmnet_shs](docs/rmnet-shs-reconstruction.md#english).

**New offline RMNET candidate.** Comparisons and signatures verified. [rmnet_mem](docs/rmnet-mem-reconstruction.md#english).

**Three offline RMNET candidates.** Comparisons and signatures verified. [rmnet_aps](docs/rmnet-aps-reconstruction.md#english) · [rmnet_offload](docs/rmnet-offload-reconstruction.md#english) · [rmnet_perf](docs/rmnet-perf-reconstruction.md#english).

**Two offline RMNET candidates.** Comparisons and signatures verified. [rmnet_sch](docs/rmnet-sch-reconstruction.md#english) · [rmnet_perf_tether](docs/rmnet-perf-tether-reconstruction.md#english).

**New offline MMRM candidate.** `msm-mmrm` passed local comparisons and signature verification. [Reconstruction](docs/msm-mmrm-reconstruction.md#english).

**New offline CNSS IPC candidate.** `cnss_plat_ipc_qmi_svc` passed comparisons and signature verification. [Reconstruction](docs/cnss-plat-ipc-qmi-svc-reconstruction.md#english).

**New offline WLAN candidate.** `wlan_firmware_service` passed local comparisons and signature verification. [Reconstruction](docs/wlan-firmware-service-reconstruction.md#english).

**Four offline candidates.** Comparisons and signatures verified. None were installed. [smem-mailbox](docs/smem-mailbox-reconstruction.md#english) · [cnss_nl](docs/cnss-nl-reconstruction.md#english) · [cnss_utils](docs/cnss-utils-reconstruction.md#english) · [qbt_handler](docs/qbt-handler-reconstruction.md#english).

**`qcom_pdr_msg` Coding-BR is live.** [Boot, identity and consumers verified](docs/qcom-pdr-msg-device-trial.md#english). QMI transactions remain untested.

**`stub_dlkm` Coding-BR is live.** [Boot, identity and ALSA verified](docs/stub-dlkm-device-trial.md#english). Physical audio remains untested.

**Three offline audio candidates.** Local comparisons and signatures verified. None were installed. [wcd938x_slave_dlkm](docs/wcd938x-slave-dlkm-reconstruction.md#english) · [wcd9378_slave_dlkm](docs/wcd9378-slave-dlkm-reconstruction.md#english) · [stub_dlkm](docs/stub-dlkm-reconstruction.md#english).

**New offline USB candidate.** `redriver` passed selected comparisons and signature verification. [Reconstruction](docs/redriver-reconstruction.md#english).

**New offline USB candidate.** `repeater` passed selected comparisons and signature verification. [Reconstruction](docs/repeater-reconstruction.md#english).


[Reconstruction status for all 305 modules](inventory/reconstruction-status.md) · [CSV](inventory/reconstruction-status.csv).

**New offline SoundWire candidate.** `swr_dlkm` passed selected comparisons and signature verification. Hardware remains untested. [Reconstruction](docs/swr-dlkm-reconstruction.md#english).


**New offline ADSP candidate.** `adsp_loader_dlkm` passed selected comparisons and signature verification. The phone remains unchanged. [Reconstruction](docs/adsp-loader-dlkm-reconstruction.md#english) · [Batch review](references/nx809j-batch-review/SOURCE.md).


[Additional source and attempt review](references/nx809j-additional-review/SOURCE.md).

**Two new offline audio candidates.** `hdmi_dlkm` and `swr_dmic_dlkm` passed selected comparisons and signature verification. Neither was installed. [HDMI](docs/hdmi-dlkm-reconstruction.md#english) · [SWR DMIC](docs/swr-dmic-dlkm-reconstruction.md#english).


**Two new offline Qualcomm candidates.** `qcrypto-msm_dlkm` and `qrng_dlkm` passed selected comparisons and signature verification. Hardware remains untested. [QCrypto](docs/qcrypto-msm-dlkm-reconstruction.md#english) · [QRNG](docs/qrng-dlkm-reconstruction.md#english).

**Two offline audio candidates.** `snd_event_dlkm` and `wcd939x_slave_dlkm` passed selected comparisons and signature verification. None was installed. [Events](docs/snd-event-dlkm-reconstruction.md#english) · [PDR](docs/q6-pdr-dlkm-reconstruction.md#english) · [WCD939x](docs/wcd939x-slave-dlkm-reconstruction.md#english) · [Function index](references/nx809j-function-index/SOURCE.md).

**Two further offline vendor candidates.** `sync_fence` and `sdca_registers_dlkm` passed selected comparisons and signature verification. Neither was installed. [Sync](docs/sync-fence-reconstruction.md#english) · [SDCA](docs/sdca-registers-dlkm-reconstruction.md#english) · [SmartPA](docs/smartpa-stat-dlkm-reconstruction.md#english) · [Research](references/nx809j-vendor-build-review/SOURCE.md).

**Three new offline candidates.** `pinctrl-spmi-mpp`, `qcom-pon` and `qcom_smd` passed selected local comparisons and signature verification. None was installed. [MPP](docs/pinctrl-spmi-mpp-reconstruction.md#english) · [PON](docs/qcom-pon-reconstruction.md#english) · [SMD](docs/qcom-smd-reconstruction.md#english) · [Sources reviewed](references/nx809j-kbuild-review/SOURCE.md).



**panel_event_notifier Coding-BR is live.** [Boot and identity verified](docs/panel-event-notifier-device-trial.md#english). A entrega real de eventos do painel permanece sem teste.

**q6_dlkm Coding-BR is live.** [Boot and identity verified](docs/q6-dlkm-device-trial.md#english). A entrega de notificações e a saída de áudio permanecem sem teste.

**snd_event_dlkm Coding-BR is live.** [Boot and identity verified](docs/snd-event-dlkm-device-trial.md#english). A saída física de áudio permanece sem teste.

**sdca_registers_dlkm Coding-BR is live.** [Boot and identity verified](docs/sdca-registers-dlkm-device-trial.md#english). A leitura e escrita dos registradores SDCA permanecem sem teste físico.

**cnss_nl Coding-BR is live.** [Boot and identity verified](docs/cnss_nl-device-trial.md#english). O tráfego Wi-Fi e as mensagens netlink permanecem sem teste funcional.

**qcom_pd_mapper Coding-BR is live.** [Boot and identity verified](docs/qcom-pd-mapper-device-trial.md#english). A comunicação com os domínios de proteção não foi exercitada.

**sync_fence Coding-BR is live.** [Boot and identity verified](docs/sync-fence-device-trial.md#english). A espera por fences e a carga gráfica não foram exercitadas.

**governor_gpubw_mon Coding-BR is live.** [Boot and identity verified](docs/governor-gpubw-mon-device-trial.md#english). A votação de largura de banda da GPU permanece sem teste funcional.

**cnss_prealloc Coding-BR is live.** [Boot and identity verified](docs/cnss_prealloc-device-trial.md#english). A alocação de memória sob carga Wi-Fi permanece sem teste.

**qmi_helpers Coding-BR is live.** [Boot and identity verified](docs/qmi-helpers-device-trial.md#english). A comunicação QMI real e a concorrência permanecem sem teste.

**rmnet_sch Coding-BR is live.** [Boot and identity verified](docs/rmnet_sch-device-trial.md#english). O tráfego e a seleção de filas não foram exercitados.

**rmnet_perf_tether Coding-BR is live.** [Boot and identity verified](docs/rmnet_perf_tether-device-trial.md#english). O caminho de desempenho de rede não foi medido sob tráfego.

**cnss_utils Coding-BR is live.** [Boot and identity verified](docs/cnss_utils-device-trial.md#english). As operações de rádio e os eventos de firmware não foram exercitados de forma dedicada.

**rmnet_offload Coding-BR is live.** [Boot and identity verified](docs/rmnet_offload-device-trial.md#english). O encaminhamento e a aceleração sob tráfego ainda precisam de teste dedicado.

**rmnet_perf Coding-BR is live.** [Boot and identity verified](docs/rmnet_perf-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**rmnet_wlan Coding-BR is live.** [Boot and identity verified](docs/rmnet_wlan-device-trial.md#english). O caminho WLAN sob tráfego exige teste dedicado.

**rmnet_mem Coding-BR is live.** [Boot and identity verified](docs/rmnet_mem-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**cnss_plat_ipc_qmi_svc Coding-BR is live.** [Boot and identity verified](docs/cnss_plat_ipc_qmi_svc-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qrtr-mhi Coding-BR is live.** [Boot and identity verified](docs/qrtr-mhi-device-trial.md#english). O transporte MHI sob carga exige teste dedicado.

**mhi_dev_uci Coding-BR is live.** [Boot and identity verified](docs/mhi-dev-uci-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qbt_handler Coding-BR is live.** [Boot and identity verified](docs/qbt_handler-device-trial.md#english). O funcionamento do transporte Bluetooth exige teste dedicado.

**msm_ext_display Coding-BR is live.** [Boot and identity verified](docs/msm-ext-display-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**leds-qcom-lpg Coding-BR is live.** [Boot and identity verified](docs/leds-qcom-lpg-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom_dynamic_ramoops Coding-BR is live.** [Boot and identity verified](docs/qcom_dynamic_ramoops-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti_userspace_cdev Coding-BR is live.** [Boot and identity verified](docs/qti_userspace_cdev-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**llcc_heuristics Coding-BR is live.** [Boot and identity verified](docs/llcc_heuristics-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**tmecom-intf_dlkm Coding-BR is live.** [Boot and identity verified](docs/tmecom-intf-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**adsp_loader_dlkm Coding-BR is live.** [Boot and identity verified](docs/adsp-loader-dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**audio_prm_dlkm Coding-BR is live.** [Boot and identity verified](docs/audio_prm_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**audpkt_ion_dlkm Coding-BR is live.** [Boot and identity verified](docs/audpkt_ion_dlkm-device-trial.md#english). A comunicação com o DSP exige teste dedicado.

**cdsprm Coding-BR is live.** [Boot and identity verified](docs/cdsprm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**lpass_bt_swr_dlkm Coding-BR is live.** [Boot and identity verified](docs/lpass_bt_swr_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**lpass_cdc_rx_macro_dlkm Coding-BR is live.** [Boot and identity verified](docs/lpass_cdc_rx_macro_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**spf_core_dlkm Coding-BR is live.** [Boot and identity verified](docs/spf_core_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**swr_ctrl_dlkm Coding-BR is live.** [Boot and identity verified](docs/swr_ctrl_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wcd9378_slave_dlkm Coding-BR is live.** [Boot and identity verified](docs/wcd9378_slave_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wcd938x_slave_dlkm Coding-BR is live.** [Boot and identity verified](docs/wcd938x_slave_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wcd939x_slave_dlkm Coding-BR is live.** [Boot and identity verified](docs/wcd939x-slave-dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**audio_pkt_dlkm Coding-BR is live.** [Boot and identity verified](docs/audio_pkt_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**cpu_hotplug Coding-BR is live.** [Boot and identity verified](docs/cpu_hotplug-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**ddr_cdev Coding-BR is live.** [Boot and identity verified](docs/ddr-cdev-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**leds-qpnp-vibrator-ldo Coding-BR is live.** [Boot and identity verified](docs/leds-qpnp-vibrator-ldo-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**mbhc_dlkm Coding-BR is live.** [Boot and identity verified](docs/mbhc_dlkm-device-trial.md#english). A detecção física de acessórios e botões exige teste dedicado.

**nvmem_qfprom Coding-BR is live.** [Boot and identity verified](docs/nvmem_qfprom-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**pcie-pdc Coding-BR is live.** [Boot and identity verified](docs/pcie-pdc-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**phy-qcom-emu Coding-BR is live.** [Boot and identity verified](docs/phy-qcom-emu-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom-amoled-regulator Coding-BR is live.** [Boot and identity verified](docs/qcom-amoled-regulator-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom-i2c-pmic Coding-BR is live.** [Boot and identity verified](docs/qcom-i2c-pmic-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom-pon Coding-BR is live.** [Boot and identity verified](docs/qcom-pon-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom-rng Coding-BR is live.** [Boot and identity verified](docs/qcom-rng-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom_edac Coding-BR is live.** [Boot and identity verified](docs/qcom-edac-device-trial.md#english). A resposta a eventos de erro de memória exige teste dedicado.

**qcom_fdcvs Coding-BR is live.** [Boot and identity verified](docs/qcom-fdcvs-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom_glink_spss Coding-BR is live.** [Boot and identity verified](docs/qcom_glink_spss-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom_smd Coding-BR is live.** [Boot and identity verified](docs/qcom-smd-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcom_voltage_adj Coding-BR is live.** [Boot and identity verified](docs/qcom-voltage-adj-device-trial.md#english). A resposta de ajuste de tensão sob carga exige teste dedicado.

**qti-fixed-regulator Coding-BR is live.** [Boot and identity verified](docs/qti-fixed-regulator-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti-glink-adc Coding-BR is live.** [Boot and identity verified](docs/qti-glink-adc-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti-ocp-notifier Coding-BR is live.** [Boot and identity verified](docs/qti-ocp-notifier-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti_devfreq_cdev Coding-BR is live.** [Boot and identity verified](docs/qti-devfreq-cdev-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti_dynamic_hw_trip Coding-BR is live.** [Boot and identity verified](docs/qti-dynamic-hw-trip-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti_thermal_vendor_hooks Coding-BR is live.** [Boot and identity verified](docs/qti-thermal-vendor-hooks-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**rdbg Coding-BR is live.** [Boot and identity verified](docs/rdbg-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**redriver Coding-BR is live.** [Boot and identity verified](docs/redriver-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**repeater Coding-BR is live.** [Boot and identity verified](docs/repeater-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**gpr_dlkm Coding-BR is live.** [Boot and identity verified](docs/gpr_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**hdmi_dlkm Coding-BR is live.** [Boot and identity verified](docs/hdmi-dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**hwmon Coding-BR is live.** [Boot and identity verified](docs/hwmon-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**lpass_cdc_dlkm Coding-BR is live.** [Boot and identity verified](docs/lpass_cdc_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**lpass_cdc_tx_macro_dlkm Coding-BR is live.** [Boot and identity verified](docs/lpass_cdc_tx_macro_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**lpass_cdc_va_macro_dlkm Coding-BR is live.** [Boot and identity verified](docs/lpass_cdc_va_macro_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**lpass_cdc_wsa2_macro_dlkm Coding-BR is live.** [Boot and identity verified](docs/lpass_cdc_wsa2_macro_dlkm-device-trial.md#english). A operação física do áudio exige teste dedicado.

**lpass_cdc_wsa_macro_dlkm Coding-BR is live.** [Boot and identity verified](docs/lpass_cdc_wsa_macro_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**mem-offline Coding-BR is live.** [Boot and identity verified](docs/mem-offline-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**mhi_dev_satellite Coding-BR is live.** [Boot and identity verified](docs/mhi-dev-satellite-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**microdump_collector Coding-BR is live.** [Boot and identity verified](docs/microdump-collector-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**msm-mmrm Coding-BR is live.** [Boot and identity verified](docs/msm-mmrm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**msm_sharedmem Coding-BR is live.** [Boot and identity verified](docs/msm_sharedmem-device-trial.md#english). O acesso à memória compartilhada exige teste dedicado.

**phy-qcom-eusb2-repeater Coding-BR is live.** [Boot and identity verified](docs/phy-qcom-eusb2-repeater-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**pinctrl-spmi-mpp Coding-BR is live.** [Boot and identity verified](docs/pinctrl-spmi-mpp-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**pinctrl_lpi_dlkm Coding-BR is live.** [Boot and identity verified](docs/pinctrl_lpi_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**q6_notifier_dlkm Coding-BR is live.** [Boot and identity verified](docs/q6_notifier_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qcrypto-msm_dlkm Coding-BR is live.** [Boot and identity verified](docs/qcrypto-msm-dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qmp_dlkm Coding-BR is live.** [Boot and identity verified](docs/qmp_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qrng_dlkm Coding-BR is live.** [Boot and identity verified](docs/qrng-dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti_cpufreq_cdev Coding-BR is live.** [Boot and identity verified](docs/qti_cpufreq_cdev-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti_qmi_cdev Coding-BR is live.** [Boot and identity verified](docs/qti-qmi-cdev-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**qti_qmi_sensor_v2 Coding-BR is live.** [Boot and identity verified](docs/qti-qmi-sensor-v2-device-trial.md#english). A leitura de sensores exige teste físico dedicado.

**rmnet_aps Coding-BR is live.** [Boot and identity verified](docs/rmnet_aps-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**rmnet_shs Coding-BR is live.** [Boot and identity verified](docs/rmnet_shs-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**simple_amp_dlkm Coding-BR is live.** [Boot and identity verified](docs/simple_amp_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**smem-mailbox Coding-BR is live.** [Boot and identity verified](docs/smem-mailbox-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**swr_dlkm Coding-BR is live.** [Boot and identity verified](docs/swr-dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**swr_dmic_dlkm Coding-BR is live.** [Boot and identity verified](docs/swr-dmic-dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**swr_haptics_dlkm Coding-BR is live.** [Boot and identity verified](docs/swr_haptics_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wcd9378_dlkm Coding-BR is live.** [Boot and identity verified](docs/wcd9378_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wcd938x_dlkm Coding-BR is live.** [Boot and identity verified](docs/wcd938x_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wcd939x_dlkm Coding-BR is live.** [Boot and identity verified](docs/wcd939x_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wcd9xxx_dlkm Coding-BR is live.** [Boot and identity verified](docs/wcd9xxx_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wsa883x_dlkm Coding-BR is live.** [Boot and identity verified](docs/wsa883x_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**wsa884x_dlkm Coding-BR is live.** [Boot and identity verified](docs/wsa884x_dlkm-device-trial.md#english). O comportamento físico e a equivalência funcional integral exigem testes específicos.

**bcl_soc Coding-BR is live.** [Boot and identity verified](docs/bcl-soc-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**coresight-csr Coding-BR is live.** [Boot and identity verified](docs/coresight-csr-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**coresight-dummy Coding-BR is live.** [Boot and identity verified](docs/coresight-dummy-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**coresight-funnel Coding-BR is live.** [Boot and identity verified](docs/coresight-funnel-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**coresight-qmi Coding-BR is live.** [Boot and identity verified](docs/coresight-qmi-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**coresight-remote-etm Coding-BR is live.** [Boot and identity verified](docs/coresight-remote-etm-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**coresight-replicator Coding-BR is live.** [Boot and identity verified](docs/coresight-replicator-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**coresight-stm Coding-BR is live.** [Boot and identity verified](docs/coresight-stm-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**coresight-tgu Coding-BR is live.** [Boot and identity verified](docs/coresight-tgu-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**coresight-tpda Coding-BR is live.** [Boot and identity verified](docs/coresight-tpda-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**coresight-trace-noc Coding-BR is live.** [Boot and identity verified](docs/coresight-trace-noc-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**cpu_mpam Coding-BR is live.** [Boot and identity verified](docs/cpu-mpam-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**gh_ctrl Coding-BR is live.** [Boot and identity verified](docs/gh-ctrl-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**hung_task_enh Coding-BR is live.** [Boot and identity verified](docs/hung-task-enh-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**leds-qcom-flash Coding-BR is live.** [Boot and identity verified](docs/leds-qcom-flash-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**lt9611uxc Coding-BR is live.** [Boot and identity verified](docs/lt9611uxc-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**mem-hooks Coding-BR is live.** [Boot and identity verified](docs/mem-hooks-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**mpam_msc Coding-BR is live.** [Boot and identity verified](docs/mpam-msc-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**nb7vpq904m Coding-BR is live.** [Boot and identity verified](docs/nb7vpq904m-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**phy-generic Coding-BR is live.** [Boot and identity verified](docs/phy-generic-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**pinctrl-spmi-gpio Coding-BR is live.** [Boot and identity verified](docs/pinctrl-spmi-gpio-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**platform_mpam Coding-BR is live.** [Boot and identity verified](docs/platform-mpam-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**qcom-spmi-temp-alarm Coding-BR is live.** [Boot and identity verified](docs/qcom-spmi-temp-alarm-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**qcom-vadc-common Coding-BR is live.** [Boot and identity verified](docs/qcom-vadc-common-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**qcom_cpuss_sleep_stats_v4 Coding-BR is live.** [Boot and identity verified](docs/qcom-cpuss-sleep-stats-v4-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**qcom_ramdump Coding-BR is live.** [Boot and identity verified](docs/qcom-ramdump-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**slc_mpam Coding-BR is live.** [Boot and identity verified](docs/slc-mpam-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**spmi-pmic-arb-debug Coding-BR is live.** [Boot and identity verified](docs/spmi-pmic-arb-debug-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**thermal_config Coding-BR is live.** [Boot and identity verified](docs/thermal-config-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**adsp_sleepmon Coding-BR is live.** [Boot and identity verified](docs/adsp-sleepmon-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**coresight-tmc-sec Coding-BR is live.** [Boot and identity verified](docs/coresight-tmc-sec-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**coresight-uetm Coding-BR is live.** [Boot and identity verified](docs/coresight-uetm-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**dcc_v2 Coding-BR is live.** [Boot and identity verified](docs/dcc-v2-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**eud Coding-BR is live.** [Boot and identity verified](docs/eud-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**f_fs_ipc_log Coding-BR is live.** [Boot and identity verified](docs/f-fs-ipc-log-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**gh_irq_lend Coding-BR is live.** [Boot and identity verified](docs/gh-irq-lend-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**gh_rm_booster Coding-BR is live.** [Boot and identity verified](docs/gh-rm-booster-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**glink_pkt Coding-BR is live.** [Boot and identity verified](docs/glink-pkt-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**memlat Coding-BR is live.** [Boot and identity verified](docs/memlat-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**mpam_msc_slc Coding-BR is live.** [Boot and identity verified](docs/mpam-msc-slc-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**msm_performance Coding-BR is live.** [Boot and identity verified](docs/msm-performance-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**qcom_glink_smem Coding-BR is live.** [Boot and identity verified](docs/qcom-glink-smem-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**qcom_va_minidump Coding-BR is live.** [Boot and identity verified](docs/qcom-va-minidump-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**qsee_ipc_irq_bridge Coding-BR is live.** [Boot and identity verified](docs/qsee-ipc-irq-bridge-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**smp2p Coding-BR is live.** [Boot and identity verified](docs/smp2p-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**spi-msm-geni Coding-BR is live.** [Boot and identity verified](docs/spi-msm-geni-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**thermal_pause Coding-BR is live.** [Boot and identity verified](docs/thermal-pause-device-trial.md#english). Os testes físicos específicos continuam pendentes.

**qcom_pil_info Coding-BR is live.** [Boot and identity verified](docs/qcom-pil-info-device-trial.md#english). O contrato de firmware e a árvore de dispositivos continuam sem teste dedicado.

**wlan_firmware_service Coding-BR is live.** [Boot and identity verified](docs/wlan_firmware_service-device-trial.md#english). Os valores de macros de comprimento máximo dos cabeçalhos não foram confirmados no original. As tabelas e o código em execução foram comparados.

**coresight-cti Coding-BR is live.** [Boot and identity verified](docs/coresight-cti-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**gunyah_trace Coding-BR is live.** [Boot and identity verified](docs/gunyah-trace-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**lmh_stats Coding-BR is live.** [Boot and identity verified](docs/lmh-stats-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**pdr_interface Coding-BR is live.** [Boot and identity verified](docs/pdr-interface-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**phy-msm-ssusb-qmp Coding-BR is live.** [Boot and identity verified](docs/phy-msm-ssusb-qmp-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**phy-qcom-m31-eusb2 Coding-BR is live.** [Boot and identity verified](docs/phy-qcom-m31-eusb2-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**phy-qcom-qmp-combo Coding-BR is live.** [Boot and identity verified](docs/phy-qcom-qmp-combo-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**pmic-glink-debug Coding-BR is live.** [Boot and identity verified](docs/pmic-glink-debug-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qce50_dlkm Coding-BR is live.** [Boot and identity verified](docs/qce50-dlkm-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qcom_cache_allocation Coding-BR is live.** [Boot and identity verified](docs/qcom-cache-allocation-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qcom_sysmon Coding-BR is live.** [Boot and identity verified](docs/qcom-sysmon-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qptf Coding-BR is live.** [Boot and identity verified](docs/qptf-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qti_amoled_ecm Coding-BR is live.** [Boot and identity verified](docs/qti_amoled_ecm-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qti_battery_debug Coding-BR is live.** [Boot and identity verified](docs/qti-battery-debug-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**rmnet_core Coding-BR is live.** [Boot and identity verified](docs/rmnet-core-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**slimbus Coding-BR is live.** [Boot and identity verified](docs/slimbus-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**usb_f_ccid Coding-BR is live.** [Boot and identity verified](docs/usb-f-ccid-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**usb_f_cdev Coding-BR is live.** [Boot and identity verified](docs/usb-f-cdev-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**zsmalloc Coding-BR is live.** [Boot and identity verified](docs/zsmalloc-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**btfmcodec Coding-BR is live.** [Boot and identity verified](docs/btfmcodec-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**bt_fm_swr Coding-BR is live.** [Boot and identity verified](docs/bt_fm_swr-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**btfm_slim_codec Coding-BR is live.** [Boot and identity verified](docs/btfm-slim-codec-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**aw882xx_dlkm Coding-BR is live.** [Boot and identity verified](docs/aw882xx-dlkm-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**ipclite Coding-BR is live.** [Boot and identity verified](docs/ipclite-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**msm_hfi_core Coding-BR is live.** [Boot and identity verified](docs/msm-hfi-core-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**spss_utils Coding-BR is live.** [Boot and identity verified](docs/spss-utils-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**smp2p_sleepstate Coding-BR is live.** [Boot and identity verified](docs/smp2p-sleepstate-device-trial.md#english). O contrato de memória compartilhada com o firmware permanece sem verificação independente.

**msm_hw_fence Coding-BR is live.** [Boot and identity verified](docs/msm-hw-fence-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**bam_dma Coding-BR is live.** [Boot and identity verified](docs/bam_dma-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**bcl_pmic5 Coding-BR is live.** [Boot and identity verified](docs/bcl-pmic5-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**btpower Coding-BR is live.** [Boot and identity verified](docs/btpower-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**bwmon Coding-BR is live.** [Boot and identity verified](docs/bwmon-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**charger-ulog-glink Coding-BR is live.** [Boot and identity verified](docs/charger-ulog-glink-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**coresight-tpdm Coding-BR is live.** [Boot and identity verified](docs/coresight-tpdm-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**cpucp_log Coding-BR is live.** [Boot and identity verified](docs/cpucp-log-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**cpuss_telemetry Coding-BR is live.** [Boot and identity verified](docs/cpuss-telemetry-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**gh_tlmm_vm_mem_access Coding-BR is live.** [Boot and identity verified](docs/gh-tlmm-vm-mem-access-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**glink_probe Coding-BR is live.** [Boot and identity verified](docs/glink-probe-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**governor_msm_adreno_tz Coding-BR is live.** [Boot and identity verified](docs/governor-msm-adreno-tz-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**hvc_gunyah Coding-BR is live.** [Boot and identity verified](docs/hvc-gunyah-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**mpam Coding-BR is live.** [Boot and identity verified](docs/mpam-driver-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**msm_geni_serial Coding-BR is live.** [Boot and identity verified](docs/msm-geni-serial-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**msm_memshare Coding-BR is live.** [Boot and identity verified](docs/msm-memshare-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**msm_sysstats Coding-BR is live.** [Boot and identity verified](docs/msm-sysstats-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qcedev-mod_dlkm Coding-BR is live.** [Boot and identity verified](docs/qcedev-mod-dlkm-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qcom-spmi-adc5-gen3 Coding-BR is live.** [Boot and identity verified](docs/qcom-spmi-adc5-gen3-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qcom_glink Coding-BR is live.** [Boot and identity verified](docs/qcom-glink-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qcom_lpm Coding-BR is live.** [Boot and identity verified](docs/qcom-lpm-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qcom_lpm_monitor Coding-BR is live.** [Boot and identity verified](docs/qcom-lpm-monitor-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qcom_spss Coding-BR is live.** [Boot and identity verified](docs/qcom-spss-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qrtr-gunyah Coding-BR is live.** [Boot and identity verified](docs/qrtr-gunyah-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qti_btl Coding-BR is live.** [Boot and identity verified](docs/qti-btl-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qti_power_telemetry Coding-BR is live.** [Boot and identity verified](docs/qti-power-telemetry-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qti_ptd_share Coding-BR is live.** [Boot and identity verified](docs/qti-ptd-share-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**slc_perfmon Coding-BR is live.** [Boot and identity verified](docs/slc-perfmon-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**smmu_proxy_dlkm Coding-BR is live.** [Boot and identity verified](docs/smmu-proxy-dlkm-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**sys_pm_vx Coding-BR is live.** [Boot and identity verified](docs/sys-pm-vx-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**sysmon_subsystem_stats Coding-BR is live.** [Boot and identity verified](docs/sysmon-subsystem-stats-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**tz_log_dlkm Coding-BR is live.** [Boot and identity verified](docs/tz-log-dlkm-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**ucsi_qti_glink Coding-BR is live.** [Boot and identity verified](docs/ucsi-qti-glink-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**usb_f_gsi Coding-BR is live.** [Boot and identity verified](docs/usb-f-gsi-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**usb_f_qdss Coding-BR is live.** [Boot and identity verified](docs/usb-f-qdss-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**wcd_core_dlkm Coding-BR is live.** [Boot and identity verified](docs/wcd-core-dlkm-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**dmesg_dumper Coding-BR is live.** [Boot and identity verified](docs/dmesg-dumper-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**gh_panic_notifier Coding-BR is live.** [Boot and identity verified](docs/gh-panic-notifier-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**phy-msm-m31-eusb2 Coding-BR is live.** [Boot and identity verified](docs/phy-msm-m31-eusb2-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qcom_stats Coding-BR is live.** [Boot and identity verified](docs/qcom-stats-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**rproc_qcom_common Coding-BR is live.** [Boot and identity verified](docs/rproc-qcom-common-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qcom_q6v5_pas Coding-BR is live.** [Boot and identity verified](docs/q6v5-pas-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**altmode-glink Coding-BR is live.** [Boot and identity verified](docs/altmode-glink-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**debugcc-alor Coding-BR is live.** [Boot and identity verified](docs/debugcc-alor-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**ipanetm Coding-BR is live.** [Boot and identity verified](docs/ipanetm-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qcom_sdei Coding-BR is live.** [Boot and identity verified](docs/qcom-sdei-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**qrtr-smd Coding-BR is live.** [Boot and identity verified](docs/qrtr-smd-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**spcom Coding-BR is live.** [Boot and identity verified](docs/spcom-qualcomm-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**rmnet_ctl Coding-BR is live.** [Boot and identity verified](docs/rmnet-ctl-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**coresight-tmc Coding-BR is live.** [Boot and identity verified](docs/coresight-tmc-device-trial.md#english). A equivalência funcional integral exige testes específicos.

**cnss2 Coding-BR is live.** [Boot and identity verified](docs/cnss2-device-trial.md#english). A validação cobre a portadora e o carregamento. Suspensão, recuperação e tráfego prolongado permanecem sem teste.

**Q6 PDR Coding-BR is live.** [Boot, identity and consumer verified](docs/q6-pdr-dlkm-device-trial.md#english). Audio domain recovery remains untested.

**SmartPA Coding-BR is live.** [Boot, identity and status verified](docs/smartpa-stat-dlkm-device-trial.md#english). Physical audio output remains untested.

**Adreno governor Coding-BR is live.** [Boot and identity verified](docs/governor-msm-adreno-ro-device-trial.md#english). GPU frequency remains untested.

**TMECom offline.** [tmecom-intf_dlkm](docs/tmecom-intf-reconstruction.md#english) matches 8/8 functions, 27/27 import CRCs and 2/2 export CRCs. All 17 simulated cases passed. Real firmware communication remains untested.

**Q6 notifiers offline.** [q6_dlkm](docs/q6-dlkm-reconstruction.md#english) has 8/8 functions, 7/7 import CRCs, 6/6 export CRCs and 12 passing simulated cases.

**New offline FDCVS candidate.** [qcom_fdcvs](docs/qcom-fdcvs-reconstruction.md#english) matches 8/8 functions and 18/18 CRCs. Nineteen simulated cases passed. Nothing was installed.

**New offline QMI thermal sensor candidate.** [qti_qmi_sensor_v2](docs/qti-qmi-sensor-v2-reconstruction.md#english) matches 18/18 functions and 41/41 CRCs. Ten simulated cases passed. Nothing was installed.

**New offline QMI helpers candidate.** [qmi_helpers](docs/qmi-helpers-reconstruction.md#english) matches 21/21 functions, 38/38 CRCs and 13/13 exports. Eight simulated cases passed. Nothing was installed.

**New offline MHI satellite candidate.** [mhi_dev_satellite](docs/mhi-dev-satellite-reconstruction.md#english) matches 11/11 functions and 51/51 CRCs. Seven simulated cases passed. Nothing was installed.

**New offline QMI cooling candidate.** [qti_qmi_cdev](docs/qti-qmi-cdev-reconstruction.md#english) matches 13/13 functions and 37/37 CRCs. Eleven simulated cases passed. Nothing was installed.

**New offline MHI UCI candidate.** [mhi_dev_uci](docs/mhi-dev-uci-reconstruction.md#english) matches 15/15 functions and 52/52 CRCs. Twelve simulated cases passed. Nothing was installed.

**New offline QRTR candidate.** [qrtr-mhi](docs/qrtr-mhi-reconstruction.md#english) matches 9/9 functions and 25/25 import CRCs. Thirteen simulated cases passed. Nothing was installed.

**New offline ADC candidate.** [qti-glink-adc](docs/qti-glink-adc-reconstruction.md#english) matches 8/8 functions and 22/22 CRCs. Fourteen simulated cases passed. Nothing was installed.

**New offline OCP candidate.** [qti-ocp-notifier](docs/qti-ocp-notifier-reconstruction.md#english) matches 8/8 functions and 23/23 CRCs. Eighteen simulated cases passed. Nothing was installed.

**New offline microdump candidate.** [microdump_collector](docs/microdump-collector-reconstruction.md#english) matches 4/4 functions and 14/14 CRCs. Fifteen simulated cases passed. The exit lifecycle needs review before real use.

**New offline PCIe PDC candidate.** [pcie-pdc](docs/pcie-pdc-reconstruction.md#english) matches 5/5 functions and 9/9 CRCs. 105 simulated cases passed. The inherited mapping error limitation is documented.

**New offline frequency candidate.** [qti_devfreq_cdev](docs/qti-devfreq-cdev-reconstruction.md#english) matches 7/7 functions and 18/18 CRCs. Sixteen emulated cases passed. Nothing was installed.

**New offline DDR candidate.** [ddr_cdev](docs/ddr-cdev-reconstruction.md#english) matches 7/7 functions and 12/12 CRCs. Seven emulated cases passed. Nothing was installed.

**New offline panel candidate.** [panel_event_notifier](docs/panel-event-notifier-reconstruction.md#english) matches 5/5 functions, 4/4 CRCs and three exports. Twelve emulated cases passed. Nothing was installed.

**New offline thermal candidate.** [qti_thermal_vendor_hooks](docs/qti-thermal-vendor-hooks-reconstruction.md#english) matches 3/3 functions and 5/5 CRCs. Six emulated cases passed. Nothing was installed.

**New offline PIL candidate.** [qcom_pil_info](docs/qcom-pil-info-reconstruction.md#english) matches 5/5 functions, 17/17 import CRCs and both exports. String ordering differs. Nothing was installed.

**Offline CoreSight trial.** [coresight-dummy](docs/coresight-dummy-legacy-reconstruction.md#english) builds, but 2/9 functions and one additional import need review. Nothing was installed.

**GLINK SMEM ABI review pending.** [qcom_glink_smem](docs/qcom-glink-smem-legacy-reconstruction.md#english) matches 13/13 functions and 35 CRCs. Two providers were inferred. Nothing was installed.

**SMP2P ABI review pending.** [smp2p](docs/smp2p-legacy-reconstruction.md#english) matches 19/19 functions and 60 CRCs. Two provider identities were inferred. Nothing was installed.

**MPAM offline runtime match.** [platform_mpam](docs/platform-mpam-legacy-reconstruction.md#english) matches 11/11 functions and 34 CRCs. Nothing was installed.

**CoreSight offline runtime match.** [Replicator and funnel](docs/coresight-pm-reconstruction.md#english) match 19/19 and 22/22 functions respectively. Dependencies were checked. Nothing was installed.

**GPIO offline runtime match.** [pinctrl-spmi-gpio](docs/pinctrl-spmi-gpio-legacy-reconstruction.md#english) matches 31/31 functions and 41 CRCs. Nothing was installed.

**CPUSS offline runtime match.** [qcom_cpuss_sleep_stats_v4](docs/qcom-cpuss-sleep-stats-v4-legacy-reconstruction.md#english) matches 17/17 functions, 22 CRCs and its telemetry dependency. Nothing was installed.

**ADC offline runtime match.** [qcom-vadc-common](docs/qcom-vadc-common-legacy-reconstruction.md#english) matches 33/33 functions, 11 exports and compared runtime sections. Nothing was installed.

**Resume IRQ reconstruction in progress.** [msm_show_resume_irq](docs/msm-show-resume-irq-reconstruction.md#english) passed 906 emulated scenarios and 12 lifecycle cases. All 41 stock CRCs match. The candidate remains partial and was not installed.

**Power-key reconstruction in progress.** [pm8941-pwrkey](docs/pm8941-pwrkey-reconstruction.md#english) passed 455 comparative emulated scenarios, four timer-difference checks and one candidate cleanup test. All 48 stock CRCs and 13/13 emitted KCFI prefixes match. The candidate is live after the [boot and key trial](docs/pm8941-pwrkey-device-trial.md), with differences documented.

**USB/DP PHY reconstruction in progress.** [phy-qcom-qmp-combo](docs/phy-qcom-qmp-combo-reconstruction.md#english) matches 61/61 import CRCs and 117 USB entries and passed 1,821 emulated scenarios. DisplayPort, power and other paths remain under review. Nothing was installed.

**New offline SMP2P candidate.** `smp2p_sleepstate` matches 4/4 functions and 16/16 import CRCs. All four SMEM provider CRCs were reproduced. The remote firmware memory contract still needs review. Nothing was installed. [Audit](docs/smp2p-sleepstate-reconstruction.md#english).

**New offline QRTR candidate.** `qrtr-smd` matches 6/6 functions and 23/23 import CRCs. Three provider CRCs remain under review. Nothing was installed. [Audit](docs/qrtr-smd-reconstruction.md#english).

**Eleven offline candidates in this round.** Selected local comparisons are recorded. `btpower` and `governor_msm_adreno_tz` need ABI review. The [later btfm_slim_codec review](docs/btfm-slim-codec-reconstruction.md) checked SLIM CRCs. `phy-generic` now matches 14/14 functions with Clang 12833971. None was installed. [Results and limits](docs/offline-reconstruction-round.md#english).

**`ledtrig-pattern` is live.** Boot, identity and trigger registration passed. Physical LED patterns remain untested. [Trial](docs/ledtrig-pattern-device-trial.md#english) · [Reconstruction](docs/ledtrig-pattern-reconstruction.md#english).

**`reboot-mode` is live.** Boot and Coding-BR identity passed with `qcom_pon` live. [Physical trial](docs/reboot-mode-device-trial.md#english) · [Reconstruction and sources](docs/reboot-mode-reconstruction.md#english).

**`stm_p_ost` is live.** Boot and Coding-BR identity passed. [Physical trial](docs/stm-p-ost-device-trial.md#english) · [Sources and limits](docs/stm-p-ost-reconstruction.md#english).

**stm_heartbeat is live.** Boot and Coding-BR identity passed. All four STM sources remain unlinked. [Physical trial](docs/stm-heartbeat-device-trial.md#english) · [Reconstruction](docs/stm-heartbeat-reconstruction.md#english).

**zte_power_supply · 28/28 CRCs · 20/20 ARM64 QEMU cycles.** All six consumer imports match. The Coding-BR candidate is active on the NX809J after a verified boot. [Results and reproduction](docs/zte-power-supply-crc-result.md#english) · [Physical trial result](docs/zte-power-supply-device-trial.md#english) · [Research sources](docs/zte-power-supply-research-sources.md) · [Tested source](variants/u30-reference/zte_power_supply/)

[stm_ftrace is live](docs/stm-ftrace-device-trial.md#english). Boot and identity passed. The STM source remains unlinked.

[stm_console is live](docs/stm-console-device-trial.md#english). Boot and identity passed. The STM source is registered and unlinked.

[msm_show_epoch is live](docs/msm-show-epoch-device-trial.md#english). Boot and identity passed. Physical hook behavior remains unverified.

[boot_stats is live](docs/boot-stats-device-trial.md) with the expected Coding-BR build ID. Boot passed, while physical KPI accuracy remains unverified.

**Earlier NX809J trial** · [zte_misc and zte_charger_policy are live](docs/zte-misc-device-result.md) with version `coding-br-protected-1`. Boot completed, six callback reads passed and the battery reported charging and good health. Long-term charging behavior remains unverified. [Post-boot evidence](validation/zte-misc-device-result.json) · [Protected sources](variants/protected/) · [Implementation details](docs/zte-misc-protected.md) · [ARM64 QEMU tests](docs/zte-misc-qemu.md) · [Recovery preparation](docs/zte-misc-device-trial.md)

[zlog_common live and smoke-tested](docs/zlog-common-deployment.md) · [Notification test passed](docs/zlog-common-notification-test.md) · [Concurrency and delivery tests](docs/zlog-common-concurrency-delivery.md) · [Concurrent notifications](docs/zlog-common-notify-concurrency.md) · [Soak and fault tests](docs/zlog-common-soak-faults.md) · [Kernel test preparation](docs/zlog-common-kernel-preflight.md) · [zlog_common lifecycle emulation](docs/zlog-common-lifecycle-emulation.md) · [zlog_common experimental ABI bridge](docs/zlog-common-abi-bridge.md) · [Candidate review](docs/zlog-common-review.md) · [Live functional checks and Magisk probe removal](docs/live-functional-check.md) · [Visual device driver dashboard](inventory/device-status.md) · [IMEM deployment](docs/imem-deployment-result.md) · [View signatures in Termux](docs/termux-driver-signatures.md) · [Refresh guide](docs/device-status-refresh.md)

This repository centralizes the driver inventory, reconstruction pipeline, validation records and links to both apps.

- [NX809J Lab source and guide](https://github.com/Coding-BR/NX809J-OpenSource-Drivers/tree/main/lab-app) provides a headless read-only diagnostic service.
- [NX809J Sensor Game](https://github.com/Coding-BR/NX809J-Sensor-Game) records sensor events and applies local game gain.
- [Live zte_ir replacement](docs/zte-ir-deployment.md) · [SPI transfer passed](docs/zte-ir-transmission.md), optical emission unmeasured
- [Live zte_stats_info replacement](docs/zte-stats-info-deployment.md) · [Equivalence tests and limits](docs/zte-stats-info-equivalence.md)
- [Coding-BR signature and safe installation method](docs/coding-br-signature-and-safe-install.md)
- [Full sensor replacement result](docs/sensor-full-replacement-result.md)
- [Full sensor replacement preflight](docs/sensor-full-replacement-test.md)
- [Sensor reconstruction audit and latency](docs/sensor-reconstruction-audit.md)
- [Game and isolated probe integration](docs/game-probe-integration.md)
- [Reconstruction pipeline](docs/pipeline.md), [boot fix](docs/boot-autostart.md) and [validation records](validation/).

The Lab passed a reboot test using a standalone Magisk boot helper after the ROM blocked its boot broadcast. The original gyro consumer was identified in `libsensorservice.so` and observed at runtime. [Game integration with the isolated probe](docs/game-probe-integration.md) passed local scaling tests. Controlled physical rotation remains unverified.


[Browse all 305 vendor modules](inventory/en.md) · [CSV](inventory/vendor_dlkm.csv) · [Method](inventory/README.md#english)

13 same-name candidates · 292 without a matching candidate in this repository.

**Driver reconstruction is incomplete.** The historical candidate list below covers only part of the NX809J. See the [current dashboard](inventory/device-status.md) for live identities. Work on `zte_tpd` is still partial. The isolated IMEM probe is a test variant of one candidate.

The device inventory found **305 kernel module files** in `vendor_dlkm` and **103** in `system_dlkm`. These counts exclude modules in boot images. They do not tell us how many drivers require reconstruction. Some may already have public source code in Linux, Android GKI or Qualcomm projects.

The [active-slot inventory](inventory/device-module-counts.md) also includes boot images and the separate vendor module. Source matching and binary validation continue. Until then, **the number of drivers that still need reconstruction is unknown**.

The isolated [IMEM probe](docs/imem.md) and [sensor probe](docs/sensor-sensitivity.md) were validated alongside the originals through Magisk. The [sensor replacement](docs/sensor-full-replacement-result.md), [IMEM replacement](docs/imem-deployment-result.md), [zlog_exception replacement](docs/zlog-exception-deployment.md), [zlog_common replacement](docs/zlog-common-deployment.md), [zte_stats_info replacement](docs/zte-stats-info-deployment.md) and [zte_ir replacement](docs/zte-ir-deployment.md) were subsequently installed and signed Coding-BR. Controlled physical rotation remains unverified. See the [device dashboard](inventory/device-status.md).

| Source | Host test | Status |
|---|---|---|
| [nx809j_imem_probe](drivers/nx809j_imem_probe/) | PASS | Previously validated via Magisk; removed from device |
| [zlog_common](drivers/zlog_common/) | PASS | [Coding-BR replacement live](docs/zlog-common-deployment.md), smoke-tested |
| [zlog_exception](drivers/zlog_exception/) | PASS | [Coding-BR replacement live](docs/zlog-exception-deployment.md), limited runtime test |
| [zte_charger_policy](variants/protected/zte_charger_policy/) | PASS | [Coding-BR live](docs/zte-misc-device-result.md), platform binding and callback reads verified |
| [zte_fingerprint](drivers/zte_fingerprint/) | PASS | Experimental build, candidate untested on hardware |
| [zte_imem_info](drivers/zte_imem_info/) | PASS | [Coding-BR replacement live](docs/imem-deployment-result.md) |
| [zte_ir](drivers/zte_ir/) | PASS | [Live replacement](docs/zte-ir-deployment.md) · [89 emulated cases](docs/zte-ir-review.md), physical transmission untested |
| [zte_led](drivers/zte_led/) | PASS | [v2 live, physical RGB pending](docs/zte-led-deployment-v2.md) · [review](docs/zte-led-review.md) |
| [zte_misc](variants/protected/zte_misc/) | PASS | [Coding-BR live](docs/zte-misc-device-result.md), six callback reads verified |
| [zte_power_supply](variants/u30-reference/zte_power_supply/) | PASS | [28/28 CRCs, ARM64 QEMU passed, boot and identity verified](docs/zte-power-supply-crc-result.md) |
| [zte_ramdisk_reboot](drivers/zte_ramdisk_reboot/) | PARTIAL | [Offline emulation passed](docs/zte-ramdisk-reboot-reconstruction.md), export CRC matches, layout differs |
| [kmparam](drivers/kmparam/) | OFFLINE MATCH | [13/13 raw functions](docs/kmparam-reconstruction.md), 6 kernel imports, 11 exports, hardware untested |
| [zte_reboot_ext](drivers/zte_reboot_ext/) | PARTIAL | [31 kernel CRCs and one partial provider](docs/zte-reboot-ext-partial.md), 8/14 raw functions, hardware untested |
| [zte_sensor_sensitivity](drivers/zte_sensor_sensitivity/) | PASS | [Lifecycle and sysfs reviewed](docs/sensor-sensitivity.md), signed Coding-BR replacement active |
| [zte_stats_info](drivers/zte_stats_info/) | PASS | [Coding-BR replacement live](docs/zte-stats-info-deployment.md), PID/TGID tested |
| [zte_tpd](drivers/zte_tpd/) | [420,991 offline checks](docs/zte-tpd-reconstruction.md) | Partial reconstruction |

### Sensor investigation

[Consumer investigation](docs/consumer-investigation.md) · [NX809J Sensor Game](https://github.com/Coding-BR/NX809J-Sensor-Game)

### Device lab

[NX809J Lab prototype](lab-app/README.md) provides a USB client and a debug Android app for read-only sensor diagnostics. Version 0.4.0 provides a headless, read-only service and a fixed read-only probe query for the game. A standalone Magisk boot helper passed the reboot test. USB startup remains available as a fallback. Earlier version 0.2.0 passed isolated write-and-restore tests and physical sensor sampling.

### How to verify

- Run `python3 tests/run_host.py` from the repository root with Python 3 and Clang. The suite builds each test twice and saves logs in .build/. See the [results](validation/host.json).
- For the historical IMEM probe experiment, see the [guide in Portuguese](docs/imem.md), [Magisk service](magisk/nx809j_imem_probe/service.sh) and [device results](validation/imem.txt).
- ARM64 builds used diagnostic symbol references. Host tests simulate hardware. A PASS does not certify complete ABI compatibility or safe installation. The [protected pair](docs/zte-misc-device-result.md) passed the specific device checks documented there.

### Source and contributions

Based on [Coding-BR/zte-kernel-nx809j-drivers](https://github.com/Coding-BR/zte-kernel-nx809j-drivers), with changes from the integration tree. See the source notices and [GPL v2](LICENSE).

To contribute a driver, create drivers/NAME with source, Makefile and tests. Update tests/run_host.py and record evidence in validation/. Report builds, simulations and device tests separately. Use magisk/NAME for Magisk variants. Keep proprietary modules, backups and private keys out of the repository.

[Português ↓](#portugues)

<a id="portugues"></a>
## Português

[Consultar os 305 módulos do fornecedor](inventory/pt.md) · [CSV](inventory/vendor_dlkm.csv) · [Método](inventory/README.md)

13 candidatos com o mesmo nome · 292 sem candidato correspondente neste repositório.

**A reconstrução dos drivers está incompleta.** A lista histórica abaixo cobre apenas parte do NX809J. Consulte o [painel atual](inventory/device-status.md) para as identidades ativas. A reconstrução do `zte_tpd` ainda é parcial. A variante isolada do IMEM serve para testar um desses candidatos.

O levantamento no aparelho encontrou **305 arquivos de módulos** em `vendor_dlkm` e **103** em `system_dlkm`. Essas contagens excluem os módulos das imagens de inicialização. Parte dos módulos pode já ter código-fonte público em projetos do Linux, do Android GKI ou da Qualcomm.

O [inventário do slot ativo](inventory/device-module-counts.md) também inclui as imagens de inicialização e o módulo separado do fornecedor. A identificação dos fontes e a comparação dos binários continuam. Até lá, **não sabemos quantos drivers ainda precisam de reconstrução**.

As variantes [IMEM](docs/imem.md) e [sensor](docs/game-probe-integration.md) foram validadas em paralelo aos originais via Magisk. O sensor foi posteriormente [substituído](docs/sensor-full-replacement-result.md) e assinado Coding-BR. A rotação física controlada segue sem validação. O [substituto zte_imem_info](docs/imem-deployment-result.md) está ativo e assinado Coding-BR. O [zlog_exception](docs/zlog-exception-deployment.md) também está ativo e passou pelo teste de escrita.

| Fonte | Teste local | Estado |
|---|---|---|
| [nx809j_imem_probe](drivers/nx809j_imem_probe/) | PASS | Validado anteriormente via Magisk, removido do aparelho |
| [zlog_common](drivers/zlog_common/) | PASS | [Substituto Coding-BR ativo](docs/zlog-common-deployment.md), sonda aprovada |
| [zlog_exception](drivers/zlog_exception/) | PASS | [Substituto Coding-BR ativo](docs/zlog-exception-deployment.md), teste limitado no aparelho |
| [zte_charger_policy](variants/protected/zte_charger_policy/) | PASS | [Coding-BR ativo](docs/zte-misc-device-result.md), vínculo e leituras de callbacks verificados |
| [zte_fingerprint](drivers/zte_fingerprint/) | PASS | Compilação experimental, sem ensaio físico do candidato |
| [zte_imem_info](drivers/zte_imem_info/) | PASS | [Substituto Coding-BR ativo](docs/imem-deployment-result.md) |
| [zte_ir](drivers/zte_ir/) | PASS | [Substituto ativo](docs/zte-ir-deployment.md) · [89 casos emulados](docs/zte-ir-review.md), emissão física pendente |
| [zte_led](drivers/zte_led/) | PASS | [v2 ativo, RGB físico pendente](docs/zte-led-deployment-v2.md) · [revisão](docs/zte-led-review.md) |
| [zte_misc](variants/protected/zte_misc/) | PASS | [Coding-BR ativo](docs/zte-misc-device-result.md), seis leituras de callbacks verificadas |
| [zte_power_supply](variants/u30-reference/zte_power_supply/) | PASS | [28/28 CRCs, QEMU ARM64 aprovado, boot e identidade verificados](docs/zte-power-supply-crc-result.md) |
| [zte_ramdisk_reboot](drivers/zte_ramdisk_reboot/) | PARCIAL | [Emulação offline aprovada](docs/zte-ramdisk-reboot-reconstruction.md), CRC de exportação coincidente, layout divergente |
| [kmparam](drivers/kmparam/) | CORRESPONDÊNCIA OFFLINE | [13/13 funções em bytes](docs/kmparam-reconstruction.md), 6 importações do kernel e 11 exportações, sem ensaio físico |
| [zte_reboot_ext](drivers/zte_reboot_ext/) | PARCIAL | [31 CRCs do kernel e um provedor parcial](docs/zte-reboot-ext-partial.md), 8/14 funções em bytes, sem ensaio físico |
| [zte_sensor_sensitivity](drivers/zte_sensor_sensitivity/) | PASS | [Ciclo de vida e sysfs revisados](docs/sensor-sensitivity.md), substituto ativo, assinado Coding-BR |
| [zte_stats_info](drivers/zte_stats_info/) | PASS | [Substituto Coding-BR ativo](docs/zte-stats-info-deployment.md), PID/TGID testados |
| [zte_tpd](drivers/zte_tpd/) | [420.991 verificações offline](docs/zte-tpd-reconstruction.md) | Reconstrução parcial |

### Investigação dos sensores

[Investigação dos consumidores](docs/consumer-investigation.md) · [NX809J Sensor Game](https://github.com/Coding-BR/NX809J-Sensor-Game)

### Laboratório no aparelho

O [protótipo NX809J Lab](lab-app/README.md) inclui cliente USB e aplicativo Android de depuração para diagnóstico de sensores em somente leitura. A versão 0.4.0 oferece serviço sem interface e consulta somente de leitura da variante para o jogo. O auxiliar independente do Magisk passou no teste de reinicialização. O cliente USB também pode iniciar o serviço. A versão 0.2.0 passou nos testes de escrita com restauração na variante isolada e de coleta dos sensores.

### Como verificar

- Execute `python3 tests/run_host.py` na raiz com Python 3 e Clang. A suíte compila cada teste duas vezes e grava os logs em .build/. Veja o [resumo](validation/host.json).
- Para consultar o experimento histórico da sonda IMEM, consulte o [guia](docs/imem.md), o [serviço Magisk](magisk/nx809j_imem_probe/service.sh) e o [resultado no aparelho](validation/imem.txt).
- A compilação ARM64 usou referências de símbolos diagnósticas. Os testes locais simulam o hardware. Um PASS não certifica ABI completa ou segurança de instalação. O [par protegido](docs/zte-misc-device-result.md) passou pelas verificações específicas no aparelho.

### Origem e contribuições

Base em [Coding-BR/zte-kernel-nx809j-drivers](https://github.com/Coding-BR/zte-kernel-nx809j-drivers), com alterações na árvore integrada. Consulte os avisos dos fontes e a [GPL v2](LICENSE).

Para incluir um driver, crie drivers/NOME com fonte, Makefile e testes. Atualize tests/run_host.py e registre as evidências em validation/. Separe compilação, simulação e teste no aparelho. Reserve magisk/NOME para variantes que usam esse mecanismo. Mantenha módulos proprietários, backups e chaves privadas fora do repositório.

[English ↑](#english)

**QCE50 offline / Offline.** `qce50_dlkm`: 59/59 funções / functions, 78/78 CRCs, 19/19 exportações / exports. Nenhuma instalação / No installation. [Auditoria / Audit](docs/qce50-dlkm-reconstruction.md).

**QCE device / Dispositivo QCE.** `qcedev-mod_dlkm`: 46/46 funções / functions, 91/91 CRCs. A ABI de memória permanece em revisão / Memory ABI review remains open. [Auditoria / Audit](docs/qcedev-mod-dlkm-reconstruction.md).

**TZ log offline / Log TZ.** `tz_log_dlkm`: 19/19 funções / functions, 51/51 CRCs. O provedor SCM segue em revisão / SCM provider review remains open. [Auditoria / Audit](docs/tz-log-dlkm-reconstruction.md).

**SMMU proxy offline.** `smmu_proxy_dlkm`: 11/11 funções / functions, 38/38 CRCs de importação coincidentes / matching import CRCs. Provedores / Providers: 28 do kernel compilado / compiled kernel, 9 de provedores SM8850 compilados / compiled SM8850 providers, 1 original. [Auditoria / Audit](docs/smmu-proxy-dlkm-reconstruction.md).

**Sysmon offline / Sysmon offline.** `qcom_sysmon`: 21/21 funções / functions, 50/50 CRCs, 4/4 exportações / exports. Sem teste físico / No hardware test. [Auditoria / Audit](docs/qcom-sysmon-reconstruction.md).

**Sys PM VX offline / Sys PM VX offline.** `sys_pm_vx`: 22/22 funções / functions, 42/42 CRCs. Provedor QMP pendente / QMP provider pending. [Auditoria / Audit](docs/sys-pm-vx-reconstruction.md).

**PMIC GLINK debug offline / PMIC GLINK debug offline.** `pmic-glink-debug`: 12/12 funções / functions, 28/28 CRCs. [Auditoria / Audit](docs/pmic-glink-debug-reconstruction.md).

**Charger ulog offline / Charger ulog offline.** `charger-ulog-glink`: 18/18 funções / functions, 34/34 CRCs. [Auditoria / Audit](docs/charger-ulog-glink-reconstruction.md).

**altmode-glink · Provedor de logging observado.** [Leitura do NX809J](validation/qcom-ipc-logging-live-ownership.json) confirmou a propriedade dos símbolos. [40 consumidores locais](validation/qcom-ipc-logging-consumers.json) concordam nos CRCs. O binário do provedor e os CRCs em execução permanecem sem verificação direta. / Live ownership was observed read-only. The provider binary remains unverified.

**Altmode e bateria offline / Altmode and battery offline.** [altmode-glink](docs/altmode-glink-reconstruction.md) · [qti_battery_debug](docs/qti-battery-debug-reconstruction.md).

**Remoteproc comum offline / Common remoteproc offline.** `rproc_qcom_common`: 48/48 funções / functions, 82/82 CRCs, 22/22 exportações / exports. Provedor SMEM pendente / SMEM provider pending. [Auditoria / Audit](docs/rproc-qcom-common-reconstruction.md).

**UCSI offline / UCSI offline.** `ucsi_qti_glink`: 17/17 funções / functions, 39/39 CRCs. Logging pendente / Logging provider pending. [Auditoria / Audit](docs/ucsi-qti-glink-reconstruction.md).

**Sysmon de subsistemas offline / Subsystem Sysmon offline.** `sysmon_subsystem_stats`: 20/20 funções / functions, 28/28 CRCs, 7/7 exportações / exports. SMEM pendente / SMEM provider pending. [Auditoria / Audit](docs/sysmon-subsystem-stats-reconstruction.md).

**Estatísticas Qualcomm offline / Qualcomm stats offline.** `qcom_stats`: 34/34 funções / functions, 53/53 CRCs, 11/11 exportações / exports. Dependências em revisão / Dependency review. [Auditoria / Audit](docs/qcom-stats-reconstruction.md).

**Temperatura da bateria offline / Battery temperature offline.** qti_btl: 14/14 funções / functions, 17/17 CRCs, 0 exportações / exports. Provedor hwmon em revisão / hwmon provider under review. [Auditoria / Audit](docs/qti-btl-reconstruction.md).

**Telemetria da CPU offline / CPU telemetry offline.** cpuss_telemetry: 13/13 funções / functions, 35/35 CRCs, 2/2 exportações / exports. Revisão de memória SCMI pendente / SCMI memory review pending. [Auditoria / Audit](docs/cpuss-telemetry-reconstruction.md).

**Monitor de baixa energia offline / Low-power monitor offline.** qcom_lpm_monitor: 10/10 funções / functions, 34/34 CRCs, 1/1 exportação / export. Revisão de dados QMI pendente / QMI data review pending. [Auditoria / Audit](docs/qcom-lpm-monitor-reconstruction.md).

**SDEI offline.** qcom_sdei: 7/7 funções / functions, 14/14 CRCs, 12 casos ARM64. Firmware real pendente / Real firmware untested. [Auditoria / Audit](docs/qcom-sdei-reconstruction.md).

**Compartilhamento de dados de potência offline / Power data sharing offline.** qti_ptd_share: 8/8 funções / functions, 24/24 CRCs. ABI em revisão / ABI under review. [Auditoria / Audit](docs/qti-ptd-share-reconstruction.md).

**Telemetria de potência offline / Power telemetry offline.** qti_power_telemetry: 22/22 funções / functions, 50/50 CRCs. ABI em revisão / ABI under review. [Auditoria / Audit](docs/qti-power-telemetry-reconstruction.md).

**Framework de potência offline / Power framework offline.** qptf: 39/39 funções / functions, 29/29 CRCs, 12/12 exportações / exports. [Auditoria / Audit](docs/qptf-reconstruction.md).

**Estatísticas térmicas de frequência da CPU offline / CPU thermal frequency statistics offline.** lmh_stats: 13/13 funções / functions, 34/34 CRCs. [Auditoria / Audit](docs/lmh-stats-reconstruction.md).

**Leitura de rastros Gunyah offline / Gunyah trace reading offline.** gunyah_trace: 12/12 funções / functions, 42/42 CRCs. [Auditoria / Audit](docs/gunyah-trace-reconstruction.md).

**Relógios de depuração Alor offline / Alor debug clocks offline.** debugcc-alor: 2/2 funções / functions, 12/12 CRCs, 106 casos ARM64. Provedores e hardware pendentes / Providers and hardware remain unverified. [Auditoria / Audit](docs/debugcc-alor-reconstruction.md).

**Monitor SLC offline / SLC monitor offline.** slc_perfmon: 16/16 funções / functions, 43/43 CRCs. ABI em revisão / ABI under review. [Auditoria / Audit](docs/slc-perfmon-reconstruction.md).

**Alocação de cache offline / Cache allocation offline.** qcom_cache_allocation: 62/62 funções / functions, 48/48 CRCs. Sem teste no aparelho / No device test. [Auditoria / Audit](docs/qcom-cache-allocation-reconstruction.md).

**GLINK offline.** glink_probe: 9/9 funções / functions, 27/27 CRCs. ABI em revisão / ABI under review. [Auditoria / Audit](docs/glink-probe-reconstruction.md).

**CPUCP offline.** cpucp_log: 34/34 funções / functions, 60/60 CRCs. ABI em revisão / ABI under review. [Auditoria / Audit](docs/cpucp-log-reconstruction.md).

**dmesg_dumper offline.** 18/18 funções / functions, 63/63 CRCs. ABI em revisão / ABI under review. [Auditoria / Audit](docs/dmesg-dumper-reconstruction.md).

**gh_panic_notifier offline.** 15/15 funções / functions, 58/58 CRCs. ABI em revisão / ABI under review. [Auditoria / Audit](docs/gh-panic-notifier-reconstruction.md).

**BCL PMIC5 offline.** 20/20 funções / functions, 39/39 CRCs e 3.136 casos ARM64 / ARM64 cases. ABI e hardware em revisão / ABI and hardware under review. [Auditoria / Audit](docs/bcl-pmic5-reconstruction.md).

**Governador LPM offline / LPM governor offline.** qcom_lpm: 86/86 funções / functions, 73/73 CRCs. ABI em revisão / ABI under review. [Auditoria / Audit](docs/qcom-lpm-reconstruction.md).

**PDR offline.** pdr_interface: 14/14 funções / functions, 46/46 CRCs, 4/4 exportações / exports. [Auditoria / Audit](docs/pdr-interface-reconstruction.md).

**RMNET Core offline.** 443/443 símbolos de função / function symbols, 156/156 CRCs, 140/140 exportações / exports. [Auditoria / Audit](docs/rmnet-core-reconstruction.md).

**QCOM GLINK offline.** 49/50 funções idênticas / identical functions, 81/81 CRCs, 16/16 exportações / exports. Limites de memória corrigidos em 10.584 casos ARM64 / memory bounds corrected in 10,584 ARM64 cases. [Auditoria / Audit](docs/qcom-glink-reconstruction.md).

**IPA late init offline.** ipanetm: 2/2 funções / functions, 8/8 CRCs, runtime normalizado e vermagic conferidos, 72 casos ARM64. Provedor IPC e hardware pendentes / IPC provider and hardware remain unverified. [Auditoria / Audit](docs/ipanetm-reconstruction.md).

**TLMM Gunyah offline.** gh_tlmm_vm_mem_access: 9/9 funções / functions, 34/34 CRCs. ABI em revisão / ABI under review. [Auditoria e falha de alocação / Audit and allocation issue](docs/gh-tlmm-vm-mem-access-reconstruction.md).

**USB M31 eUSB2 offline.** phy-msm-m31-eusb2: 16/16 funções / functions, 46/46 CRCs. ABI em revisão / ABI review. [Auditoria / Audit](docs/phy-msm-m31-eusb2-reconstruction.md).

**USB QMP SuperSpeed offline.** phy-msm-ssusb-qmp: 14/14 funções / functions, 42/42 CRCs. Comparação offline / Offline match. [Auditoria / Audit](docs/phy-msm-ssusb-qmp-reconstruction.md).

**Qualcomm M31 eUSB2 offline.** phy-qcom-m31-eusb2: 12/12 funções / functions, 37/37 CRCs. [Auditoria e ajuste opcional / Audit and optional fix](docs/phy-qcom-m31-eusb2-reconstruction.md).

**SLIMbus offline.** 38/38 funções / functions, 51/51 CRCs, 27/27 exportações / exports. [Auditoria / Audit](docs/slimbus-reconstruction.md).

**BAM DMA offline.** 33/33 funções idênticas, 82/82 CRCs e 5.088 casos simulados. A variante opcional de energia altera o comportamento em falhas. / 33/33 identical functions, 82/82 CRCs and 5,088 simulated cases. The optional PM variant changes failure behavior. [Auditoria / Audit](docs/bam-dma-reconstruction.md).

**QMP combo offline.** phy-qcom-qmp-combo: 39/39 funções / functions, 61/61 CRCs. [Auditoria / Audit](docs/phy-qcom-qmp-combo-reconstruction.md).

**CoreSight CTI offline.** 90/90 símbolos de função / function symbols, 84/84 CRCs. [Auditoria / Audit](docs/coresight-cti-reconstruction.md).

**CoreSight TPDM offline.** 50/50 funções / functions, 41/41 CRCs. ABI em revisão / ABI under review. [Auditoria / Audit](docs/coresight-tpdm-reconstruction.md).

**zsmalloc offline.** 30/30 funções / functions, 46/46 CRCs, 12/12 exportações / exports. [Auditoria / Audit](docs/zsmalloc-reconstruction.md).

**USB cdev offline.** usb_f_cdev: 45/45 funções / functions, 75/75 CRCs. [Auditoria / Audit](docs/usb-f-cdev-reconstruction.md).

**USB ccid offline.** usb_f_ccid: 28/28 funções / functions, 50/50 CRCs. [Auditoria / Audit](docs/usb-f-ccid-reconstruction.md).

**USB qdss offline.** usb_f_qdss: 27/27 funções / functions, 54/54 CRCs. [Auditoria / Audit](docs/usb-f-qdss-reconstruction.md).

**USB GSI offline.** 85/85 funções / functions, 109/109 CRCs, 16/16 exportações / exports. ABI em revisão / ABI under review. [Auditoria / Audit](docs/usb-f-gsi-reconstruction.md).

**msm_sysstats offline.** 13/13 funções / functions, 48/48 CRCs. Comparação offline aprovada com ABI em revisão. [Auditoria / Audit](docs/msm-sysstats-reconstruction.md).

**qti_pmic_glink offline.** 15/15 funções / functions, 61/61 CRCs. Comparação parcial offline com CRC de exportação divergente. [Auditoria / Audit](docs/qti-pmic-glink-reconstruction.md).

**qcom_spss offline.** 23/23 funções / functions, 74/74 CRCs, 2/2 exportações / exports. ABI em revisão / ABI under review. [Auditoria / Audit](docs/qcom-spss-reconstruction.md).

**bwmon offline.** 85/85 funções / functions, 65/65 CRCs. ABI em revisão / ABI under review. [Auditoria / Audit](docs/bwmon-reconstruction.md).

**qcom-spmi-adc5-gen3 offline.** 26/26 funções / functions, 56/56 CRCs. ABI em revisão / ABI under review. [Auditoria / Audit](docs/qcom-spmi-adc5-gen3-reconstruction.md).

**zte_reboot_ext parcial / partial.** 8/14 funções / functions, 32/32 CRCs, 4.453 cenários emulados / emulated scenarios. [Revisão / Review](docs/zte-reboot-ext-partial.md).

**bt_fm_swr offline.** 28/28 funções / functions, 25/25 CRCs. [Auditoria / Audit](docs/bt-fm-swr-reconstruction.md).

**btfmcodec offline.** 59/59 funções / functions, 64/64 CRCs, layout normalizado / normalized layout. [Auditoria / Audit](docs/btfmcodec-reconstruction.md).

**msm_geni_serial offline.** 89/89 funções / functions, 136/136 CRCs. ABI em revisão / ABI under review. [Auditoria / Audit](docs/msm-geni-serial-reconstruction.md).

**synx-driver · Parcial / Partial.** 144/216 funções / functions, 105/105 CRCs importados / imports e 28/28 exportados / exports. As seções ainda divergem / Sections still differ. [Revisão / Review](docs/synx-driver-reconstruction.md).

**msm_hw_fence · Correspondência offline / Offline match.** 217/217 funções / functions, 108/108 CRCs importados / imports e 22/22 exportados / exports. [Auditoria e fontes / Audit and sources](docs/msm-hw-fence-reconstruction.md). Sem instalação no aparelho / No device installation.

**Controle RMNET offline.** [rmnet_ctl](docs/rmnet-ctl-reconstruction.md) coincide em 16/16 funções, 27/27 CRCs importados e 6/6 exportados. A atribuição do provedor de log IPC ainda requer revisão. Nada foi instalado.

**RMNET control offline.** [rmnet_ctl](docs/rmnet-ctl-reconstruction.md) matches 16/16 functions, 27/27 import CRCs and 6/6 exports. IPC logging provider ownership still needs review. Nothing was installed.

**IPCLITE offline.** [ipclite_test](docs/ipclite-test-reconstruction.md) coincide em 24/24 funções e 45/45 CRCs importados. Nada foi instalado.

**IPCLITE offline.** [ipclite_test](docs/ipclite-test-reconstruction.md) matches 24/24 functions and 45/45 import CRCs. Nothing was installed.

**Comunicação IPCLITE offline.** [ipclite](docs/ipclite-reconstruction.md) coincide em 56/56 funções, 50/50 CRCs importados e 22/22 exportados. Nada foi instalado.

**IPCLITE communication offline.** [ipclite](docs/ipclite-reconstruction.md) matches 56/56 functions, 50/50 import CRCs and 22/22 exports. Nothing was installed.

**SPSS offline.** [spss_utils](docs/spss-utils-reconstruction.md) coincide em 16/16 funções e 52/52 CRCs importados. Nada foi instalado.

**SPSS offline.** [spss_utils](docs/spss-utils-reconstruction.md) matches 16/16 functions and 52/52 import CRCs. Nothing was installed.

## AW882xx · Resultado offline / Offline result

`aw882xx_dlkm` coincidiu em 294/294 funções e 77/77 CRCs de importação. O áudio físico e a aceitação pelo kernel seguem sem teste. Nada foi instalado nesta rodada. / The module matched 294/294 functions and 77/77 import CRCs. Physical audio and kernel acceptance remain untested. Nothing was installed in this round. [Relatório / Report](docs/aw882xx-dlkm-reconstruction.md).

## WCD core · Revisão offline / Offline review

`wcd_core_dlkm` coincidiu em 53/53 funções, 57/57 CRCs de importação e 27/27 de exportação. A propriedade do provedor pinctrl segue inferida. Nada foi instalado. / Provider ownership remains inferred. Nothing was installed. [Relatório / Report](docs/wcd-core-dlkm-reconstruction.md).

## HFI core · Resultado offline / Offline result

`msm_hfi_core` coincidiu em 113/113 funções, 94/94 CRCs de importação e 10/10 de exportação. O firmware e a aceitação pelo kernel seguem sem teste. Nada foi instalado. / Firmware communication and kernel acceptance remain untested. Nothing was installed. [Relatório / Report](docs/msm-hfi-core-reconstruction.md).

**spcom · Correspondência offline / Offline match.** 31/31 funções / functions, 73/73 CRCs importados / imports, 3.036 cenários ARM64 / ARM64 scenarios. Provedor IPC ainda inferido / IPC provider ownership remains inferred. [Auditoria / Audit](docs/spcom-reconstruction.md). Sem instalação / No installation.

**hvc_gunyah · Correspondência offline / Offline match.** 11/11 funções / functions, 26/26 CRCs e / and 8 tipos do provedor / provider types. Revisão do provedor pendente / Provider review pending. [Auditoria / Audit](docs/hvc-gunyah-reconstruction.md). Sem instalação / No installation.

**mpam · Correspondência offline / Offline match.** 19/19 funções / functions, 14/14 CRCs importados / imports e 10/10 exportados / exports. Revisão do provedor pendente / Provider review pending. [Auditoria / Audit](docs/mpam-driver-reconstruction.md). Sem instalação / No installation.

**msm_memshare · Correspondência offline / Offline match.** 16/16 funções / functions, 54/54 CRCs importados / imports. Revisão do provedor SCM pendente / SCM provider review pending. [Auditoria / Audit](docs/msm-memshare-reconstruction.md). Sem instalação / No installation.

**qcom_q6v5 · Parcial / Partial.** 18/22 funções coincidem em bytes, 47/47 CRCs importados e 13/13 exportados. A emulação comparou 17.115 cenários sem divergências nos campos observados. / 18/22 functions match in raw bytes, with 47/47 import and 13/13 export CRCs. Emulation found no differences in 17,115 scenarios. [Auditoria de provedores / Provider audit](docs/qcom-q6v5-source-abi.md). Sem instalação / No installation.

**Q6V5 PAS · Correspondência offline / Offline match.** 36/36 funções / functions, 142/142 CRCs importados / imports, 1/1 exportado / export. Três tipos externos divergem / Three external types differ. [Auditoria / Audit](docs/q6v5-pas-reconstruction.md). Sem instalação / No installation.

**qrtr-gunyah · Correspondência offline / Offline match.** 12/12 funções / functions, 58/58 CRCs importados / imports. Quatro tipos externos ainda divergem / Four external types still differ. [Auditoria / Audit](docs/qrtr-gunyah-reconstruction.md). Sem instalação / No installation.

**Pesquisa Realme / Realme research.** [Fontes consultadas e ensaios divergentes / Sources reviewed and differing trials](references/nx809j-realme-source-review/SOURCE.md). Nenhuma dessas tentativas foi instalada / None of these trials was installed.

**Pesquisa OnePlus / OnePlus research.** [Ensaios de bateria, Q6V5 e I3C](references/nx809j-oneplus-source-review/SOURCE.md) ainda divergem / still differ. Nenhum foi instalado / None was installed.

**STM core offline.** Composição de dois objetos recuperada, 47/54 funções idênticas, 72/72 CRCs de importação e 9/9 de exportação. / Two-object build recovered, 714 ARM64 scenarios. [Revisão / Review](docs/stm-core-reconstruction.md).

**coresight-tmc · comparação offline / offline comparison.** 112/112 funções, 141/141 CRCs de importação e 11/11 de exportação coincidem. A comparação normalizada passou em duas compilações reproduzíveis. O módulo permanece sem assinatura e não foi instalado. O provedor IOMMU foi inferido. / Hardware remains untested and IOMMU ownership is inferred. [Revisão / Review](docs/coresight-tmc-reconstruction.md).

**2026-12-29 · clk-scmi e icc-debug.** 16/16 e 8/8 funções, 12/12 e 21/21 CRCs de importação e 0 e 2/2 exportações. Sem instalação. / Offline matches, uninstalled. [Relatório / Report](docs/boot-clk-scmi-icc-debug-reconstruction.md).

**2026-12-29 · qcom_scmi_vendor e cmd-db.** 7/7 e 11/11 funções, 7/7 e 18/18 CRCs de importação e 0 e 6/6 exportações. Sem instalação. / Offline matches, uninstalled. [Relatório / Report](docs/boot-scmi-vendor-cmd-db-reconstruction.md).

**2026-12-29 · proxy-consumer, debug-regulator, qcom_llcc_pmu.** 10/10, 31/31 e 15/15 funções coincidem offline. Sem instalação. [Relatório / Report](docs/boot-regulator-llcc-reconstruction.md). O [índice de progresso](docs/offline-progress-index.md) separa evidência offline e histórico do aparelho.

**2026-12-29 · Lote vendor_dlkm.** 14 candidatas passaram nas comparações locais de funções, seções e CRCs gerados de fontes do kernel. Nada foi instalado. / 14 offline matches, uninstalled. [Resultados e fontes / Results and sources](docs/vendor-source-crc-batch.md).

**Segundo lote vendor_dlkm.** Mais seis candidatas coincidiram nas comparações offline. Nada foi instalado. / Six additional offline matches, uninstalled. [Relatório / Report](docs/vendor-source-crc-batch-2.md).

**Terceiro lote vendor_dlkm.** Três candidatas coincidiram offline, incluindo a adaptação documentada de `qcom_dynamic_ramoops`. Sem instalação. / Three offline matches, uninstalled. [Relatório / Report](docs/vendor-source-crc-batch-3.md).

**Fontes alternativas SM8850.** Seis candidatas passaram na comparação offline. Nenhuma foi instalada. / Six offline matches, uninstalled. [Resultados / Results](docs/oneplus-source-crc-batch.md).

**ifas_inner.** A comparação offline passou para as duas funções e seis exportações. Sem instalação. / Offline match, uninstalled. [Relatório / Report](docs/ifas-inner-reconstruction.md).

**iommu-logger e gh_dbl.** As opções de compilação foram identificadas e as comparações offline passaram. Sem instalação. / Build options identified and offline comparisons passed. [Relatório / Report](docs/iommu-gunyah-config-reconstruction.md).

**qcom-ipcc.** 14/14 funções e 29/29 CRCs de importação coincidem offline. Sem instalação. / Offline match, uninstalled. [Relatório / Report](docs/qcom-ipcc-reconstruction.md).

**SMEM, CPUCP, RTC e TZMEM.** Quatro candidatas passaram na comparação offline com CRCs do kernel. Sem instalação. / Four offline matches, uninstalled. [Relatório / Report](docs/smem-cpucp-source-reconstruction.md).

**PCIe PDC, USB e pinctrl.** Três candidatas coincidiram offline com CRCs do kernel. Sem instalação. / Three offline matches, uninstalled. [Relatório / Report](docs/pcie-usb-pinctrl-source-reconstruction.md).

**minidump · Parcial / Partial.** A candidata de diagnóstico reproduziu 74/77 funções. As diferenças de código e a validação dos provedores permanecem pendentes. Sem instalação. [Investigação / Investigation](docs/minidump-partial-reconstruction.md).

**Sysmon e provedores · ABI por fontes / Source ABI.** `qcom_sysmon` e `qmi_helpers` coincidem em 21/21 funções cada. `rproc_qcom_common` permanece parcial com 43/48 funções em bytes e oito imports de provedores originais. Sem instalação nesta rodada. / Remoteproc remains partial. No installation in this round. [Relatório bilíngue / Bilingual report](docs/qcom-sysmon-source-abi.md).

**CPUCP FAST · Comparação offline / Offline comparison.** 5/5 funções e 15/15 CRCs coincidem. O tipo WALT foi conferido por sonda, com implementação do provedor ainda pendente. Sem instalação. / WALT implementation remains unverified. [Relatório / Report](docs/cpucp-fast-source-abi.md).

**qpace_drv · ensaio no NX809J / NX809J trial.** [Boot e identidade confirmados](docs/qpace-drv-device-trial.md). Os 44 CRCs de importação, 10 de exportação, 1.856 cenários de operações e 30 de plataforma coincidiram em simulação. O caminho de dados físico permanece sem teste. / The physical data path remains unverified.

**UFS Crypto e Qualcomm ICE · Offline.** 5/5 e 17/17 funções coincidem. Os CRCs SCM/QTEE foram conferidos por sondas de tipos, com as implementações ainda pendentes de validação. Sem instalação. / SCM/QTEE implementations remain unverified. [Relatório / Report](docs/ufs-ice-source-abi.md).

**MSM GPI · Offline.** 53/53 funções, 78 CRCs do kernel, seis CRCs de provedores e 13/13 exportações com KCFI coincidem. IPC e SMEM continuam parcialmente validados. Sem instalação. / IPC and SMEM implementations remain partially validated. [Relatório / Report](docs/msm-gpi-source-abi.md).

**LED pattern trigger · Offline.** 17/17 funções e 28/28 CRCs gerados das fontes locais coincidem. Sem instalação. / No installation. [Relatório / Report](docs/ledtrig-pattern-source-abi.md).

**STM console, ftrace e heartbeat · Offline.** Cada candidata coincide em 5/5 funções. Os CRCs do provedor `stm_core` coincidem, com implementação ainda parcial. Sem instalação. / Provider implementation remains partial. [Relatório / Report](docs/stm-sources-abi.md).

**SCM/QTEE · Revisão adicional.** Os 10 CRCs usados pelo ICE coincidem com exportações geradas da fonte. Cinco funções coincidem em bytes e sete após normalização de chamadas internas. Sem instalação. / SCM remains partial. [Revisão / Review](docs/ice-scm-source-review.md).

**Emulação UFS Crypto.** 120 cenários sintéticos passaram, incluindo inicialização e callbacks. Sem teste no aparelho. / 120 synthetic scenarios passed. [Detalhes / Details](docs/ufs-ice-source-abi.md#emulação-ufs--ufs-emulation).

**CQHCI · Offline.** 26/26 funções, 37/37 CRCs de importação e 6/6 exportações com KCFI coincidem. Sem instalação ou teste físico. / Offline match, uninstalled. [Relatório / Report](docs/cqhci-source-abi.md).

**msm_show_resume_irq · ativo no aparelho / live on device.** [Boot, identidade, vínculo e ciclo de tela confirmados](docs/msm-show-resume-device-trial.md). Suspensão profunda e entrega dos hooks permanecem sem comprovação. / Deep suspend and hook delivery remain unverified.


**repeater-qti-pmic-eusb2 · ensaio preparado / trial prepared.** [44/44 CRCs de importação, 3/3 de exportação e 5/5 KCFI](docs/repeater-eusb2-review.md) conferem. [Ensaio interrompido antes da gravação](docs/repeater-eusb2-device-trial.md) porque o TWRP não montou os dados. O original continua ativo. USB e carga da candidata permanecem sem teste. / Trial aborted before writing, with the original still active.


**st54jnfc · ativo no aparelho / live on device.** [Boot, identidade Coding-BR e vínculo I2C conferidos](docs/st54jnfc-device-trial.md). NFC físico permanece sem teste. / Physical NFC remains untested.


**aw86320 · candidato local / local candidate.** [44 CRCs e 23 etiquetas KCFI conferem](docs/aw86320-core-review.md). A pré-verificação passou. O original está ativo sem dispositivo I2C vinculado visível. A candidata não foi instalada. / No bound I2C device was visible; physical haptics remain unverified.


**pm8941-pwrkey · ativo no aparelho / live on device.** [Boot, identidade, vínculos e evento breve da tecla conferidos](docs/pm8941-pwrkey-device-trial.md). Pressão longa e suspensão permanecem sem teste. / Long press and suspend remain untested.

**Diagnóstico offline WCD USBSS I²C** · [Variante parcial usada como provedora do DWC3](docs/wcd-usbss-i2c-source-diagnostic.md). O histórico de ensaio no aparelho permanece separado. / Partial offline provider; device trial history remains separate.

**SYNX · candidata parcial offline / partial offline candidate.** [105/105 CRCs de importação, 28/28 de exportação e 26/26 KCFI](docs/synx-source-linked-review.md). A equivalência funcional permanece pendente. Sem instalação. / Functional equivalence remains unverified. No installation.

**KGSL · provedores offline / offline providers.** [441 CRCs do kernel e 31 de módulos de fonte](docs/kgsl-provider-coverage.md) coincidem. Duas versões esperadas permanecem sem correspondência. Duas revisões CodeLinaro foram comparadas. Sem instalação. / Two expected versions remain unresolved. No installation.

**msm_performance · candidata offline / offline candidate.** [23/23 funções brutas, 53/53 CRCs de importação, 1/1 de exportação e 1/1 KCFI](docs/msm-performance-source-review.md). A comparação normalizada coincidiu com mapeamentos documentados. Sem instalação. / Normalized comparison matched with documented mappings. No installation.

**mem_object · candidata offline / offline candidate.** [15/15 funções, 32/32 CRCs de importação e 4/4 de exportação](docs/mem-object-source-review.md). [Nova reprodução](validation/mem-object-refresh-20261231.json) passou. A [cópia assinada](validation/mem-object-signed-trial.json) passou na verificação CMS. O original está em vendor_boot e exige outra recuperação. Sem instalação. / CMS verified. Stock is in vendor_boot and needs a separate recovery procedure. No installation.

**si_core_module · candidata offline / offline candidate.** [68/68 funções, 70/70 CRCs de importação, 9/9 de exportação e 9/9 KCFI](docs/si-core-source-review.md). Comparação normalizada e reprodução passaram com as diferenças documentadas. Sem instalação. / Normalized comparison and reproducibility passed with documented differences. No installation.

**SPS · ativo / live.** [Boot, vínculo e quatro casos AES](docs/sps-drv-device-preflight.md) confirmados. Retomada ainda não testada. / Boot, binding and four AES cases verified. Resume untested.

**smcinvoke_dlkm · identidade falhou, restaurado / identity failed, restored.** [O original permanece no ramdisk vendor_boot](docs/smcinvoke-device-preflight.md). O [novo preparo local](validation/smcinvoke-boot-preflight.json) inclui três imagens. Nenhuma gravação de vendor_boot foi autorizada. / New local preparation covers three images. No vendor_boot write authorized.

**hdcp_qseecom_dlkm · candidata offline / offline candidate.** [78/78 funções, 22/22 CRCs de importação, 16/16 de exportação e 16/16 KCFI](docs/hdcp-source-review.md). Comparação normalizada e reprodução passaram. Sem instalação. / Normalized comparison and reproducibility passed. No installation.

**Reprodução no NVMe / NVMe reproduction.** [QSEECom e HDCP](docs/qseecom-hdcp-rebuild.md) passaram na cadeia offline com o proxy recompilado. Sem instalação. / Offline chain passed with the rebuilt proxy. No installation.

**QRTR · CRCs resolvidos offline.** [A revisão de energia](docs/qrtr-power-review.md) coincide em 145/145 CRCs de importação, 8/8 de exportação e 8/8 KCFI. A limpeza difere por segurança do rastreamento. Sem instalação. / [Offline power review](docs/qrtr-power-review.md#english) matches all stock CRCs. No installation.

**GLINK offline / GLINK local.** [Comparação com o original e limites de segurança / Stock comparison and safety bounds](docs/qcom-glink-stock-review.md) · 50/50 funções, 81/81 CRCs de importação e 16/16 de exportação na variante de diagnóstico. A variante corrigida permanece separada. Nada foi instalado. / The corrected variant remains separate. Nothing was installed.

**MHI host offline / MHI host local.** [Comparação com o original / Stock comparison](docs/mhi-host-source-review.md) · 215/215 funções, 134/134 CRCs de importação e 63/63 de exportação. Sem instalação ou teste físico. / No installation or hardware test.

**QRTR MHI offline / QRTR MHI local.** [Ligação com MHI reconstruído / Source-linked MHI](docs/qrtr-mhi-source-link.md) · 9/9 funções, 25/25 CRCs e 13 cenários emulados. A variante QRTR de diagnóstico tem risco ao descarregar. / The QRTR diagnostic provider is unsafe to unload.

**PCIe · provedores observados / observed providers.** [12/12 atribuições confirmadas por leitura](docs/pci-msm-drv-review.md#provedores-observados-e-nova-ligação--01012027--observed-providers-and-relink). Duas ligações diagnósticas idênticas, 201/201 CRCs de importação e 16/16 de exportação. Sem instalação. `vermagic`, BTF, remoteproc completo e hardware permanecem pendentes. / Diagnostic links reproduced. Hardware remains untested.

**FastRPC · configuração do aparelho / device configuration.** [184 CRCs diretos de fonte e 13 suítes ARM64](docs/frpc-adsprpc-offline-review.md) passaram. Uma função ainda difere em tamanho. Sem instalação. / One function still differs in size. No installation.

**`zte_tpd` · parcial / partial.** [156 CRCs de importação conferidos a partir de fontes e provedores](docs/zte-tpd-reconstruction.md#crcs-de-fonte-e-nova-ligação--01012027--source-crcs-and-relink). Duas ligações idênticas e 161 suítes locais passaram com diferenças documentadas. Só 112/359 nomes de funções coincidem na comparação normalizada. Sem instalação. / Full equivalence and hardware validation remain pending.

**`zte_tpd` · BTF em execução / runtime BTF.** [Nove layouts coincidem e duas cópias com BTF são reproduzíveis](validation/zte-tpd-runtime-btf-layouts-20270101.json). O driver continua parcial, sem instalação. / Nine layouts match and two split-BTF copies reproduce identically. The driver remains partial and uninstalled.

**`gh_msgq` · revisão adicional / additional review.** [Identidade ativa](validation/gh-msgq-live-build-id-20270101.json) e [BTF reproduzível](validation/gh-msgq-runtime-btf-20270101.json) conferidos. O original consta em vendor_boot. A aceitação e o uso físico da candidata seguem pendentes. / Stock is listed in vendor_boot. Candidate acceptance and hardware use remain untested.

**LLCC e MMRM · BTF.** [13 layouts LLCC](validation/llcc-runtime-btf-20270101.json) e [12 MMRM](validation/mmrm-runtime-btf-20270101.json) coincidem com o kernel em execução. [LLCC original](validation/llcc-live-build-id-20270101.json) e [MMRM de ensaio anterior](validation/mmrm-live-build-id-20270101.json) continuam ativos. As novas candidatas não foram instaladas. / New candidates remain uninstalled.

**EVA, FastRPC e PCIe · BTF do kernel.** [Comparação estruturada de 20 tipos compartilhados por candidata](docs/runtime-btf-review.md) e BTF dividido reproduzível. A equivalência completa e os testes físicos permanecem pendentes. / Selected shared types match and split BTF reproduces. Full equivalence and physical tests remain pending.

**`aw9620x` · ciclo de entrada / input lifecycle.** A [candidata revisada](docs/aw9620x-nx809j-offline-review.md#ciclo-de-entrada-revisado--01012027--input-lifecycle-review) passou em testes locais de limpeza, com diferença deliberada em relação ao original. [Build e CRCs](validation/aw9620x-input-lifecycle-build-20270101.json). A equivalência completa e o teste físico continuam pendentes. / The candidate remains partial and uninstalled.

**`aw9620x` · reset revisado / reset review.** [192 casos simulados coincidem após a correção](validation/aw9620x-soft-reset-after-20270101.json). A [candidata ainda é parcial](docs/aw9620x-nx809j-offline-review.md#reset-e-identificação--01012027--reset-and-identification), com diferenças de código e `vermagic`. Sem instalação. / The candidate remains partial and uninstalled.

**`zte_tpd` · parcial / partial.** [32 layouts selecionados coincidem](validation/zte-tpd-structured-btf-layouts-20270101.json). O [Build ID ativo corresponde ao original](validation/zte-tpd-live-identity-refresh-20270101.json). Código e `vermagic` ainda diferem. [Relatório](docs/zte-tpd-reconstruction.md). Sem instalação da candidata. / The candidate is uninstalled and full equivalence remains unverified.

**`zte_tpd` · retomada tipada / typed resume.** [409 cenários adicionais](validation/zte-tpd-resume-state-20270101.json) coincidiram em simulação. [A revisão](docs/zte-tpd-reconstruction.md#retomada-em-c-tipado--01012027--typed-resume) mantém o driver parcial e não instalado. / Full equivalence and physical validation remain pending.

**`zte_tpd` · entrega de toque tipada / typed touch dispatch.** [5.120 casos](validation/zte-tpd-touch-events-typed-20270101.json) e [486 limites](validation/zte-tpd-touch-boundaries-20270101.json) passaram em simulação. O driver continua parcial, sem teste físico ou instalação. [Relatório](docs/zte-tpd-reconstruction.md#entrega-de-toque-em-c-tipado--01012027--typed-touch-dispatch). / Full equivalence remains unverified.

**`zte_tpd` · leitura de flash tipada / typed flash read.** [5.472 casos](validation/zte-tpd-read-flash-20270101.json) coincidiram em simulação. O driver continua parcial, sem instalação ou teste físico. [Relatório](docs/zte-tpd-reconstruction.md#leitura-de-flash-em-c-tipado--01012027--typed-flash-read). / Full equivalence remains unverified.

**`zte_tpd` · configuração de boot tipada / typed boot configuration.** [3.360 casos](validation/zte-tpd-read-boot-layout-20270101.json) coincidiram em simulação. O driver continua parcial, sem instalação. [Relatório](docs/zte-tpd-reconstruction.md#configuração-de-boot-em-c-tipado--01012027--typed-boot-configuration). / Full equivalence remains unverified.

**`zte_tpd` · campos de toque em bits / report bits.** [6.720 casos](validation/zte-tpd-report-bits-20270101.json) coincidiram em simulação para os opcodes 5 e 6. O driver continua parcial, sem instalação. [Relatório](docs/zte-tpd-reconstruction.md#campos-de-toque-em-bits--01012027--typed-report-bits). / Full equivalence remains unverified.

**`zte_tpd` · campos de contato / touch object fields.** [27.120 casos](validation/zte-tpd-report-fields-20270101.json) coincidiram em simulação para os opcodes 7 a 14. O original segue ativo e a candidata permanece parcial. [Relatório](docs/zte-tpd-reconstruction.md#campos-de-cada-contato--01012027--touch-object-fields). / Full equivalence remains unverified.

**`zte_tpd` · campos globais / global fields.** [43.720 casos](validation/zte-tpd-report-global-fields-20270101.json) coincidiram em simulação. O driver continua parcial e sem instalação. [Relatório](docs/zte-tpd-reconstruction.md#campos-globais-do-toque--01012027--global-touch-fields). / Full equivalence remains unverified.

**`zte_tpd` · campos especiais / special fields.** [43.776 casos](validation/zte-tpd-report-special-20270101.json) coincidiram em simulação. O driver continua parcial e sem instalação. [Relatório](docs/zte-tpd-reconstruction.md#campos-especiais-e-callbacks-de-toque--01012027--special-fields-and-callbacks). / Full equivalence remains unverified.

**`zte_tpd` · parser estruturado / structured parser.** [1.200 laços adicionais](validation/zte-tpd-report-counted-loops-20270101.json) coincidiram em simulação. [170 suítes](validation/zte-tpd-structured-parser-suites-20270101.json) passaram na auditoria de escopo. A candidata continua parcial e não instalada. / Full equivalence remains unverified. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · limites de toque / touch limits.** [18.228 casos](validation/zte-tpd-limit-area-20270101.json) coincidiram em simulação. A candidata continua parcial e não instalada. / Full equivalence remains unverified. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · área de rejeição / ghost contact area.** [58.782 casos](validation/zte-tpd-ghost-area-20270101.json) coincidiram em simulação. A candidata continua parcial e não instalada. / Full equivalence remains unverified. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · rotação de toque / touch rotation.** [1.728 casos](validation/zte-tpd-touch-rotation-20270101.json) coincidiram em simulação após a correção do offset. A candidata continua parcial e não instalada. / Full equivalence remains unverified. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · pressão e movimento / touch press.** [6.000 estados](validation/zte-tpd-touch-press-state-20270101.json) coincidiram em simulação após a correção de bordas. A candidata continua parcial e não instalada. / Full equivalence remains unverified. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · liberação de toque / touch release.** [8.000 estados](validation/zte-tpd-touch-release-state-20270101.json) coincidiram em simulação. A candidata continua parcial e não instalada. / Full equivalence remains unverified. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · contatos fantasma / ghost contacts.** [9.000 casos](validation/zte-tpd-ghost-check-state-20270101.json) coincidiram em simulação. A candidata continua parcial e não instalada. / Full equivalence remains unverified. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · reinício de contatos fantasma / ghost reset work.** [256 casos](validation/zte-tpd-ghost-work-state-20270101.json) coincidiram em simulação. A candidata continua parcial e não instalada. / Full equivalence remains unverified. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · recuperação Synaptics / Synaptics ghost reset.** [12 cenários](validation/zte-tpd-syna-ghost-reset-state-20270101.json) coincidiram em simulação. A candidata continua parcial e não instalada. / Full equivalence remains unverified. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · leitores tipados / typed getters.** [3.000 casos](validation/zte-tpd-typed-getters-state-20270101.json) coincidiram em simulação. A candidata continua parcial e não instalada. / Full equivalence remains unverified. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · escritores tipados / typed setters.** [768 casos](validation/zte-tpd-typed-setters-state-20270101.json) coincidiram em simulação. A candidata continua parcial e não instalada. / Full equivalence remains unverified. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · níveis / level setters.** [3.528 casos](validation/zte-tpd-level-setters-state-20270101.json) coincidiram em simulação. A candidata continua parcial e não instalada. / Full equivalence remains unverified. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · liberação e reinício / input release and reset.** [1.212 cenários](validation/zte-tpd-input-reset-state-20270101.json) e [217 casos de reflash](validation/zte-tpd-input-reset-reflash-20270101.json) coincidiram em simulação. A candidata continua parcial e não instalada. / Full equivalence remains unverified. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · painel / panel.** [288 cenários](validation/zte-tpd-panel-callback-state-20270101.json) coincidiram em simulação. A candidata segue parcial, sem instalação. [Regressão offline](validation/zte-tpd-panel-callback-suites-20270101.json) concluída. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · interface de quadros / frame ioctl.** [864 cenários](validation/zte-tpd-frame-ioctl-state-20270101.json) coincidiram em simulação. Candidata parcial, sem instalação. / Full equivalence remains unverified. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · abertura e fechamento / open and release.** [12 cenários](validation/zte-tpd-open-release-state-20270101.json) coincidiram em simulação. [Regressão anterior](validation/zte-tpd-frame-ioctl-suites-20270101.json) concluída. A revisão atual segue parcial, sem instalação. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · sysfs.** [Informações e energia](validation/zte-tpd-sysfs-power-clean-suites-20270101.json) passaram na regressão offline. [Interrupções](validation/zte-tpd-sysfs-irq-state-20270101.json) coincidiram em 768 cenários simulados. A [regressão atual](validation/zte-tpd-sysfs-irq-suites-20270101.json) passou em 188 suítes. A revisão segue parcial, sem instalação. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · firmware sysfs.** A [regressão offline](validation/zte-tpd-sysfs-fw-update-suites-20270101.json) passou em 189 suítes. O teste de firmware usou serviços simulados. A revisão permanece parcial e sem instalação.

**zte_tpd · diretórios sysfs.** A [regressão offline](validation/zte-tpd-sysfs-dirs-suites-20270101.json) passou em 190 suítes. A revisão segue parcial e sem instalação.

**`zte_tpd` · leitores e diretórios de teste / readers and test directories.** A [regressão offline](validation/zte-tpd-typed-level-readers-suites-20270101.json) reuniu 193 suítes e 916.044 verificações. A candidata permanece parcial, sem instalação ou teste físico. / The candidate remains partial and has not been installed or physically tested. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · estados de toque / touch states.** A [regressão offline](validation/zte-tpd-state-readers-suites-20270101.json) reuniu 194 suítes e 918.204 verificações. A candidata permanece parcial, sem instalação ou teste físico. / The candidate remains partial and has not been installed or physically tested. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · comandos de estado / state commands.** A [regressão offline](validation/zte-tpd-state-writes-suites-20270101.json) reuniu 195 suítes e 918.288 verificações. A candidata permanece parcial, sem instalação ou teste físico. / The candidate remains partial and has not been installed or physically tested. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · comandos de caneta e headset / pen and headset commands.** A [regressão offline](validation/zte-tpd-number-writes-suites-20270101.json) reuniu 196 suítes e 918.352 verificações. A candidata permanece parcial, sem instalação ou teste físico. / The candidate remains partial and has not been installed or physically tested. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · comando de suspensão / suspend command.** A [regressão offline](validation/zte-tpd-suspend-command-suites-20270101.json) reuniu 197 suítes e 918.376 verificações. A candidata permanece parcial, sem instalação ou teste físico. / The candidate remains partial and has not been installed or physically tested. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · ruído, rotação e bloqueio de dedo / noise, rotation and finger lock.** [288 cenários de ruído](validation/zte-tpd-noise-rotation-noise-20270101.json), [120 leituras](validation/zte-tpd-noise-rotation-cached-reads-20270101.json) e [36 comandos de rotação](validation/zte-tpd-noise-rotation-display-setting-20270101.json) passaram em simulação. A [regressão](validation/zte-tpd-noise-rotation-suites-20270101.json) passou em 199 suítes. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · buffer de firmware / firmware buffer.** [123 cenários](validation/zte-tpd-fw-buffer-state-20270101.json) foram comparados em simulação, com nove estados de falha corrigidos de forma intencional. A [regressão](validation/zte-tpd-fw-buffer-suites-20270101.json) reuniu 200 suítes. A candidata permanece parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · firmware sysfs.** [432 cenários](validation/zte-tpd-fw-sysfs-state-20270101.json) passaram em simulação. A [regressão](validation/zte-tpd-fw-sysfs-suites-20270101.json) reuniu 201 suítes. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · GPIO e interrupção de tela / GPIO and display interrupt.** [80 cenários](validation/zte-tpd-gpio-state-20270101.json) passaram em simulação. A [regressão](validation/zte-tpd-gpio-suites-20270101.json) reuniu 202 suítes. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · desligamento e quadros / shutdown and frames.** [16 cenários](validation/zte-tpd-shutdown-frame-state-20270101.json) passaram em simulação. A [regressão](validation/zte-tpd-shutdown-frame-suites-20270101.json) reuniu 203 suítes. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · comandos de configuração e bloqueio de dedo / setting commands and finger lock.** [288 cenários de configuração](validation/zte-tpd-command-writers-settings-20270101.json) e [168 de bloqueio](validation/zte-tpd-command-writers-finger-lock-20270101.json) coincidiram em simulação. A [regressão](validation/zte-tpd-command-writers-suites-20270101.json) passou em 203 suítes. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · estado de identificação e BBAT / probe and BBAT status.** [96 cenários adicionais](validation/zte-tpd-probe-status-state-20270101.json) passaram em simulação. A [regressão](validation/zte-tpd-probe-status-suites-20270101.json) reuniu 204 suítes. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · comandos de gestos / gesture commands.** [216 cenários](validation/zte-tpd-gesture-commands-state-20270101.json) passaram em simulação. A [regressão](validation/zte-tpd-gesture-commands-suites-20270101.json) reuniu 204 suítes. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · sensibilidade e palma / sensitivity and palm mode.** [36 cenários de sensibilidade](validation/zte-tpd-sensitivity-command-state-20270101.json) passaram em simulação. A [regressão](validation/zte-tpd-sensitivity-command-suites-20270101.json) reuniu 205 suítes. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · informações do módulo / module information.** [2.304 cenários](validation/zte-tpd-module-info-state-20270101.json) passaram em simulação. A [regressão](validation/zte-tpd-module-info-suites-20270101.json) reuniu 205 suítes. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · autoteste / self-test.** [1.620 casos exatos e 108 diferenças de limpeza](validation/zte-tpd-self-test-handlers-state-20270101.json) passaram na comparação simulada. A [regressão](validation/zte-tpd-self-test-handlers-suites-20270101.json) reuniu 205 suítes. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · partição de jogo / game partition.** [11 casos de escrita](validation/zte-tpd-game-partition-state-20270101.json) passaram em simulação. A [regressão](validation/zte-tpd-game-partition-suites-20270101.json) reuniu 205 suítes. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · energia e identificação / power and identification.** [9 cenários adicionais](validation/zte-tpd-power-workers-state-20270101.json) passaram em simulação. A [regressão](validation/zte-tpd-power-workers-suites-20270101.json) reuniu 206 suítes. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · limites de borda / edge limits.** [280 leituras](validation/zte-tpd-edge-commands-read-20270101.json) e [288 escritas](validation/zte-tpd-edge-commands-write-20270101.json) passaram em simulação. A [regressão](validation/zte-tpd-edge-commands-suites-20270101.json) reuniu 206 suítes. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**`zte_tpd` · inicialização / platform probe.** [274 casos de entrada e propriedades](validation/zte-tpd-platform-probe-dt-20270101.json), [recursos](validation/zte-tpd-platform-probe-resources-20270101.json) e [finalização](validation/zte-tpd-platform-probe-tail-20270101.json) foram comparados em simulação. Há diferenças de limpeza documentadas. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · diagnóstico de toque fantasma / ghost diagnostics.** [280 leituras](validation/zte-tpd-ghost-debug-read-20270101.json) e [40 escritas](validation/zte-tpd-ghost-debug-write-20270101.json) passaram em simulação. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · comandos antigos / legacy ioctl.** [107 casos](validation/zte-tpd-legacy-ioctl-state-20270101.json) passaram em simulação. A [regressão](validation/zte-tpd-legacy-ioctl-suites-20270101.json) reuniu 209 suítes. Os comandos modernos seguem parciais. Sem instalação ou teste físico. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · IRQ moderno / modern IRQ.** [2.880 cenários](validation/zte-tpd-modern-irq-state-20270101.json) passaram em simulação. [A coleta](validation/zte-tpd-device-readonly-20270101.json) identificou o original em execução. A candidata segue parcial e sem instalação. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · Reset de hardware / hardware reset.** [4.608 cenários](validation/zte-tpd-hw-reset-ioctl-state-20270101.json) passaram em simulação. A candidata segue parcial e sem instalação. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · Buffer de informações / application-info buffer.** [576 cenários](validation/zte-tpd-info-buffer-state-20270101.json) passaram em simulação. A candidata segue parcial e sem instalação. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · Resposta de configuração / configuration reply.** [10.368 cenários](validation/zte-tpd-config-reply-state-20270101.json) passaram em simulação. A candidata segue parcial e sem instalação. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · Aplicação de configuração / configuration application.** [1.416 cenários](validation/zte-tpd-config-apply-state-20270101.json) passaram em simulação. A candidata segue parcial e sem instalação. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · Buffer compartilhado / shared configuration buffer.** [432 cenários](validation/zte-tpd-config-buffer-state-20270101.json) passaram em simulação. A candidata segue parcial e sem instalação. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · Registro e espera / queue and wait.** [112 cenários](validation/zte-tpd-queue-wait-state-20270101.json) passaram em simulação. A candidata segue parcial e sem instalação. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · Consumo de quadros / frame consumption.** [2.592 cenários](validation/zte-tpd-frame-consume-state-20270101.json) passaram em simulação. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · Resposta de comando / command response.** [4.320 cenários](validation/zte-tpd-send-response-state-20270101.json) passaram em simulação. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · Buffer de envio / send buffer.** [864 cenários](validation/zte-tpd-send-buffer-state-20270101.json) passaram em simulação. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · Fluxo de envio / send message.** [162 cenários](validation/zte-tpd-send-message-state-20270101.json) passaram em simulação. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**zte_tpd · Argumento de ioctl / ioctl packet.** [64 cenários](validation/zte-tpd-ioctl-packet-state-20270101.json) passaram em simulação. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).


**zte_tpd · Leitura de quadros / frame retrieval.** [576 cenários](validation/zte-tpd-get-frame-state-20270101.json) passaram em simulação. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).


**zte_tpd · Cópia de quadros / frame copy.** [360 cenários](validation/zte-tpd-frame-copy-state-20270102.json) passaram em simulação. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).


**zte_tpd · Tipos de relatório / queued types.** [2.304 cenários](validation/zte-tpd-queued-types-state-20270102.json) passaram em simulação. A candidata segue parcial e sem instalação. / Physical validation remains pending. [Relatório](docs/zte-tpd-reconstruction.md).

**mem_buf · prepare_altmap (02/01/2027).** 39/39 funções coincidem. O CRC de exportação continua diferente e não houve instalação. [Revisão de tipos / Type review](validation/mem-buf-prepare-altmap-review-20270102.json) · [Relatório / Report](docs/mem-buf-offline-review.md).

**aw9620x · Firmware (02/01/2027).** O retorno da atualização foi alinhado ao original em 960 cenários simulados. A candidata continua parcial e não instalada. [Evidências / Evidence](validation/aw9620x-firmware-wrapper-20270102/mapped-summary.json) · [Relatório / Report](docs/aw9620x-nx809j-offline-review.md).

**aw9620x · Parada / Stop (02/01/2027).** 198 de 216 cenários coincidem. Os demais mostram a proteção deliberada após falha de leitura. A candidata segue parcial. [Comparação / Comparison](validation/aw9620x-stop-poll-20270102/stop.json).

**CoreSight core · pré-verificação offline / offline preflight (2027-01-02).** [172 funções, 113 CRCs de importação e imagens verificadas](docs/coresight-core-preflight.md). O módulo Coding-BR iniciou com 16 dependentes ativos. Captura de rastreamento pendente. / Coding-BR booted with 16 live consumers. Trace capture remains untested.

**`msm-eva` · revisão de fontes / source review (02/01/2027).** [Três revisões compiladas](docs/msm-eva-offline-review.md#revisões-do-núcleo--02012027--core-revisions) ainda divergem no CRC de exportação. Candidata parcial, sem instalação. / The export CRC remains different. Candidate partial and uninstalled.

**LLCC · ensaio no aparelho / device trial (2027-01-02).** [O módulo Coding-BR iniciou e vinculou o controlador com cinco dependentes ativos](docs/llcc-qcom-device-trial.md). Está no `vendor_boot`, fora da contagem de 305 arquivos de `vendor_dlkm`. Cache físico e retomada seguem sem teste. / Physical cache behavior and resume remain untested.

**PMU LLCC · ensaio no aparelho / device trial (2027-01-02).** [O módulo Coding-BR iniciou e registrou o contador](docs/qcom-llcc-pmu-device-trial.md). Foram obtidas amostras de leitura nas CPUs 0 e 4. Está em `vendor_boot`, fora da contagem de `vendor_dlkm`. / Suspend and measurement accuracy remain untested.

**SCMI · ensaio no aparelho / device trial (2027-01-02).** [O cliente Coding-BR iniciou e vinculou dois nós](docs/qcom-scmi-client-device-trial.md), com nove dependentes ativos. Transferências e retomada ainda exigem teste. / Transfers and resume remain untested.

**Biblioteca PMU · verificação offline / offline verification.** [Duas compilações idênticas e 240 consultas simuladas](docs/qcom-pmu-lib-reproducible.md). [Contagem de pendências](inventory/offline-remaining.md). Sem instalação nesta etapa. / No installation in this step.

**Revisão da cadeia charger ULOG / Charger ULOG source-chain review.** [18/18 funções e runtime coincidem](docs/charger-ulog-glink-source-chain-review.md). Os provedores foram recompilados, mas o CRC de registro do PMIC diverge. Candidato parcial, sem instalação. / Source-built providers still have a differing PMIC registration CRC. Partial candidate, no installation.

**UCSI e Altmode GLINK / UCSI and Altmode GLINK.** [Cadeias de fontes offline](docs/usb-glink-source-chain-review.md) mostram 17/17 e 16/16 funções coincidentes. O CRC de registro do PMIC diverge. Candidatos parciais, sem instalação. / Both remain partial due to the PMIC registration CRC.

**Remoteproc e PDR / Remoteproc and PDR.** [Cadeia SSR offline](docs/rproc-pdr-ssr-source-chain-review.md) reproduziu 48/48 e 14/14 funções. O GLINK a montante permanece parcial. / Upstream GLINK remains partial. Sem instalação / No installation.

**Cadeia SSR até PMIC e ADC / SSR chain through PMIC and ADC.** [Recompilação offline](docs/rproc-pdr-ssr-source-chain-review.md) confirmou os corpos das funções. O CRC de registro do PMIC continua divergente. Sem instalação. / The PMIC registration CRC remains different. No installation.

### Revisão de 02/01/2027 / January 2 review

[PMIC GLINK · tipos e CRC](docs/pmic-glink-btf-visibility-review.md) · [Carregador · sondagem de fonte](docs/qti-battery-charger-source-probe.md) · [Pendências atualizadas](inventory/offline-remaining.md). O carregador permanece parcial e o CRC do PMIC diverge. A consulta ao aparelho foi somente para leitura. / The charger remains partial and the PMIC CRC still differs. Device access was read-only.

[zte_fingerprint · comparação Goodix](docs/zte-fingerprint-goodix-source-probe.md) · 25/30 funções em bytes, 74 CRCs de importação e 1.394 cenários simulados coincidentes. O runtime ainda diverge. A candidata continua parcial, sem instalação. / Runtime still differs. The candidate remains partial and uninstalled.

### mem_buf · atualização de 02/01/2027 / January 2 update

A [revisão atualizada](docs/mem-buf-offline-review.md) resolveu o CRC de `prepare_altmap`. Dois builds idênticos passaram nas comparações de funções, CRCs e KCFI. A cópia assinada Coding-BR foi verificada localmente. O [par AVB](validation/mem-buf-boot-trial-20270102.json) foi preparado e verificado localmente com a mesma chave pública da raiz atual. Os backups locais foram reconferidos. O ensaio aguarda verificação do TWRP e autorização específica. Sem instalação. / The updated review resolves the CRC mismatch. Two identical builds passed the recorded checks. The signed copy and AVB pair were verified locally. TWRP verification and specific authorization remain pending. No installation.

**mem_buf · ensaio preparado / trial prepared.** O [procedimento](docs/mem-buf-offline-review.md#par-avb-e-preparação-do-ensaio--avb-pair-and-trial-preparation) inclui verificação no TWRP e uma sonda de identidade. A [linha de base](validation/mem-buf-device-baseline-20270102.json) foi coletada sem gravação. A instalação e os testes físicos continuam pendentes. / The baseline was collected read-only. Installation and physical tests remain pending.

**mem_buf · ativo no aparelho / active on device.** O [ensaio autorizado](docs/mem-buf-device-trial.md) confirmou boot, identidade e vínculos. Tela e áudio curto foram confirmados pelo usuário. Transferências diretas e suspensão/retomada seguem pendentes. / Boot, identity and binding passed. Direct transfers and suspend/resume remain untested.

**mem_buf_msgq · ativo / active.** O [ensaio autorizado](docs/mem-buf-msgq-device-trial.md) confirmou boot, identidade e vínculos. A troca direta de mensagens e a suspensão/retomada seguem pendentes. / Direct message exchange and suspend/resume remain untested.

**mem_buf_dev · validado offline / validated offline.** [Três builds](docs/mem-buf-dev-offline-review.md) coincidiram nas comparações registradas e uma cópia foi assinada localmente. O par AVB foi preparado localmente. O [ensaio autorizado](docs/mem-buf-dev-device-trial.md) confirmou boot, identidade e vínculos. Tela e áudio curto foram confirmados pelo usuário. / Boot, identity and binding passed. The user confirmed display and short audio playback.

**gh_msgq · preparado / prepared.** A [revisão](docs/gh-msgq-offline-review.md) registra dois builds idênticos, assinatura e par AVB verificados. O [ensaio autorizado](docs/gh-msgq-device-trial.md) confirmou boot, identidade e vínculos. Tela e áudio curto foram confirmados pelo usuário. / Boot, identity and binding passed. The user confirmed display and short audio playback.

**gh_arm_drv · preparado / prepared.** [Dois builds idênticos](docs/gh-arm-drv-offline-review.md), assinatura e par AVB verificados localmente. O original permanece ativo. / The original remains active. A specific device trial is pending.

**gh_dbl · validado offline / validated offline.** [Duas compilações](docs/gh-dbl-offline-review.md) coincidiram nas comparações registradas e uma cópia foi assinada localmente. Sem ensaio no aparelho. / No device trial.

**gh_rm_drv · validado offline / validated offline.** [Dois builds](docs/gh-rm-drv-offline-review.md) coincidiram com 129 funções e os CRCs registrados. A assinatura foi verificada localmente. / Physical testing remains pending.

**gh_mem_notifier · validado offline / validated offline.** [Duas compilações](docs/gh-mem-notifier-offline-review.md) e a assinatura passaram nas comparações locais. / No device trial.

**gh_vcpu_mgr · validado offline / validated offline.** [Duas compilações](docs/gh-vcpu-mgr-offline-review.md) e a assinatura passaram nas comparações locais. / No device trial.

**gh_arm_drv · ativo no ensaio / active in trial.** O [ensaio autorizado](docs/gh-arm-drv-device-trial.md) confirmou boot, identidade e vínculo. Tela e áudio curto confirmados pelo usuário. / Physical interrupt delivery and suspend/resume remain untested.

**gh_dbl · ensaio preparado / trial prepared.** O [par AVB](validation/gh-dbl-boot-trial-20270102.json) preserva os cinco módulos ativos validados. O original permanece ativo. / A specific trial authorization is pending.

**qcom_tzmem · validado offline / validated offline.** [Duas compilações](docs/qcom-tzmem-offline-review.md) e a assinatura passaram nas comparações locais. / No device trial.

**gh_dbl · ativo no ensaio / active in trial.** O [ensaio autorizado](docs/gh-dbl-device-trial.md) confirmou boot, identidade e vínculos. Tela e áudio curto confirmados pelo usuário. / Direct doorbell traffic and suspend/resume remain untested.

**gh_rm_drv · ensaio preparado / trial prepared.** O [par AVB](validation/gh-rm-drv-boot-trial-20270102.json) preserva os seis módulos ativos validados. O original permanece ativo. / A specific trial authorization is pending.

**qcom-scm · validado offline / validated offline.** [Duas compilações](docs/qcom-scm-offline-review.md) e a assinatura passaram nas comparações locais. / No device trial.

**gh_rm_drv · ativo no ensaio / active in trial.** O [ensaio autorizado](docs/gh-rm-drv-device-trial.md) confirmou boot, identidade e vínculos. Tela e áudio curto confirmados pelo usuário. / Direct resource-manager operations and suspend/resume remain untested.

**qcom_tzmem · ensaio preparado / trial prepared.** O [par AVB](validation/qcom-tzmem-boot-trial-20270102.json) preserva os sete módulos ativos validados. O original permanece ativo. / A specific trial authorization is pending.

**mem-prot e gh_rm_heap_manager · validados offline / validated offline.** [mem-prot](docs/mem-prot-offline-review.md) e [gh_rm_heap_manager](docs/gh-rm-heap-manager-offline-review.md) passaram nas comparações locais e na assinatura. / No device trials.

**qcom_tzmem · ativo no ensaio / active in trial.** O [ensaio autorizado](docs/qcom-tzmem-device-trial.md) confirmou boot, identidade e vínculo. Tela e áudio curto confirmados pelo usuário. / Direct secure-world operations and suspend/resume remain untested.

**qcom-scm · ensaio preparado / trial prepared.** O [par AVB](validation/qcom-scm-boot-trial-20270102.json) preserva os oito módulos ativos validados. O original permanece ativo. / A specific trial authorization is pending.

**qcom-scm · ativo no ensaio / active in trial.** O [ensaio autorizado](docs/qcom-scm-device-trial.md) confirmou boot, identidade e 41 vínculos. Tela, áudio curto e prévia da câmera confirmados pelo usuário. / Protected operations and suspend/resume remain untested.

**mem-prot · ensaio preparado / trial prepared.** O [par AVB](validation/mem-prot-boot-trial-20270102.json) preserva os nove módulos ativos validados. O original permanece ativo. / A specific trial authorization is pending.

**mem-prot · ativo no ensaio / active in trial.** O [ensaio autorizado](docs/mem-prot-device-trial.md) confirmou boot, identidade e vínculos. Tela e áudio curto confirmados pelo usuário. / Direct protection transitions and suspend/resume remain untested.

**gh_rm_heap_manager · ensaio preparado / trial prepared.** O [par AVB](validation/gh-rm-heap-manager-boot-trial-20270102.json) preserva os dez módulos ativos validados. O original permanece ativo. / A specific trial authorization is pending.

**gh_rm_heap_manager · ativo no ensaio / active in trial.** O [ensaio autorizado](docs/gh-rm-heap-manager-device-trial.md) confirmou boot, identidade e vínculos. Tela e áudio curto confirmados pelo usuário. / Direct heap operations and suspend/resume remain untested.

**gh_mem_notifier · ativo no ensaio / active in trial.** O [ensaio autorizado](docs/gh-mem-notifier-device-trial.md) confirmou boot, identidade e vínculos. Tela e áudio curto confirmados pelo usuário. / Direct memory notifications and suspend/resume remain untested.

**gh_vcpu_mgr · ensaio preparado / trial prepared.** O [par AVB](validation/gh-vcpu-mgr-boot-trial-20270102.json) preserva os 12 módulos ativos validados. A [base](validation/gh-vcpu-mgr-device-baseline-20270102.json) confirmou o original e os vínculos. Sem gravação. / Specific authorization is pending.
