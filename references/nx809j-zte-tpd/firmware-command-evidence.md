# zte_tpd · Firmware command evidence

## Português

A referência é o módulo ARM64 original coletado do NX809J em `/vendor_dlkm/lib/modules/zte_tpd.ko`. SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. Build ID `f8e6483a2e460be24278b63879be79b55d308d9d`. O binário do fabricante permanece local e sua licença de redistribuição não foi estabelecida.

A análise das relocações ELF e do código AArch64 orientou `tpd_test_cmd_store` em `.text+0x256f4` e `tpfwupgrade_store` em `.text+0x36f8`. Foram conferidos os argumentos, mensagens, caminhos de erro e offsets de dados. Os testes usam serviços simulados em Unicorn. A implementação reconstruída está sob a licença indicada nos arquivos de código. A limpeza do ponteiro após falha de alocação é uma diferença deliberada.

## English

The reference is the original NX809J ARM64 module at `/vendor_dlkm/lib/modules/zte_tpd.ko`. SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. Build ID `f8e6483a2e460be24278b63879be79b55d308d9d`. The vendor binary remains local and its redistribution license has not been established.

ELF relocations and AArch64 code informed `tpd_test_cmd_store` at `.text+0x256f4` and `tpfwupgrade_store` at `.text+0x36f8`. Arguments, messages, error paths and data offsets were checked. Tests use mocked services in Unicorn. The reconstructed implementation uses the license stated in the source files. Clearing the pointer after allocation failure is an intentional difference.
