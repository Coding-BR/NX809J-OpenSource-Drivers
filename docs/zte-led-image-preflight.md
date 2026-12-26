# zte_led · Imagem de teste / Test image

[Registro / Record](../validation/zte-led-image-preflight.json) · [Revisão / Review](zte-led-review.md)

## Português

**Registro histórico da preparação local.** O candidato foi instalado e revertido após falhas RGB. Consulte o [ensaio e a restauração](zte-led-deployment.md). A coleta somente leitura confirmou o NX809J no slot A, o módulo original vinculado a `5-006a`, o cliente zlog ativo e os hashes das partições iguais ao par de recuperação local.

A imagem de teste altera apenas `lib/modules/zte_led.ko` entre os arquivos extraídos. Os modos, donos e atributos estendidos dos 319 caminhos coincidem. A assinatura CMS, a árvore de integridade e a assinatura de vbmeta foram verificadas. A chave AVB, as opções de rollback e os outros 23 descritores foram preservados. Duas gerações independentes produziram imagens idênticas.

A imagem anterior excedeu o limite da partição com blocos de 4 KiB. A imagem final usa LZ4HC com blocos físicos de 8 KiB, compatíveis com o código EROFS disponível. O ensaio posterior confirmou o boot com essa imagem. A imagem não tem FEC.

### Arquivos locais

Em `.build/zte-led-image-verified/test/` estão `vendor_dlkm.img` e `vbmeta.img` de teste. O par em `recovery/` corresponde aos hashes observados no aparelho. As imagens e chaves privadas ficam fora do Git. O utilitário de preparação trabalha em arquivos locais.

A sonda ARM64 `tests/device/zte_led_probe.c` foi compilada e testada em arquivos simulados. `--check` apenas lê. `--apply N`, com N entre 1 e 16, exige o build ID do candidato e o gatilho `none`, solicita brilho por 500 ms e tenta restaurar o valor anterior. A leitura de brilho confirma o estado solicitado pelo sistema. A emissão física precisa de observação. Uma interrupção abrupta pode impedir a restauração.

### Antes de qualquer gravação

É necessária autorização específica para gravar `vendor_dlkm_a` e `vbmeta_a` e reiniciar. Conferir no TWRP o slot, os mapeamentos, os tamanhos e a ausência de montagem dos alvos. Revalidar os hashes do par de recuperação antes da escrita. Se qualquer condição divergir, interromper. Conferir os hashes gravados antes de reiniciar. Não habilitar a programação de flash do controlador LED.

Após o boot, usar o verificador para conferir o vínculo e o build ID. A sonda de brilho requer autorização específica para alterar temporariamente o LED. A preparação local não escreveu no aparelho. O ensaio posterior está documentado no registro de implantação.

## English

**Historical local preparation record.** The candidate was installed and rolled back after RGB failures. See the [trial and rollback](zte-led-deployment.md). The read-only check confirmed the NX809J on slot A, the original module bound to `5-006a`, live zlog and partition hashes matching the local recovery pair.

The test image changes only `lib/modules/zte_led.ko` among extracted files. Mode, ownership and extended attributes match for 319 paths. CMS, the hashtree and the vbmeta signature verified. The AVB key, rollback settings and 23 other descriptors were preserved. Two independent builds produced identical images.

The earlier 4 KiB cluster image exceeded the partition limit. The final image uses LZ4HC with 8 KiB physical clusters supported by the available EROFS code. The later trial confirmed boot with this image. The image has no FEC.

### Local files

The test pair is in `.build/zte-led-image-verified/test/`. The `recovery/` pair matches the observed device hashes. Images and private keys remain outside Git. The preparation tool operates on local files.

The ARM64 probe was built and tested against simulated files. `--check` only reads. `--apply N`, with N from 1 to 16, requires the candidate build ID and the `none` trigger, requests brightness for 500 ms and attempts to restore the previous value. Brightness readback confirms the requested system state. Physical light needs observation. Abrupt termination can prevent restoration.

### Before any write

Specific authorization is required to write `vendor_dlkm_a` and `vbmeta_a` and reboot. Check slot, mappings, sizes and unmounted targets in TWRP. Recheck recovery hashes before writing. Stop if any condition differs. Verify written hashes before rebooting. Keep LED controller flash programming disabled.

After boot, verify binding and build ID. The brightness probe requires specific authorization for its temporary LED change. Local preparation did not write to the device. The later trial is recorded in the deployment report.

## Comandos locais / Local commands

~~~sh
python3 tools/verify_zte_led_device.py --adb /path/to/adb --expected baseline --partition-hashes
python3 tests/device/test_zte_led_probe.py
ANDROID_CC=/path/to/aarch64-linux-android35-clang OUT=/tmp/zte-led-probe \
  tools/build_zte_led_probe.sh
~~~

Para reconstruir as imagens / To rebuild images

~~~sh
python3 tools/prepare_zte_led_image.py --help
~~~

O script exige o par anterior registrado em [zte_ir](zte-ir-image-preflight.md), o candidato assinado, a chave AVB correspondente e as ferramentas locais EROFS e avbtool. / The script requires the recorded prior pair, signed candidate, matching AVB key and local EROFS and avbtool tools.
