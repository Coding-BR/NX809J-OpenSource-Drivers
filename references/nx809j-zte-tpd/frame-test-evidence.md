# zte_tpd · Frame test evidence

## Português

A referência é o módulo ARM64 original do NX809J, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`, Build ID `f8e6483a2e460be24278b63879be79b55d308d9d`. O binário permanece local. A licença de redistribuição do fabricante não foi estabelecida.

As rotinas TRX, imagem e ruído foram comparadas com o código AArch64 e suas relocações. Os dois auxiliares de quadro compartilham a assinatura de callback observada no prefixo KCFI. As comparações em Unicorn usam serviços simulados e não exercitam o sensor físico. Os arquivos reconstruídos indicam sua licença.

## English

The reference is the original NX809J ARM64 module, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`, Build ID `f8e6483a2e460be24278b63879be79b55d308d9d`. The binary remains local. The vendor redistribution license has not been established.

The TRX, image and noise routines were compared with AArch64 code and relocations. Both frame helpers use the callback signature observed in the KCFI prefix. Unicorn comparisons use mocked services and do not exercise the physical sensor. Reconstructed files state their licenses.
