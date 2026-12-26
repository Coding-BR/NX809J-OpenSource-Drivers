# zte_ir no NX809J / zte_ir on the NX809J

> **Atualização / Update** · [A transferência SPI passou / SPI transfer passed](zte-ir-transmission.md). A emissão óptica permanece sem medição / Optical emission remains unmeasured.

[Assinatura conferida no arquivo do aparelho / Device-file signature verified](../validation/zte-ir-signature-check.json) · [Registro / Record](../validation/zte-ir-deployment.json) · [Preparação / Preflight](zte-ir-image-preflight.md) · [Fonte / Source](../drivers/zte_ir/)

## Português

**O substituto Coding-BR está ativo no slot A.** O Android concluiu o boot e o vínculo SPI foi confirmado. A transmissão infravermelha física permanece sem teste.

O TWRP confirmou os alvos desmontados, tamanhos e hashes do par de recuperação. Foram gravadas somente `vendor_dlkm_a` e `vbmeta_a`. Os hashes das duas partições foram conferidos antes do reboot e novamente no Android. O par anterior permanece em `.build/zte-ir-image/recovery/`.

O SHA-256 do módulo instalado e o Build ID em execução coincidem com o candidato registrado. O módulo está live, vinculado a `spi15.0`, com `/dev/zte_ir` disponível. A abertura e o fechamento passaram, e uma chamada de controle não suportada retornou `ENOTTY` como esperado. A referência voltou a zero. A sonda temporária foi removida. A identidade do `zlog_common` também foi conferida.

A assinatura Coding-BR foi verificada localmente com o certificado público. A confiança desse certificado pelo kernel não foi estabelecida. O SELinux permaneceu em enforcing.

A emulação anterior cobriu 89 casos de codificação. O teste no aparelho não enviou sinais IR. Para validar emissão e temporização, é necessário um sinal conhecido autorizado e medição da forma de onda. A equivalência completa permanece sem comprovação.

### Conferência somente leitura

~~~sh
python3 tools/verify_zte_ir_device.py --adb /caminho/para/adb \
  --expected candidate --partition-hashes
~~~

## English

**The Coding-BR replacement is live on slot A.** Android completed boot and the SPI binding was confirmed. Physical infrared transmission remains untested.

TWRP checked unmounted targets, sizes and recovery hashes. Only `vendor_dlkm_a` and `vbmeta_a` were written. Both hashes were verified before reboot and again in Android. The previous pair remains under `.build/zte-ir-image/recovery/`.

The installed module hash and runtime Build ID match the recorded candidate. The driver is live on `spi15.0` with `/dev/zte_ir` present. Open and close passed, and an unsupported ioctl returned `ENOTTY`. The reference count returned to zero. The temporary probe was removed. The `zlog_common` identity was also checked.

The Coding-BR signature was verified locally using the public certificate. Kernel trust in that certificate was not established. SELinux remained enforcing. Physical waveform and timing require an authorized known signal and independent measurement. Full equivalence remains unproven.
