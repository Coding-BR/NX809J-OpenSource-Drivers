# Luz do cooler / Cooler light

[Registro / Record](../validation/zte-led-fan-light.json) · [Driver v2](zte-led-deployment-v2.md)

## Português

Foi solicitado o efeito `0x03002001` pelo atributo `effect` do LED. A leitura retornou o mesmo valor. O driver selecionou `aw_fan2_1.bin` e registrou a conclusão da configuração, com modo 3 e submodo 2.

O perfil local passou pela validação dos registradores permitidos. A programação de flash permaneceu desabilitada. Nenhum comando de rotação do motor foi enviado. O usuário confirmou a luz acesa. Depois, a pedido, foi enviado `0x03000000`. O driver concluiu `aw_fan0_0.bin` e retornou o efeito desligado. O desligamento físico ainda não foi confirmado visualmente.

## English

The `0x03002001` effect was requested through the LED's `effect` attribute. Readback returned the same value. The driver selected `aw_fan2_1.bin` and logged configuration completion, mode 3 and submode 2.

The local profile passed the allowed-register check. Flash programming remained disabled. No motor-speed command was sent. The user confirmed the light was on. On request, `0x03000000` was then sent. The driver completed `aw_fan0_0.bin` and reported the off effect. Physical deactivation remains visually unconfirmed.
