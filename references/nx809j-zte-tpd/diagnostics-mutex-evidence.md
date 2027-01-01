# Diagnóstico e bloqueios / Diagnostics and mutex storage

A referência binária é o `zte_tpd.ko` original do NX809J, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`, Build ID `f8e6483a2e460be24278b63879be79b55d308d9d`. A análise local de instruções ARM64, relocações e acessos à memória orientou a implementação. O binário original não é redistribuído. Nenhuma fonte externa nova foi incorporada nesta etapa.

A análise do objeto reconstruído detectou bloqueios declarados como inteiros de oito bytes. Os objetos foram substituídos por `struct mutex`. Os testes ELF verificam tamanho e separação. A leitura de diagnóstico foi comparada com o original em [320 cenários](../../validation/zte-tpd-delta-show.json). O [relatório de compilação](../../validation/zte-tpd-reproducibility.json) registra dois resultados iguais. A candidata não foi assinada nem instalada.

The reference is the original NX809J module identified above. Local ARM64 instruction, relocation and memory-access analysis informed the implementation. The original binary is not redistributed. No new external source was incorporated in this stage. The ELF tests verify mutex sizes and separation. The candidate was not signed or installed.
