# zte_led · Imagens corrigidas / Corrected images

**Ensaio posterior instalado e ativo / Later trial installed and live** · [Resultado / Result](zte-led-deployment-v2.md)

[Registro e hashes / Record and hashes](../validation/zte-led-wake-fix.json) · [Investigação / Investigation](zte-led-wake-fix.md) · [Ensaio anterior / Previous trial](zte-led-deployment.md)

## Português

**Imagens verificadas localmente. Nenhuma gravação foi feita no aparelho nesta etapa.** O NX809J continuou com o par anterior, confirmado por leitura dos hashes e do vínculo do driver.

A versão corrigida tem assinatura CMS verificada com o novo certificado público [Coding-BR wake v2](../certificates/coding-br-zte-led-wake-v2.pem). A chave privada anterior do LED não estava disponível. A nova chave privada fica somente no armazenamento local protegido. O kernel do aparelho estava com imposição de assinatura de módulos desativada, então a assinatura local identifica o arquivo e não comprova confiança pelo kernel.

As imagens de teste alteram apenas o arquivo do módulo entre os arquivos extraídos. Os metadados dos 319 caminhos coincidem. A árvore de integridade e a assinatura de vbmeta passaram na verificação. A chave AVB, as opções de rollback e os outros 23 descritores foram preservados. Duas gerações independentes produziram imagens idênticas. A imagem não tem FEC.

O par anterior foi preservado como recuperação. Os arquivos ficam em `.build/zte-led-wake-image/test/` e `recovery/`. A sonda ARM64 foi compilada e passou nos testes simulados com o Build ID novo. Ela não foi instalada nem executada no aparelho.

Um novo ensaio requer autorização específica para gravar `vendor_dlkm_a` e `vbmeta_a` e reiniciar. No TWRP, conferir slot, mapeamentos, tamanhos, ausência de montagem e hashes antes da escrita. Conferir ambos os hashes depois. Se houver falha, restaurar o par anterior e permanecer no TWRP até confirmar os hashes. Após o boot, verificar identidade e vínculo em modo somente leitura. O teste físico de brilho exige autorização separada. A programação de flash do controlador permanece desabilitada.

## English

**Images verified locally. No device writes were performed in this stage.** Read-only hashes and driver binding confirmed that NX809J retained the previous pair.

The corrected version has a CMS signature verified with the new [Coding-BR wake v2 public certificate](../certificates/coding-br-zte-led-wake-v2.pem). The previous LED private key was unavailable. The new private key stays in protected local storage. Module signature enforcement was disabled on the device, so local signing identifies the file and does not establish kernel trust.

Only the module file changes among extracted files. Metadata matches for 319 paths. The hashtree and vbmeta signature verified. The AVB key, rollback settings and 23 other descriptors were preserved. Two independent builds produced identical images. The image has no FEC.

The previous pair is preserved for recovery. Files are under `.build/zte-led-wake-image/test/` and `recovery/`. The ARM64 probe was built and passed simulated tests with the new Build ID. It was not installed or run on the device.

A new trial requires specific authorization to write `vendor_dlkm_a` and `vbmeta_a` and reboot. In TWRP, check slot, mappings, sizes, unmounted targets and hashes before writing. Verify both hashes afterward. On failure, restore the previous pair and stay in TWRP until hashes are confirmed. After boot, verify identity and binding read-only. Physical brightness testing needs separate authorization. Controller flash programming remains disabled.
