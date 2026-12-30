# qcom_soc_wdt and qcom_wdt_core

## Português

Os dois módulos permanecem **parciais**, sem instalação. O [relatório do par](../validation/qcom-soc-wdt-report.json) usa o núcleo candidato como provedor, compilado separadamente.

- `qcom_soc_wdt` coincide em 9/9 funções em bytes brutos e chamadas externas diretas. Layout e seções comparadas coincidem offline. Os 11 CRCs de importação coincidem, sete gerados pelo Kbuild do kernel e quatro exportados pelo núcleo candidato.
- `qcom_wdt_core` coincide em 19/22 funções em bytes brutos e 20/22 com normalização de chamadas internas. Os seis CRCs exportados e os 74 CRCs importados coincidem. O Kbuild gerou 70 do kernel. Os outros quatro vieram de candidatos compilados de `minidump` (dois), `qcom-scm` (um) e `zte_ramdisk_reboot` (um). Nenhum CRC de importação foi preenchido a partir do módulo original neste ensaio do núcleo. Os provedores permanecem experimentais.
- A emulação ARM64 passou 168 cenários de bite e 66 de pet/flag de trigger. Os serviços, o hardware e o agendador foram simulados. A comparação cobre a primeira espera de bite e um ciclo de pet ou três iterações do log de trigger.
- O conjunto de strings coincide após alinhar o caminho de compilação. O layout e as seções de runtime do núcleo ainda divergem. A igualdade dos CRCs e dos cenários observados não comprova equivalência integral.

A fonte Qualcomm de Android 5.15 veio do [kernel/msm](https://android.googlesource.com/kernel/msm/+/603278d412c33acb62666bf8e09ccfc0b8732165/drivers/soc/qcom/qcom_soc_wdt.c). O [manifesto do módulo](../references/nx809j-watchdog/qcom_soc_wdt.json) registra alterações de API e cabeçalho. O [manifesto do núcleo](../references/nx809j-watchdog/reviewed/sources.json) registra o doador, a adaptação ZTE e as evidências locais. Os tempos inferidos foram 9.360 ms para pet e 11.000 ms para bark. O [registro de provedores](../references/nx809j-watchdog/reviewed/kernel-providers.json) fixa os arquivos de kernel e seus hashes.

[Funções do módulo](../validation/qcom-soc-wdt-functions.json) · [Layout do módulo](../validation/qcom-soc-wdt-layout.json) · [Núcleo](../validation/qcom-wdt-core-report.json) · [Funções do núcleo](../validation/qcom-wdt-core-functions.json) · [Layout](../validation/qcom-wdt-core-layout.json) · [Bite](../validation/qcom-wdt-core-bite-emulation.json) · [Pet e trigger](../validation/qcom-wdt-core-kthread-emulation.json)

### Reprodução offline

Prepare o kernel e as ferramentas conforme o [processo de compilação](boot-qseecom-dma-reconstruction.md). Compile os provedores com [minidump](../tools/build_partial_minidump.sh), [qcom-scm](../tools/build_partial_qcom_scm.sh) e [ramdisk](zte-ramdisk-reboot-reconstruction.md). Os scripts dos dois primeiros usam CRCs originais como entradas diagnósticas para as próprias dependências.

Com `KERNEL_SOURCE`, `KERNEL_OUT` e `VENDOR_BOOT` configurados e os caminhos dos candidatos definidos, execute

```sh
python3 tools/build_qcom_watchdog_pair.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock-dir "$VENDOR_BOOT" --output /caminho/novo/watchdog \
  --provider-module "$MINIDUMP_KO" --provider-module "$SCM_KO" \
  --provider-module "$RAMDISK_KO"
```

Para repetir os testes, use o Python com Unicorn e pyelftools nos scripts `tools/test_qcom_wdt_bite_emulation.py` e `tools/test_qcom_wdt_kthread_emulation.py`, passando `--stock`, `--candidate` e `--output`. O candidato do núcleo fica em `watchdog/core/module/qcom_wdt_core.ko` no diretório de saída.

## English

Both modules remain **partial** and uninstalled. The SoC module matches in 9/9 raw functions, normalized layout and runtime sections. Its 11 import CRCs match, including four from the candidate core and seven generated from kernel source.

The core matches 19/22 raw functions and 20/22 after internal-call normalization. All six export CRCs and 74 import CRCs match. Seventy imports were generated from kernel source and four from separately compiled candidate providers. No stock CRC placeholders were needed for the core imports in this run. The provider modules remain experimental.

ARM64 emulation passed 168 bite and 66 pet/trigger scenarios with modeled services. The string pool matches after aligning the build path. The core layout and runtime sections still differ. No device test or installation occurred. The source records, reports and commands above apply to both languages.

## Fontes alternativas revisadas / Alternate sources reviewed

Foram examinadas duas versões públicas mais recentes do núcleo Qualcomm, de [SM8850 e SM8750](../references/nx809j-watchdog/alternate-sources/sources.json). Os arquivos fixados e seus hashes estão no manifesto. As versões têm uma implementação de contagem de interrupções semelhante à adaptação local. A candidata existente mantém a estrutura e os ajustes específicos observados no NX809J. As fontes alternativas não foram incorporadas nem compiladas nesta revisão.

Two newer public Qualcomm core versions from SM8850 and SM8750 were reviewed. The manifest pins the files and hashes. Their interrupt accounting is similar to the local adaptation. The existing candidate retains the NX809J-specific layout and adjustments. The alternate sources were not incorporated or built in this review.
