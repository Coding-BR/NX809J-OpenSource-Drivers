# pm_debug · Ensaio no NX809J

## Resultado

Em 30/12/2026, o Android concluiu o boot no slot A com SELinux enforcing. O `pm_debug` assinado Coding-BR está carregado. O SHA-256 do arquivo e o Build ID do módulo em execução coincidem com a candidata. O driver de plataforma foi registrado e os 15 parâmetros puderam ser lidos. O `smem` permanece carregado e o Wi-Fi está ativo.

O [resultado da coleta](../validation/pm-debug-device-result.json) registra os critérios verificados. O registro do driver de plataforma não comprova associação a um dispositivo físico. Suspensão, retomada, eventos de rede, concorrência e comportamento integral continuam sem validação. A ausência de erros relacionados no trecho atual do log do kernel tem alcance limitado.

## Gravação e recuperação

Com autorização específica, o aparelho foi reiniciado no TWRP. O script conferiu a versão do TWRP, slot, mapeamentos, tamanhos, acesso de escrita, montagens e hashes. Foram gravadas somente `vendor_dlkm_a` e `vbmeta_a`. Os hashes foram conferidos após a escrita. O Android foi reiniciado e a recuperação não foi necessária.

O par anterior com Wi-Fi v10 permanece em `.build/pm-debug-prepared/recovery/`. O par de teste está em `.build/pm-debug-prepared/test/`. Os [hashes e a pré-verificação](../validation/pm-debug-image-preflight.json) e o [registro da gravação](../validation/pm-debug-trial-write.json) estão disponíveis. Os scripts [de gravação](../tools/write_pm_debug_trial.sh) e [restauração](../tools/restore_pm_debug_trial.sh) exigem TWRP e verificam os pares esperados. Se o boot falhar e o ADB ficar indisponível, pode ser necessário entrar fisicamente no TWRP.

## Evidências

[Revisão offline](pm-debug-review.md) · [Assinatura e compilação](../validation/pm-debug-signed-trial.json) · [Certificado público](../certificates/coding-br-pm-debug-trial.pem)

A assinatura usa um certificado local de teste. A aceitação observada neste boot não demonstra confiança do fabricante nem equivalência integral do driver.

Para repetir a coleta somente leitura, execute `python3 tools/probe_pm_debug_device.py --adb /caminho/para/adb` na raiz do projeto.
