# gpio_keys_nubia · Ensaio no NX809J / NX809J trial

## Resultado / Result

**Ativo com assinatura Coding-BR.** O Android concluiu o boot no slot A com SELinux enforcing. O SHA-256 do arquivo e o Build ID em execução coincidem com a candidata. O driver está associado ao dispositivo de plataforma. A chave Game Space funcionou segundo o usuário. A coleta registrou cinco eventos `SW_PEN_INSERTED`, com valores 1, 0, 1, 0, 1 e respectivos `SYN_REPORT`.

**Live with the Coding-BR test signature.** Android booted on slot A with SELinux enforcing. The file SHA-256 and running Build ID match the candidate. The platform device is bound. The user confirmed the Game Space switch works. The capture recorded five `SW_PEN_INSERTED` events with values 1, 0, 1, 0, 1 and corresponding `SYN_REPORT` events.

O despertar, a concorrência e todos os demais comportamentos não foram validados fisicamente. O runtime normalizado difere do original. A identidade e a chave testada não comprovam equivalência integral. / Wakeup, concurrency and all other behavior remain physically unverified. Normalized runtime differs from stock. Identity and the tested switch do not establish full equivalence.

## Gravação e recuperação / Write and recovery

Com autorização específica, o aparelho entrou no TWRP. Foram conferidos slot, mapeamentos, tamanhos, montagens e hashes. Somente `vendor_dlkm_a` e `vbmeta_a` foram gravadas. Os hashes de leitura após a gravação coincidiram. O Android reiniciou e a restauração não foi necessária. / With specific authorization, TWRP checked the slot, mappings, sizes, mounts and hashes. Only the two named partitions were written. Readback hashes matched and Android booted. Rollback was not needed.

O par anterior permanece em `.build/gpio-keys-prepared/recovery/` e o par de teste em `.build/gpio-keys-prepared/test/`. Os scripts [de gravação](../tools/write_gpio_keys_nubia_trial.sh) e [de restauração](../tools/restore_gpio_keys_nubia_trial.sh) verificam hashes e não reiniciam o aparelho. Uma interrupção física pode exigir entrada manual no TWRP. / The previous pair and test pair remain in the paths above. A physical interruption may require manual TWRP entry.

## Evidências / Evidence

[Identidade e eventos](../validation/gpio-keys-nubia-device-result.json) · [Eventos capturados](../validation/gpio-keys-nubia-physical-events.txt) · [Gravação](../validation/gpio-keys-nubia-trial-write.json) · [Pré-verificação](../validation/gpio-keys-nubia-image-preflight.json) · [Assinatura](../validation/gpio-keys-nubia-signed-trial.json) · [Certificado público](../certificates/coding-br-gpio-keys-nubia-trial.pem) · [Revisão offline](gpio-keys-nubia-review.md)

A assinatura usa um certificado local de teste. A aceitação neste boot não demonstra confiança do fabricante. / The signature uses a local test certificate. Acceptance in this boot does not establish manufacturer trust.

Para repetir a coleta somente leitura / Repeat the read-only collection

~~~sh
python3 tools/probe_gpio_keys_nubia_device.py --adb /path/to/adb \
  --candidate .build/gpio-keys-signed-trial/gpio_keys_nubia.signed.ko \
  --output /tmp/gpio-keys-device-result.json
~~~
