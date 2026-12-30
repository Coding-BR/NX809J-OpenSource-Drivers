# nubia_hw_version · Ensaio no NX809J / NX809J trial

## Português

**Ativo com assinatura de teste Coding-BR.** O Android iniciou no slot A com SELinux enforcing. O SHA-256 do arquivo e o Build ID em execução coincidem com a candidata. O dispositivo de plataforma está vinculado ao driver.

Os atributos de leitura conferem com o boot anterior.

| Atributo | Antes e depois |
|---|---|
| PCB | `MB_D` |
| RF | `CHINA` |
| Carga | `V2A` |
| HML | `0` |

O CRC RF foi recuperado por meio do tipo público inferido. Coincidem 25 CRCs de importação, cinco de exportação e 19 etiquetas KCFI. Os 8.545 cenários simulados passaram. O runtime normalizado difere do original. A precisão independente dos GPIOs, os demais caminhos físicos e a concorrência permanecem sem validação completa.

## English

**Live with the Coding-BR test signature.** Android booted on slot A with SELinux enforcing. The file SHA-256 and running Build ID match the candidate. The platform device is bound.

The four read-only attributes match the previous boot as shown above. The inferred public type produced the stock RF CRC. All listed CRCs, KCFI tags and 8,545 simulated cases matched. Normalized runtime differs from stock. Independent GPIO accuracy, other physical paths and concurrency remain incompletely validated.

## Gravação e recuperação / Write and recovery

Com autorização específica, o TWRP verificou as pré-condições e gravou somente `vendor_dlkm_a` e `vbmeta_a`. Os hashes de leitura coincidiram e o Android iniciou. A restauração não foi necessária. O par anterior permanece em `.build/nubia-hw-prepared/recovery/`. / With specific authorization, only the two named partitions were written. Readback matched and Android booted. Rollback was not needed.

Os scripts [de gravação](../tools/write_nubia_hw_version_trial.sh) e [de restauração](../tools/restore_nubia_hw_version_trial.sh) não reiniciam o aparelho. Uma interrupção física pode exigir entrada manual no TWRP. A assinatura é de um certificado local de teste. / The signature uses a local test certificate.

## Evidências / Evidence

[Resultado](../validation/nubia-hw-version-device-result.json) · [Estado anterior](../validation/nubia-hw-version-before.json) · [Gravação](../validation/nubia-hw-version-trial-write.json) · [Imagens](../validation/nubia-hw-version-image-preflight.json) · [Assinatura](../validation/nubia-hw-version-signed-trial.json) · [Certificado público](../certificates/coding-br-nubia-hw-version-trial.pem) · [Revisão](nubia-hw-version-review.md)

Para repetir a coleta somente leitura / Repeat the read-only collection

~~~sh
python3 tools/probe_nubia_hw_version_device.py --adb /path/to/adb \
  --candidate .build/nubia-hw-signed-trial/nubia_hw_version.signed.ko \
  --output /tmp/nubia-hw-device-result.json
~~~
