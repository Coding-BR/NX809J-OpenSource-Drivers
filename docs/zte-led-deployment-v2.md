# zte_led v2 · Ensaio no NX809J / NX809J trial

[Registro / Record](../validation/zte-led-deployment-v2.json) · [Correção e hashes / Fix and hashes](../validation/zte-led-wake-fix.json) · [Ensaio anterior / Previous trial](zte-led-deployment.md)

[Ensaio da luz do cooler / Cooler light test](zte-led-fan-light.md)

## Português

**Instalado e ativo.** Com autorização, as duas partições do slot A foram gravadas pelo TWRP e conferidas por SHA-256. O Android concluiu o boot com SELinux enforcing. O módulo `zte_led` está ativo e o dispositivo `5-006a` está vinculado a ele.

O Build ID e o hash do arquivo correspondem à versão v2. A assinatura CMS do arquivo lido do aparelho foi verificada com o certificado público Coding-BR v2. A imposição de assinatura do kernel estava desativada. A verificação CMS identifica o arquivo e não estabelece confiança do kernel na chave.

O log registrou conclusão da inicialização do LED e quatro conclusões de configuração. A carga direta de firmware retornou `-2`, seguida do carregamento por fallback. O ueventd encontrou o firmware em `/vendor/firmware/`. No trecho coletado não apareceram a falha anterior de pré-verificação nem o erro `-22` de configuração. A programação de flash do controlador permaneceu desabilitada.

O brilho e os efeitos físicos não foram alterados manualmente neste ensaio. A emissão de luz e a cobertura de todos os efeitos ainda precisam de confirmação visual. O par de recuperação verificado permanece nos arquivos locais preparados.

## English

**Installed and live.** With authorization, both slot A partitions were written in TWRP and verified by SHA-256. Android completed boot with SELinux enforcing. The `zte_led` module is live and `5-006a` is bound to it.

The Build ID and file hash match v2. The CMS signature of the file read from the device verified against the Coding-BR v2 public certificate. Kernel module signature enforcement was disabled. CMS verification identifies the file and does not establish kernel trust in the key.

The log recorded LED initialization completion and four configuration completions. Direct firmware loading returned `-2`, followed by fallback loading. Ueventd found the firmware in `/vendor/firmware/`. The collected log contained no previous precheck I/O failure or `-22` configuration error. Controller flash programming remained disabled.

No manual brightness or physical effect test was performed. Light output and full effect coverage still need visual confirmation. The verified recovery pair remains in the prepared local files.
