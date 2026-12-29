# ifas_inner — comparação offline / Offline comparison

A fonte pública da reconstrução NX809J fornece as seis variáveis de ponteiro exportadas para KGSL. O [manifesto](../references/nx809j-boot-candidates/ifas_inner.json) fixa o arquivo de origem, a revisão e o SHA-256.

A cópia de compilação acrescenta a inicialização que retorna zero e a finalização vazia. Ambas foram identificadas na desmontagem do módulo original. A descrição do módulo também foi ajustada na cópia. O arquivo público permanece intacto.

Passaram 2/2 funções, 1/1 CRC de importação gerado do kernel e 6/6 CRCs de exportação. As seções e relocações normalizadas e os metadados verificados coincidem. A candidata permanece sem assinatura. Nenhum módulo foi carregado ou instalado. A integração com KGSL e o comportamento no aparelho continuam sem teste.

## English

The public NX809J reconstruction supplies the six exported KGSL function-pointer variables. The build copy adds a zero-returning initialization and empty cleanup observed in the original disassembly, and adjusts the module description. The pinned source is unchanged.

Both functions, the source-built import CRC, all six export CRCs, normalized sections and relocations, and checked metadata match offline. The unsigned candidate has not been installed or loaded. KGSL integration and device behavior remain untested.

[Comparison reports](../validation) · [Build procedure](vendor-source-crc-batch.md)
