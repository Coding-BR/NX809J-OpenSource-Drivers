# Logbuf · reconstrução offline / offline reconstruction

As candidatas `qcom_logbuf_vendor_hooks` e `qcom_logbuf_boot_log` foram compiladas com Clang r536225. A comparação encontrou respectivamente 5/5 e 4/4 funções idênticas em bytes brutos, além de seções e relocações normalizadas iguais. Os CRCs de importação coincidem em 10/10 e 17/17. Não houve assinatura, instalação ou teste no aparelho.

As fontes, revisões e hashes estão nos manifestos [vendor hooks](../references/nx809j-boot-candidates/qcom_logbuf_vendor_hooks.json) e [boot log](../references/nx809j-boot-candidates/qcom_logbuf_boot_log.json). As opções de configuração da compilação estão nos respectivos Makefiles. O processo compila os provedores declarados e confere os CRCs de exportação gerados pelo Kbuild com os originais. Para essa verificação de exportações, o Kbuild pode emitir avisos de importações não resolvidas. Esses avisos não validam a implementação dos provedores.

O provedor [minidump](minidump-partial-reconstruction.md) permanece parcial. Seus 14 CRCs de exportação coincidem, mas três funções ainda divergem. Portanto, as duas candidatas ficam classificadas com provedor parcial. `debug_symbol` também é compilado para verificar seus dois CRCs de exportação. Os relatórios detalham os imports e os estados dos provedores em `validation/boot-qcom_logbuf_*-import-providers.json` e `*-module-providers.json`.

Para reproduzir, configure `KERNEL_SOURCE`, `KERNEL_OUT`, `TEST_PYTHON`, `VENDOR_BOOT`, `BOOT_MANIFEST` e o compilador conforme [o índice offline](offline-progress-index.md). Execute `OUT=/caminho/novo tools/build_boot_candidate.sh qcom_logbuf_vendor_hooks` ou `qcom_logbuf_boot_log`. O diretório de saída deve ser novo. O script não carrega módulos.

## English

Both logbuf candidates match stock function bytes and normalized runtime sections offline. All import CRCs match source-generated values. Their `minidump` provider remains partial despite matching export CRCs. The candidates are unsigned and untested on the device. Source URLs, revisions, hashes, configuration and provider reports are linked above.
