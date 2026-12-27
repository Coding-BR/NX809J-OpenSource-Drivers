# reboot-mode · Ensaio físico

[Português](#português) · [English](#english)

## Português

**Boot e identidade aprovados.** O `reboot-mode` Coding-BR está ativo no NX809J com versão `coding-br-reboot-mode-1`. O hash do arquivo e o Build ID carregado coincidem com o candidato. O Android concluiu o boot com SELinux enforcing.

O consumidor `qcom_pon` está ativo e aparece em `/sys/module/reboot_mode/holders`. O contador de referências informado é 1.

O TWRP revalidou os alvos e o par anterior. As duas partições autorizadas foram gravadas e os hashes de leitura coincidiram. Não foi necessária restauração.

O funcionamento de modos durante uma reinicialização real permanece sem teste. O ensaio não acionou gravação de motivo de reinício pelo consumidor.

[Resultado pós-boot](../validation/reboot-mode-device-result.json) · [Reconstrução](reboot-mode-reconstruction.md) · [Fontes](../references/linux-reboot-mode/SOURCE.md)

~~~sh
su -c 'cat /sys/module/reboot_mode/version'
~~~

## English

**Boot and identity passed.** The Coding-BR module and `qcom_pon` are live. The file hash and loaded Build ID match. Android completed boot with SELinux enforcing.

The authorized TWRP write verified the target mappings, sizes, mount state and image hashes. Readback matched both test images. No rollback was needed.

Actual reboot-mode behavior remains untested. The trial did not trigger a reboot-reason write by the consumer. [Post-boot evidence](../validation/reboot-mode-device-result.json).
