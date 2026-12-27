# stub_dlkm · Ensaio no NX809J / NX809J trial

[Português](#português) · [English](#english)

## Português

**Boot, identidade e registro ALSA aprovados.** O candidato Coding-BR está ativo no slot A com SELinux enforcing. O hash e o Build ID carregado coincidem com o candidato. A versão exposta é `coding-br-stub_dlkm-review`.

O dispositivo de plataforma está vinculado a `msm-stub-codec`. As listas ALSA de cartões e PCM mantiveram os hashes anteriores, incluindo as 12 entradas MSM stub. O buffer atual do kernel não apresentou os marcadores de erro pesquisados.

### Gravação e recuperação

O TWRP conferiu slot, mapeamentos, tamanhos, montagem e hashes. Com autorização específica, foram gravadas somente `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android iniciou sem restauração.

O par anterior permanece em `.build/stub-dlkm-prepared-16k/recovery/`. A imagem testada usa LZ4HC com limite de cluster de 16 KiB. A reprodução e a captura de áudio físico permanecem sem teste.

[Resultado](../validation/stub-dlkm-device-result.json) · [Gravação](../validation/stub-dlkm-twrp-write.txt) · [Hashes](../validation/stub-dlkm-trial-images.json) · [Pré-verificação](stub-dlkm-image-preflight.md)

Consulta somente leitura

~~~sh
python3 tools/probe_stub_dlkm_trial.py --mode trial --adb /caminho/para/adb
~~~

## English

**Boot, identity and ALSA registration passed.** The Coding-BR candidate is live on slot A with SELinux enforcing. The file hash and loaded Build ID match. Its version is `coding-br-stub_dlkm-review`.

The platform device is bound to `msm-stub-codec`. ALSA card and PCM hashes matched the baseline, including 12 MSM stub entries. The current kernel log buffer had none of the searched error markers.

TWRP verified the target mappings, sizes, mount state and hashes. Only `vendor_dlkm_a` and `vbmeta_a` were written. Readback matched both images. Boot completed without rollback. The recovery pair remains in the local directory above.

Physical playback and capture remain untested. Kernel trust in the local signing key remains unproven.
