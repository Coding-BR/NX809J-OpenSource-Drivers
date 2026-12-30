# QCACLD3 EHT v8 · ensaio histórico

A v8 foi instalada com autorização e passou no boot e em testes selecionados de conectividade em 5 GHz. A [v9](qcacld3-eht-security-v9.md) a substituiu após novo ensaio. A v8 usou o compilador NDK r530567e, cuja geração de código diferiu bastante da versão fixada no projeto.

A [emulação de segurança](../validation/qcacld3-eht-v8-security-emulation.json) registrou 235.008 cenários coincidentes para a função corrigida. O [resultado físico](../validation/qcacld3-eht-v8-device-result.json) inclui a perda inicial de dois pacotes em cinco após reconectar, seguida de duas medições de 10/10. A [transferência local](../validation/qcacld3-eht-v8-extended-tcp.json) não aumentou os contadores de erros ou descartes. A v8 permanece como par de recuperação local da v9.
