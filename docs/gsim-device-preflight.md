# GSI (gsim) · preparo e ensaio / preparation and trial


## Ensaio no aparelho / Device trial · 31/12/2026

O módulo Coding-BR foi instalado no slot A após autorização específica. O [resultado](../validation/gsim-device-result.json) confirma boot completo, SELinux em modo enforcing, hash do módulo, Build ID em execução, vínculo com `ipam` e hashes das partições. O teste ICMP pela interface Wi-Fi recebeu 3 de 3 respostas. O estado de Wi-Fi foi conferido após a conexão se estabilizar. Suspensão, retomada e tráfego prolongado continuam sem teste. Não houve mensagens correspondentes a `gsim` ou `ipam` na consulta ao log do kernel.

O TWRP não abriu o armazenamento criptografado. Os backups externos e as cópias temporárias em RAM no TWRP tiveram os hashes conferidos antes da gravação. A recuperação após reiniciar depende de reconectar o USB e reenviar as imagens externas pelo TWRP. Somente `vendor_dlkm_a` e `vbmeta_a` foram gravadas.

The Coding-BR module was installed on slot A after specific authorization. The [result](../validation/gsim-device-result.json) confirms complete boot, enforcing SELinux, module hash, running Build ID, `ipam` binding and partition hashes. The Wi-Fi ICMP test received 3 of 3 replies. Wi-Fi state was checked after the connection settled. Suspend, resume and sustained traffic remain untested. The kernel log query returned no `gsim` or `ipam` messages.

TWRP could not open encrypted storage. External backups and temporary RAM copies in TWRP were hash-verified before writing. Recovery after reboot requires reconnecting USB and sending the external images to TWRP again. Only `vendor_dlkm_a` and `vbmeta_a` were written.

## Português

A [revisão de fontes](gsim-source-abi.md) identifica a base pública. O Kbuild agora inclui explicitamente os diretórios locais de cabeçalhos. A compilação usa o caminho de origem original para `__FILE__`. Duas compilações limpas independentes produziram o mesmo SHA-256.

A [comparação de funções](../validation/gsim-recheck/functions-final.json) encontrou 215 nomes de símbolos coincidentes. Os [189 prefixos KCFI](../validation/gsim-recheck/kcfi-final.json) coincidem. Os [77 CRCs de importação e 81 de exportação](../validation/gsim-recheck/versions-final.json) coincidem. A [comparação normalizada](../validation/gsim-recheck/runtime-final.json) cobre seções de execução e relocações. O campo informativo `built_with=DDK` do original não é reproduzido. A assinatura de teste e os metadados de compilação também diferem. A [cópia assinada](../validation/gsim-recheck/signed-runtime.json) passou pela comparação normalizada.

A [sondagem somente de leitura](../validation/gsim-recheck/device-preflight.json) confirmou o GSI original em execução no slot A. O `ipam` está vinculado e usa 68 CRCs de exportação coincidentes. Isso não comprova operação física da candidata. O teste precisa verificar boot, identidade em execução, vínculo do `ipam`, rede e retomada.

O [preparo local](../validation/gsim-recheck/image-preflight.json) verificou o certificado Coding-BR, a integridade AVB, 23 descritores não alterados e os metadados de 319 caminhos. Somente `gsim.ko` mudou no EROFS. As imagens de teste e recuperação ficam em `testes-offline/gsim-recheck-20261231-PIPmAj/image`. O par de recuperação coincide com os hashes lidos no aparelho. Os arquivos privados e as imagens não são publicados.

O [verificador pós-boot](../tools/check_gsim_device.py) passou no [estado original](../validation/gsim-recheck/stock-check.json). Ele registra identidade, vínculo, hashes e estado das interfaces. Tráfego real e suspensão exigem testes adicionais.

**Na etapa de preparo, nenhuma partição havia sido gravada.** O ensaio exige autorização específica para `vendor_dlkm_a` e `vbmeta_a`. Antes de gravar, confirme o TWRP, a leitura das cópias e os hashes. Prepare no armazenamento acessível ao TWRP os arquivos `test-vendor_dlkm.img`, `test-vbmeta.img`, `recovery-vendor_dlkm.img` e `recovery-vbmeta.img` a partir dos diretórios de imagem correspondentes. Os scripts [de gravação](../tools/write_gsim_trial.sh) e [restauração](../tools/restore_gsim_trial.sh) conferem slot, tamanho, montagem e hashes. Eles não reiniciam o aparelho. Em caso de falha de boot ou identidade, restaure o par anterior no TWRP. A rede e a inicialização podem ser afetadas e uma recuperação manual pode ser necessária.

## English

The [source review](gsim-source-abi.md) identifies the public base. Kbuild now includes the local header directories explicitly. The build maps the source path used by `__FILE__`. Two independent clean builds produced the same SHA-256.

[Function comparison](../validation/gsim-recheck/functions-final.json) matched 215 symbol names. The [189 KCFI prefixes](../validation/gsim-recheck/kcfi-final.json) match. [All 77 import and 81 export CRCs](../validation/gsim-recheck/versions-final.json) match. The [normalized comparison](../validation/gsim-recheck/runtime-final.json) covers runtime sections and relocations. The stock `built_with=DDK` information field is not reproduced. The test signature and build metadata also differ. The [signed copy](../validation/gsim-recheck/signed-runtime.json) passed normalized comparison.

The [read-only probe](../validation/gsim-recheck/device-preflight.json) confirmed the original GSI is running on slot A. `ipam` is bound and uses 68 matching export CRCs. Physical operation of the candidate remains unverified. The trial needs boot, running identity, `ipam` binding, networking and resume checks.

[Local preparation](../validation/gsim-recheck/image-preflight.json) verified the Coding-BR certificate, AVB integrity, 23 unchanged descriptors and metadata for 319 paths. Only `gsim.ko` changed in EROFS. Test and recovery images are in `testes-offline/gsim-recheck-20261231-PIPmAj/image`. Recovery hashes match the device. Private files and images are not published.

The [post-boot checker](../tools/check_gsim_device.py) passed on the [stock state](../validation/gsim-recheck/stock-check.json). It records identity, binding, hashes and interface state. Actual traffic and suspend require further tests.

**During preparation, no partition had been written.** The trial requires specific authorization for `vendor_dlkm_a` and `vbmeta_a`. Before writing, confirm TWRP and read the backup copies and hashes. Stage the four named test and recovery images in TWRP-accessible storage. The [write](../tools/write_gsim_trial.sh) and [restore](../tools/restore_gsim_trial.sh) scripts check slot, size, mounts and hashes. They do not reboot. Restore the previous pair in TWRP if boot or identity fails. Networking and boot may be affected and manual recovery may be necessary.
