# Atualização do painel / Refreshing the dashboard

[Português e English · Painel / Dashboard](../inventory/device-status.md)

## Português

O painel é uma fotografia do aparelho no momento da coleta. Com o NX809J conectado por USB e a depuração autorizada, execute na raiz do repositório

```sh
python3 tools/device_driver_status.py --collect --adb /caminho/para/adb
```

O coletor lê propriedades, /proc/modules, hashes dos arquivos em vendor_dlkm, as srcversions do sensor, de `zte_misc` e de `zte_charger_policy` e os Build IDs de `boot_stats`, `zte_power_supply`, do IMEM, de `stm_heartbeat`, de `stm_p_ost`, de `reboot_mode`, do zlog_exception, do zlog_common, do zte_stats_info, do zte_ir e do zte_led. Os dois módulos de carga são comparados com o [registro de assinaturas Coding-BR](../validation/zte-misc-protected-signature.json). Não instala, remove ou carrega módulos. Se o aparelho não estiver conectado, tiver outro modelo ou os nomes dos arquivos divergirem do inventário, a coleta falha para revisão. Para selecionar um aparelho, defina `ANDROID_SERIAL` no ambiente.

Para regenerar a página a partir da coleta salva, execute `python3 tools/device_driver_status.py`. Revise as alterações em `validation/device-driver-status.json` e `inventory/device-status.md` antes de publicar no GitHub.

As cores mostram o estado observado. Azul indica nome ativo e arquivo igual ao inventário original. Verde exige nome ativo, arquivo assinado conhecido e srcversion ou Build ID correspondente ao registro de validação Coding-BR. Roxo indica a variante IMEM quando observada em execução em paralelo. A sonda foi removida do Magisk na última verificação. Cinza indica nome ausente em /proc/modules. Laranja indica arquivo diferente ou estado transitório. Um módulo ausente pode ser carregado sob demanda, estar embutido no kernel ou usar outro nome interno. Falha funcional exige teste próprio.

A correspondência usa o nome do arquivo com hífens normalizados para sublinhados. O painel cobre os 305 arquivos de vendor_dlkm do inventário original e a variante IMEM separada. Os 103 arquivos de system_dlkm e os módulos de boot ainda não estão neste painel. Os registros de assinatura e testes funcionais ficam em [validation](../validation/).

## English

Connect and authorize the NX809J over USB, then run the command above from the repository root with the path to ADB. Set `ANDROID_SERIAL` to select a device. The collector only reads device data. It stops if the model or inventory filenames differ. Run the script without `--collect` to render the saved snapshot, then review the two generated files before publishing.

Blue means a live name and a file matching the original inventory. Green additionally requires the known signed file and matching recorded srcversion or Build ID. Purple indicates the separate IMEM probe when observed in parallel. The probe was removed from Magisk in the latest check. Gray means the name is absent from /proc/modules. Orange indicates a changed file or another state. An unlisted module may be loaded on demand, built into the kernel or internally named differently. Functional failure requires its own test.

The dashboard covers the 305 original vendor_dlkm files and the separate IMEM probe. The 103 system_dlkm files and boot modules are outside this dashboard for now.

## Cópias no ramdisk / Ramdisk copies

O [inventário de sobreposição](../validation/vendor-boot-module-overlaps.json) compara o vendor_boot original com vendor_dlkm. Encontrou 224 nomes iguais, com bytes originais idênticos. O campo modules_load_lines indica entradas explícitas na lista do ramdisk. A busca de dependências cobre modules.dep e exclui softdeps e carregamentos em tempo de execução. Confira o Build ID ativo após cada ensaio.

The [overlap inventory](../validation/vendor-boot-module-overlaps.json) compares the stock vendor_boot and vendor_dlkm files. It found 224 shared names with identical stock bytes. The modules_load_lines field identifies explicit ramdisk load entries. Dependency traversal covers modules.dep and excludes soft dependencies and runtime requests. Check the live Build ID after each trial.

## Identidade do toque / Touch identity

Para repetir a coleta somente de leitura do zte_tpd, execute
~~~sh
python3 tools/collect_zte_tpd_readonly.py --adb /caminho/para/adb
~~~
O relatório compara o Build ID em execução e o hash do arquivo com a referência original. Também verifica o vínculo SPI e o registro da entrada de toque. A [coleta de 01/01/2027](../validation/zte-tpd-device-readonly-20270101.json) não incluiu eventos físicos.

The command reads the live identity and binding. It does not install or test a candidate.

O painel também compara os Build IDs dos módulos de boot LLCC, PMU, SCMI, `mem_buf`, `mem_buf_msgq` e `mem_buf_dev` com as candidatas verificadas. Esses módulos ficam fora da contagem vendor_dlkm. / Boot-module identity checks include LLCC, PMU, SCMI and `mem_buf`, outside the vendor_dlkm count.
