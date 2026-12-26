# zte_ir · Preparação de imagem / Image preflight

> **Atualização / Update** · [O substituto está ativo e passou nos testes de vínculo e controle / The replacement is live and passed binding and control checks](zte-ir-deployment.md). As notas abaixo registram a etapa anterior / The notes below describe the earlier stage.

[Registro / Record](../validation/zte-ir-image-preflight.json) · [Revisão / Review](zte-ir-review.md)

## Português

**As imagens estão preparadas e verificadas no computador. O candidato ainda não foi instalado ou carregado.** O original continua ativo no NX809J.

### Verificação somente leitura

O Android concluiu o boot no slot A. O módulo original está vinculado a `spi15.0`, com zero referências em uso no momento da coleta. O arquivo e o identificador de compilação em execução coincidiram com o original analisado. Os hashes de `vendor_dlkm_a` e `vbmeta_a` coincidiram com o par de recuperação local.

O SELinux está em enforcing. O sistema informou `sig_enforce=N`, `CONFIG_MODULE_SIG_FORCE` desativado e proteção de exportações habilitada. O kernel possui SHA-256 e o analisador PKCS#7 integrados. A aceitação da assinatura autoassinada Coding-BR pelo kernel permanece desconhecida. O boot verificado informou orange e verity informou enforcing.

### Imagens locais

O diretório ignorado pelo Git `.build/zte-ir-image/` contém `test/` com o par experimental e `recovery/` com o par atualmente instalado. A preparação comparou todos os arquivos extraídos e alterou somente `lib/modules/zte_ir.ko`. Os metadados de 319 caminhos coincidiram. A árvore de integridade e a assinatura de vbmeta foram verificadas. Os 23 descritores restantes, a chave AVB e as configurações de rollback foram preservados. A imagem de teste não possui FEC. Duas compilações independentes produziram imagens idênticas byte a byte.

Os hashes e tamanhos constam no registro. As imagens e as chaves privadas ficam fora do Git. A verificação local de recuperação por hash não demonstra uma restauração por escrita.

### Repetir a consulta

~~~sh
python3 tools/verify_zte_ir_device.py --adb /caminho/para/adb \
  --expected baseline --partition-hashes
~~~

Após uma instalação especificamente autorizada, `--expected candidate` confere os arquivos, a identidade em execução e os hashes do par de teste. Isso comprova identidade e vínculo, sem comprovar a transmissão.

### Preparar novamente

~~~sh
python3 tools/prepare_zte_ir_image.py --help
~~~

O utilitário exige o par anterior com os hashes registrados, o módulo assinado, a chave AVB correspondente, avbtool e as ferramentas EROFS. Ele opera apenas em arquivos locais e exige um diretório de saída novo.

### Etapas seguintes

Uma instalação exige autorização específica para gravar `vendor_dlkm_a` e `vbmeta_a` e reiniciar. Antes de qualquer escrita, conferir novamente o slot, os mapeamentos e tamanhos no TWRP, os alvos desmontados e os hashes do par de recuperação. Se alguma verificação falhar, interromper. Conferir os dois hashes após a escrita antes do reboot e preservar o par de recuperação correspondente.

Depois do boot, conferir a identidade e o vínculo SPI. Para testar a transmissão, utilizar um sinal conhecido fornecido pelo usuário e medir a forma de onda com equipamento apropriado. O utilitário `tests/device/zte_ir_probe.c` oferece `--check` sem acesso ao dispositivo e `--send` para uma única transmissão explícita. O modo de envio altera a portadora compartilhada, sem operação de leitura para restaurar o valor anterior. Requer autorização para o sinal e a frequência. Uma escrita concluída não comprova a emissão física.

## English

**The local images are prepared and verified. The candidate remains uninstalled and unloaded.** The stock module is live on the NX809J.

The read-only check matched the stock module hash, runtime build ID, SPI binding and both current partition hashes. SELinux is enforcing. Module signature enforcement reported N, SHA-256 and PKCS#7 are built in, and export protection is enabled. Kernel acceptance of the self-signed Coding-BR certificate remains unverified.

The local test and recovery pairs are under `.build/zte-ir-image/`. Only the target module changed among extracted files. Metadata matched for 319 paths, the hashtree and vbmeta signature verified, and 23 other descriptors plus the AVB key and rollback settings were preserved. The test image has no FEC. Two independent builds produced byte-identical images. No partition was written during this preparation.

The read-only command above verifies the baseline. After a specifically authorized installation, select `--expected candidate` to check runtime identity and partition hashes. A fresh TWRP mapping and recovery check is needed before any write and reboot. Physical transmission requires a known signal and independent waveform measurement. The probe's `--send` mode changes the shared carrier and cannot read back its previous value.
