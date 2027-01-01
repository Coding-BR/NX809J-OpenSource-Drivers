# zte_tpd · Firmware parser evidence

## Português

A referência é o módulo ARM64 original do NX809J, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`, Build ID `f8e6483a2e460be24278b63879be79b55d308d9d`. O binário permanece local. A licença de redistribuição do fabricante não foi estabelecida.

A análise de `syna_tcm_parse_fw_image` e `syna_tcm_do_fw_update` usou o código ARM64, as relocações e as tabelas de dados do original. Os testes em Unicorn com serviços simulados cobrem metadados, CRC, seleção e argumentos da atualização. A estrutura compartilhada foi verificada por tamanho e offsets durante a compilação. Os limites adicionais rejeitam dados truncados e o formato alternativo sem os 36 bytes necessários. O teste não executa gravação de firmware no sensor.

## English

The reference is the original NX809J ARM64 module, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`, Build ID `f8e6483a2e460be24278b63879be79b55d308d9d`. The binary remains local. The vendor redistribution license has not been established.

Analysis of `syna_tcm_parse_fw_image` and `syna_tcm_do_fw_update` used the stock ARM64 code, relocations and data tables. Unicorn tests with mocked services cover metadata, CRC, selection and update arguments. Structure sizes and offsets are checked during compilation. Additional bounds checks reject truncated data and alternate configurations shorter than 36 bytes. The tests do not write firmware to the sensor.
