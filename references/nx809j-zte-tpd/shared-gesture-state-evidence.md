# Estado compartilhado de gestos / Shared gesture state

Fonte de evidência / Evidence source

- Módulo original local / Local stock module: `verified-stock-union-20261230/zte_tpd.ko`
- SHA-256: `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`
- Build ID: `f8e6483a2e460be24278b63879be79b55d308d9d`
- Origem / Origin: coleta do NX809J registrada em [device.json](device.json). O binário original não é redistribuído. / Recorded NX809J collection. The stock binary is not redistributed.
- Método / Method: referências de relocação ELF AArch64 e comparação ARM64 com serviços simulados. / AArch64 ELF relocations and ARM64 comparison with modeled services.

As relocações do original ligam `set_finger_lock_flag` a `ufp_tp_ops+0xa0` e `+0x80`. `syna_dev_free_input_events` usa `+0xa0` e `+0xa2`. `syna_dev_resume` usa `+0xa0` e `+0x80`. `report_ufp_uevent` usa os mesmos campos. Os offsets são relativos ao símbolo, sem inferir endereços em execução.

Stock relocations link the finger-lock writer, input release and resume to the same fields used by event reporting. The candidate previously used separate globals. The correction uses the shared structure and normalizes nonzero finger-lock input to one, as observed in the stock instructions.

[Resultados / Results](../../validation/zte-tpd-shared-gesture-20270101/) include the previous and corrected comparisons. No device installation was performed.
