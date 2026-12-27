# heap_mem_ext_v01 · Ensaio no NX809J / NX809J trial

[Português](#português) · [English](#english)

## Português

**Boot e identidade aprovados.** O candidato Coding-BR está ativo no slot A. O Android concluiu o boot com SELinux enforcing. O Build ID carregado e o hash do arquivo coincidem com o candidato assinado localmente.

O consumidor `msm_memshare` está ativo e aparece como dependente em `/sys/module/heap_mem_ext_v01/holders`. O contador observado foi 1. A leitura do buffer atual do kernel não encontrou os marcadores de erro pesquisados.

### Gravação e recuperação

Com autorização específica, o TWRP conferiu os blocos, tamanhos, estado de montagem e hashes. Foram gravadas somente `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O boot terminou sem necessidade de restauração. O par anterior permanece em `.build/heap-mem-ext-v01-prepared/recovery/`.

A troca dos descritores QMI foi validada por identidade e vínculo com o consumidor. A troca real de mensagens e o comportamento de alocação/liberação permanecem sem teste físico. A assinatura PKCS#7 foi verificada localmente, sem comprovação de confiança da chave pelo kernel.

[Resultado](../validation/heap_mem_ext_v01-device-result.json) · [Gravação](../validation/heap_mem_ext_v01-twrp-write.txt) · [Hashes](../validation/heap_mem_ext_v01-trial-images.json) · [Reconstrução](heap-mem-ext-v01-reconstruction.md)

Consulta de identidade pelo Termux com root

~~~sh
su -c 'od -An -tx1 /sys/module/heap_mem_ext_v01/notes/.note.gnu.build-id; ls /sys/module/heap_mem_ext_v01/holders'
~~~

O Build ID esperado é `bc6ef76660049e58265396db78d73895ab800d8f`. O cabeçalho da nota precede esse identificador.

## English

**Boot and identity passed.** The Coding-BR candidate is live on slot A. Android completed boot with SELinux enforcing. The loaded Build ID and file hash match the locally signed candidate.

The `msm_memshare` consumer is live and appears in the module holders directory. The observed reference count was 1. The current kernel log buffer contained none of the searched error markers.

With specific authorization, TWRP checked block mappings, sizes, mount state and hashes. Only `vendor_dlkm_a` and `vbmeta_a` were written. Readback matched both hashes. Boot completed without rollback. The previous pair remains in the local recovery directory above.

Identity and consumer binding were verified. Actual QMI message exchange and allocation/free behavior remain untested. The PKCS#7 signature was verified locally. Kernel trust in the signing key was not established. [Post-boot evidence](../validation/heap_mem_ext_v01-device-result.json).
