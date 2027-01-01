# zte_tpd · Fontes e evidências / Sources and evidence

[Tipos dos leitores / Reader types](level-reader-cfi-evidence.md)

[Entrada de plataforma / Platform entry](platform-probe-evidence.md)

[Verificações CFI de callbacks / Callback CFI checks](cfi-evidence.md)

[Esperas e limpeza / Wait and clear](ioctl-wait-evidence.md)

[Fila de relatórios / Report FIFO](report-fifo-evidence.md)

[Diagnóstico e bloqueios / Diagnostics and mutex storage](diagnostics-mutex-evidence.md)

[Proveniência da preservação de toque / Touch preservation provenance](touch-config-evidence.md)

[Proveniência do leitor de firmware / Firmware parser provenance](firmware-parser-evidence.md)

[Proveniência dos testes de quadro / Frame test provenance](frame-test-evidence.md)

[Proveniência da etapa de firmware / Firmware stage provenance](firmware-command-evidence.md)

[Relatório / Report](../../docs/zte-tpd-reconstruction.md) · [Manifesto de fontes / Source manifest](sources.json) · [Referência do telefone / Device reference](device.json)

## Português

**Usados.** A base local é a [reconstrução histórica](https://github.com/Coding-BR/NX809J-OpenSource-Drivers/tree/6c9bcd4c123530ec86dc1e69ab87820621fad512/drivers/zte_tpd). A compilação usa os cabeçalhos do NX809J e uma cópia temporária do [cabeçalho adaptado de painel](../nx809j-panel-event-notifier/SOURCE.md). A tabela abaixo fixa os arquivos consultados do kernel, o código do painel e as referências externas. Os seis arquivos consultados da árvore local do kernel coincidem com os do repositório Coding-BR na revisão indicada.

A referência de execução é o módulo original em `/vendor_dlkm/lib/modules/zte_tpd.ko`. A coleta somente de leitura conferiu o SHA-256 do arquivo, o Build ID em `/sys/module/zte_tpd/notes/.note.gnu.build-id`, o estado e os drivers registrados. O nome e os limites dos eixos vieram das capacidades de entrada. Nenhum toque pessoal foi gravado. As associações de símbolos aos três provedores vieram dos nomes em `/proc/kallsyms`. As versões vieram dos ELF coletados. Há [registros dos consumidores](power-imports.json) para as três importações extras.

O [mapa da migração](layout-migration.json) registra 172 locais de acesso, 73 campos e 38 gravações de callbacks verificadas contra o arquivo original. Os hashes de entrada e saída e os números de linha são da etapa intermediária, anterior à conversão de outros acessos para campos tipados. Para o estado final use [o código](../../drivers/zte_tpd/) e a [auditoria](../../validation/zte-tpd-trial.json).

**Revisados.** O código Nubia 8550 ajudou a recuperar declarações públicas e a interpretação das rotinas de toque. O código UMS9620 e o TCM2 da Synaptics serviram para comparação. Os relatórios de terceiros descrevem tentativas de compilação. Nenhum desses arquivos foi incorporado ao driver. A marca `review-cache` identifica caminhos relativos no cache temporário da pesquisa. O manifesto fornece URL, revisão, licença observada, caminho, SHA-256 e objeto Git de cada arquivo. Não inferimos licenças individuais a partir do módulo.

## English

The historical Coding-BR reconstruction, local NX809J kernel and adapted panel header were the build inputs. The device reference records an installed-file SHA-256 and an independently read running Build ID, input capabilities and provider names. Module versions came from collected ELF files. No personal input was recorded. The layout map describes the intermediate offset migration, including original instruction evidence and callback relocations. Later typed edits move source lines and change file hashes.

The Nubia 8550 code informed the public signatures and touch behavior. UMS9620, Synaptics and the third-party reconstruction reports were reviewed for comparison. They are not distributed here. Paths beginning with `review-cache` name temporary research copies. Each external file was checked against a pinned revision or Git blob. The manifest records individual licensing evidence.

## Referências / References

A [fonte Google para configuração estática](reviewed/static-config-source.json) foi consultada para o protocolo, com diferenças de callback e atraso. / The Google source was reviewed for the protocol, with different callback and delay handling.


A [referência Google Synaptics para buffers](reviewed/buffer-copy-source.json) foi consultada sem copiar código. / The Google Synaptics buffer reference was reviewed without copying code.


- [Linux · DWARF module versioning](https://docs.kernel.org/kbuild/gendwarfksyms.html)
- [Linux · Building external modules](https://docs.kernel.org/kbuild/modules.html)
- [Linux · Multi-touch protocol](https://docs.kernel.org/input/multi-touch-protocol.html)
- [Linux · Power supply class](https://docs.kernel.org/power/power_supply_class.html)

| Arquivo / File | Revisão / Revision | Origem / Source |
|---|---|---|
| [drivers/vendor/common/touchscreen_v2/ztp_core.c](https://github.com/weikaizhi4/android_kernel_ums9620/blob/dfab7ff34200ccb596babf90e228290ee9fa06b5/drivers/vendor/common/touchscreen_v2/ztp_core.c) | `dfab7ff34200` | weikaizhi4 |
| [drivers/vendor/common/touchscreen_v2/ztp_report_algo.c](https://github.com/weikaizhi4/android_kernel_ums9620/blob/dfab7ff34200ccb596babf90e228290ee9fa06b5/drivers/vendor/common/touchscreen_v2/ztp_report_algo.c) | `dfab7ff34200` | weikaizhi4 |
| [drivers/vendor/common/touchscreen_v2/Makefile](https://github.com/weikaizhi4/android_kernel_ums9620/blob/dfab7ff34200ccb596babf90e228290ee9fa06b5/drivers/vendor/common/touchscreen_v2/Makefile) | `dfab7ff34200` | weikaizhi4 |
| [sources/synaptics_tcm2/syna_tcm2.c](https://github.com/SYNA-TouchSW/tcm-v2/blob/294ffa2339415a1ce2dbf5959578535106e40dc9/sources/synaptics_tcm2/syna_tcm2.c) | `294ffa233941` | SYNA-TouchSW |
| [nx809j/README.md](https://github.com/austineyoung2000/android_kernel_nubia_NX809J_reconstruction/blob/bd08b97c8af09a18f010647aa8261d19aeb5de8e/nx809j/README.md) | `bd08b97c8af0` | austineyoung2000 |
| [nx809j/RESULTS.md](https://github.com/austineyoung2000/android_kernel_nubia_NX809J_reconstruction/blob/bd08b97c8af09a18f010647aa8261d19aeb5de8e/nx809j/RESULTS.md) | `bd08b97c8af0` | austineyoung2000 |
| [nx809j/DEVICE-MODULES.md](https://github.com/austineyoung2000/android_kernel_nubia_NX809J_reconstruction/blob/bd08b97c8af09a18f010647aa8261d19aeb5de8e/nx809j/DEVICE-MODULES.md) | `bd08b97c8af0` | austineyoung2000 |
| [nx809j/THERMAL-CONTROL.md](https://github.com/austineyoung2000/android_kernel_nubia_NX809J_reconstruction/blob/bd08b97c8af09a18f010647aa8261d19aeb5de8e/nx809j/THERMAL-CONTROL.md) | `bd08b97c8af0` | austineyoung2000 |
| [nx809j/qcom/followup/README.md](https://github.com/austineyoung2000/android_kernel_nubia_NX809J_reconstruction/blob/bd08b97c8af09a18f010647aa8261d19aeb5de8e/nx809j/qcom/followup/README.md) | `bd08b97c8af0` | austineyoung2000 |
| [nx809j/qcom/bulk/README.md](https://github.com/austineyoung2000/android_kernel_nubia_NX809J_reconstruction/blob/bd08b97c8af09a18f010647aa8261d19aeb5de8e/nx809j/qcom/bulk/README.md) | `bd08b97c8af0` | austineyoung2000 |
| [nx809j/qcom/remaining/README.md](https://github.com/austineyoung2000/android_kernel_nubia_NX809J_reconstruction/blob/bd08b97c8af09a18f010647aa8261d19aeb5de8e/nx809j/qcom/remaining/README.md) | `bd08b97c8af0` | austineyoung2000 |
| [kernel_platform/common/include/linux/input.h](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/include/linux/input.h) | `efee6f411184` | Coding-BR |
| [kernel_platform/common/include/linux/input/mt.h](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/include/linux/input/mt.h) | `efee6f411184` | Coding-BR |
| [kernel_platform/common/include/linux/power_supply.h](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/include/linux/power_supply.h) | `efee6f411184` | Coding-BR |
| [kernel_platform/common/drivers/power/supply/power_supply_core.c](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/drivers/power/supply/power_supply_core.c) | `efee6f411184` | Coding-BR |
| [kernel_platform/common/Documentation/kbuild/gendwarfksyms.rst](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/Documentation/kbuild/gendwarfksyms.rst) | `efee6f411184` | Coding-BR |
| [kernel_platform/common/include/linux/export.h](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/include/linux/export.h) | `efee6f411184` | Coding-BR |
| [drivers/vendor/common/touchscreen_v2/Makefile](https://github.com/nubia-8550-kernel/kernel_platform_msm-kernel/blob/8de9d7cd9c27d419b33569e2d0480a40911afb68/drivers/vendor/common/touchscreen_v2/Makefile) | `8de9d7cd9c27` | nubia-8550-kernel |
| [drivers/vendor/common/touchscreen_v2/ztp_common.h](https://github.com/nubia-8550-kernel/kernel_platform_msm-kernel/blob/8de9d7cd9c27d419b33569e2d0480a40911afb68/drivers/vendor/common/touchscreen_v2/ztp_common.h) | `8de9d7cd9c27` | nubia-8550-kernel |
| [drivers/vendor/common/touchscreen_v2/ztp_core.c](https://github.com/nubia-8550-kernel/kernel_platform_msm-kernel/blob/8de9d7cd9c27d419b33569e2d0480a40911afb68/drivers/vendor/common/touchscreen_v2/ztp_core.c) | `8de9d7cd9c27` | nubia-8550-kernel |
| [drivers/vendor/common/touchscreen_v2/ztp_core.h](https://github.com/nubia-8550-kernel/kernel_platform_msm-kernel/blob/8de9d7cd9c27d419b33569e2d0480a40911afb68/drivers/vendor/common/touchscreen_v2/ztp_core.h) | `8de9d7cd9c27` | nubia-8550-kernel |
| [drivers/vendor/common/touchscreen_v2/ztp_report_algo.c](https://github.com/nubia-8550-kernel/kernel_platform_msm-kernel/blob/8de9d7cd9c27d419b33569e2d0480a40911afb68/drivers/vendor/common/touchscreen_v2/ztp_report_algo.c) | `8de9d7cd9c27` | nubia-8550-kernel |
| [drivers/vendor/common/touchscreen_v2/ztp_state_change.c](https://github.com/nubia-8550-kernel/kernel_platform_msm-kernel/blob/8de9d7cd9c27d419b33569e2d0480a40911afb68/drivers/vendor/common/touchscreen_v2/ztp_state_change.c) | `8de9d7cd9c27` | nubia-8550-kernel |
| [drivers/vendor/common/touchscreen_v2/ztp_ufp.c](https://github.com/nubia-8550-kernel/kernel_platform_msm-kernel/blob/8de9d7cd9c27d419b33569e2d0480a40911afb68/drivers/vendor/common/touchscreen_v2/ztp_ufp.c) | `8de9d7cd9c27` | nubia-8550-kernel |
| [drivers/vendor/common/touchscreen_v2/ztp_ufp.h](https://github.com/nubia-8550-kernel/kernel_platform_msm-kernel/blob/8de9d7cd9c27d419b33569e2d0480a40911afb68/drivers/vendor/common/touchscreen_v2/ztp_ufp.h) | `8de9d7cd9c27` | nubia-8550-kernel |
| [drivers/panel_event_notifier/panel_event_notifier.h](https://github.com/Coding-BR/NX809J-OpenSource-Drivers/blob/959ac255753705c040cfd5bbf9e472120300c856/drivers/panel_event_notifier/panel_event_notifier.h) | `959ac2557537` | Coding-BR |

## SPI e árvore de dispositivos / SPI and device tree

O [registro SPI](spi-device-tree.json) contém propriedades lidas de `/sys/bus/spi/devices/spi19.0/of_node/` no NX809J. Os valores GPIO preservam as três células originais em ordem. A reconstrução usa o ELF original e essa coleta. Nenhum módulo foi instalado.

The [SPI record](spi-device-tree.json) contains properties read from the NX809J device tree. GPIO arrays preserve the three original cells. The implementation uses the stock ELF and this record.

A referência [Synaptics TouchComm do Google](https://android.googlesource.com/kernel/google-modules/touch/synaptics_touch/%2B/refs/heads/android-gs-bluejay-5.10-android13-qpr2/syna_tcm2_platform_spi.c) foi consultada para comparar conceitos da interface SPI. O código não foi incorporado. The Google source was reviewed for SPI interface concepts and was not incorporated.


### Referências adicionais do Google Akita

A revisão [fe9383677e7a711ad540e080e11df876baa5f3f6](https://android.googlesource.com/kernel/google-modules/touch/synaptics_touch/+/fe9383677e7a711ad540e080e11df876baa5f3f6/) contém versões do [protocolo v1](upstream-akita/syna_gtd/tcm/synaptics_touchcom_core_v1.c), [ioctl](upstream-akita/syna_gtd/syna_tcm2_cdev.c) e [SPI](upstream-akita/syna_gtd/syna_tcm2_platform_spi.c). Os arquivos são mantidos com seus avisos de licença e hashes no manifesto. Foram consultados para comparação. As diferenças de versão e de layout exigem validação contra o ELF do NX809J antes de adaptar qualquer rotina.

The pinned Google Akita files are preserved with their license notices and hashes in the manifest. They were reviewed for comparison. Differences in protocol and layout require verification against the NX809J ELF before adapting routines.

### Verificação do TouchComm v1 / TouchComm v1 verification

O módulo original identificado em [device.json](device.json) forneceu os deslocamentos dos limites e os tipos dos callbacks. A [referência Google Akita](upstream-akita/syna_gtd/tcm/synaptics_touchcom_core_v1.c) foi consultada para interpretar o protocolo. As correções locais foram conferidas por comparação ARM64 com transporte simulado. Os [limites](../../validation/zte-tpd-v1-limits.json), a [leitura](../../validation/zte-tpd-v1-read.json), a [escrita](../../validation/zte-tpd-v1-write.json) e as [mensagens](../../validation/zte-tpd-v1-read-message.json) têm relatórios próprios.

The stock module identified in [device.json](device.json) supplied the limit offsets and callback types. The Google Akita reference was reviewed to interpret the protocol. Local changes were compared with the stock ARM64 code using simulated transport. The linked reports cover limits, reads, writes and messages.

As chamadas de controle e reinício também foram comparadas com o ELF original nos [ioctls](../../validation/zte-tpd-ioctls.json) e no [reinício TouchComm](../../validation/zte-tpd-tcm-reset.json). Os callbacks foram simulados.

Control and reset calls were compared with the stock ELF in the linked ioctl and TouchComm reset tests. The callbacks were simulated.

O [envio de comandos](../../validation/zte-tpd-tcm-command.json) foi comparado com o ELF original usando transporte e cópia de buffer simulados. A assinatura do callback foi obtida da interface identificada no módulo original.

The linked command tests compare the stock ELF with simulated transport and buffer copy. The callback type follows the interface identified in the stock module.

O [processamento da fila](../../validation/zte-tpd-reports.json) foi comparado com o ELF original em 17.712 casos com serviços simulados. O [controle anterior](../../validation/zte-tpd-reports-before.json) registra a interrupção da emulação na verificação KCFI do callback de IRQ.

The linked FIFO tests compare the stock ELF in 17,712 cases with simulated services. The prior candidate stopped at the IRQ callback KCFI check.

A [desconexão](../../validation/zte-tpd-disconnect.json) foi comparada em 1.920 cenários. O [controle anterior](../../validation/zte-tpd-disconnect-before.json) registra falhas de tipo nos callbacks de energia e IRQ. A limpeza adicional do observador e da fila é verificada separadamente.

The linked disconnect tests compare 1,920 scenarios. The previous candidate failed the power and IRQ callback type checks. Additional observer and queue cleanup is checked separately.

## Revisão adicional / Additional review

O [código Synaptics no AOSP](https://android.googlesource.com/kernel/google-modules/touch/synaptics_touch/+/fe9383677e7a711ad540e080e11df876baa5f3f6/syna_gtd/syna_tcm2.c) foi consultado para comparar a sequência de conexão, configuração de firmware, desconexão e inicialização. A versão Akita difere na política de modo e em detalhes de tempo. O ELF original do NX809J determinou o comportamento reconstruído. A revisão, licença e hashes estão no manifesto. Nenhum código desse arquivo foi incorporado.

The [AOSP Synaptics source](https://android.googlesource.com/kernel/google-modules/touch/synaptics_touch/+/fe9383677e7a711ad540e080e11df876baa5f3f6/syna_gtd/syna_tcm2.c) was reviewed for connection, firmware setup, disconnect and probe flow. Akita differs in mode policy and timing. The NX809J stock ELF determined reconstructed behavior. The manifest records the revision, license and hashes. No code from this file was incorporated.

### Envio de mensagens / Message sending

A [análise do buffer](ioctl-send-evidence.md) usa o ELF original identificado acima. The buffer analysis uses the stock ELF identified above.

### Revisão de ioctl e fila / Ioctl and queue review

A [pesquisa registrada](ioctl-research-20270101.json) inclui a revisão Android 16 da Synaptics no Google e a documentação Linux 6.12. O ELF do NX809J determina os resultados dos testes. A versão Google usa outra condição de conexão e não fornece a mesma rotina de fila. Nenhum código externo novo foi incorporado.

The recorded research includes the Android 16 Synaptics source and Linux 6.12 documentation. NX809J stock determines the test results. Google uses a different connection check and does not provide the same queue routine. No new external code was incorporated.

[Análise de tipos e fila / Type and queue analysis](ioctl-types-evidence.md)

[Notificação de toque / Touch wake notification](touch-wake-evidence.md)

[Retomada em C tipado / Typed resume](resume-typed-20270101.json) registra a origem no ELF original coletado e na versão anterior do código, os hashes e os limites dos campos inferidos. Nenhum arquivo externo foi incorporado.

[Entrega de toque em C tipado / Typed touch dispatch](touch-dispatch-typed-20270101.json) registra a revisão anterior, a referência ELF, os hashes e os limites da reconstrução. Nenhuma fonte externa foi incorporada.
