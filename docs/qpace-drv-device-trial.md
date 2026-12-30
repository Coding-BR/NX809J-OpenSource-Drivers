# qpace_drv · Ensaio no NX809J / NX809J trial

## Português

**Ativo com assinatura de teste Coding-BR.** O Android iniciou no slot A com SELinux enforcing. O arquivo instalado e o Build ID do módulo em execução coincidem com a candidata. O dispositivo de plataforma QPaCE está vinculado ao driver. O zram está ativo com algoritmo `lz4` e lista `qpace_drv` como dependência.

Isso confirma a identidade e o vínculo observados neste boot. Não foi comprovada uma operação física de compressão ou cópia pelo QPaCE. DMA, interrupções, energia, interconnect e concorrência reais permanecem sem validação completa. O runtime normalizado difere do original e o prefixo de versão do `vermagic` também difere.

## English

**Live with the Coding-BR test signature.** Android booted on slot A with SELinux enforcing. The installed file and running module Build ID match the candidate. The QPaCE platform device is bound to the driver. Zram is active with `lz4` and lists `qpace_drv` as a dependency.

This confirms the observed identity and binding on this boot. No physical QPaCE compression or copy operation was demonstrated. Real DMA, interrupts, power, interconnect and concurrency remain incompletely validated. Normalized runtime differs from stock, as does the `vermagic` release prefix.

## Comparação e assinatura / Comparison and signature

Foram comparados 44 CRCs de importação e 10 de exportação, 1.856 cenários de filas e 30 casos simulados de plataforma. Duas compilações locais idênticas foram obtidas. O certificado público de teste identifica Coding-BR. A assinatura CMS foi verificada localmente. A aceitação neste boot não estabelece confiança do fabricante. / Two local builds matched. The test CMS signature was verified locally. Acceptance on this boot does not establish manufacturer trust.

## Gravação e recuperação / Write and recovery

O par anterior foi copiado e seus hashes conferidos antes da gravação. No TWRP foram verificados slot, mapeamentos, montagens, tamanhos e hashes. Somente `vendor_dlkm_a` e `vbmeta_a` foram gravadas. A leitura posterior confirmou os dois hashes e o Android iniciou. A restauração não foi necessária. O par anterior está em `.build/qpace-prepared/recovery/` e a candidata em `.build/qpace-prepared/test/`. / The previous pair was backed up and verified. Only the two named partitions were written. Readback matched and Android booted. Rollback was not needed.

Os scripts [de gravação](../tools/write_qpace_trial.sh) e [de restauração](../tools/restore_qpace_trial.sh) verificam pré-condições e não reiniciam o aparelho. Uma interrupção física pode exigir entrada manual no TWRP. / A physical interruption may require manual TWRP entry.

## Evidências / Evidence

[Resultado no aparelho](../validation/qpace-drv-device-result.json) · [Gravação](../validation/qpace-drv-trial-write.json) · [Pré-verificação](../validation/qpace-drv-image-preflight.json) · [Assinatura](../validation/qpace-drv-signed-trial.json) · [Certificado público](../certificates/coding-br-qpace-trial.pem) · [Revisão](qpace-drv-review.md)

Para repetir a coleta somente leitura / Repeat the read-only collection

~~~sh
python3 tools/probe_qpace_device.py --adb /path/to/adb \
  --candidate .build/qpace-signed-trial/qpace_drv.signed.ko \
  --output /tmp/qpace-device-result.json
~~~
