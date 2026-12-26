# zte_ir · Ensaio de transmissão / Transmission test

[Registro / Record](../validation/zte-ir-transmission.json) · [Instalação / Deployment](zte-ir-deployment.md)

## Português

**A transferência SPI passou no aparelho. A emissão óptica permanece sem medição.**

Foi enviada uma única sequência sintética de quatro pulsos de 1.000 µs, com portadora solicitada de 38 kHz. A sequência não contém um comando de controle remoto. O driver produziu 152 palavras de 16 bits e a escrita concluiu sem erro.

Os contadores de `spi15.0` passaram de zero para 304 bytes transmitidos, uma mensagem e uma transferência síncrona. Erros e timeouts permaneceram em zero. A referência do módulo voltou a zero e os arquivos temporários foram removidos.

O teste alterou a portadora compartilhada para 38 kHz. O driver não oferece leitura do valor anterior. Os contadores confirmam a transferência informada pelo controlador. A emissão luminosa, a frequência real e a temporização precisam de receptor óptico ou osciloscópio com sensor adequado. Nenhum equipamento independente estava disponível no computador.

## English

**The SPI transfer passed on the phone. Optical emission remains unmeasured.**

One synthetic sequence of four 1,000 µs pulses was sent with a requested 38 kHz carrier. It contains no remote-control command. The driver produced 152 16-bit words and the write completed successfully.

The `spi15.0` counters increased by 304 transmitted bytes, one message and one synchronous transfer. Errors and timeouts remained zero. The module reference count returned to zero and temporary files were removed.

The test set the shared carrier to 38 kHz. The driver cannot read back its previous value. Controller statistics establish a reported SPI transfer. An independent optical receiver or oscilloscope with a suitable sensor is needed to verify light output, frequency and timing. No independent measurement equipment was available on the host.
