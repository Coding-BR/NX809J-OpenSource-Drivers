# Eventos de log do toque / Touch log events

Referência local: `NX809J-apoio-compilacao/recuperacao-e-compilacoes/verified-stock-union-20261230/zte_tpd.ko`, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. Módulo original do aparelho, sem licença de redistribuição estabelecida. O binário não é incluído. LLVM e Ghidra 12.2 via REA confirmaram a ordem das operações. Evidência REA `ev_1e98428e4ada16db18bd7172b042bce7c5893a484ae9c3ce9e8939b587b535c3`, disponível na sessão de análise.

A candidata anterior, commit `e8a72fb9012b4f07c12c4be446b37c8f13d553a9`, divergiu em 696 de 912 casos. O original consulta o relógio apenas com contagem existente, aceita o índice zero e registra a duração nas repetições. A candidata conserva retorno defensivo para índice fora da faixa e dispositivo ausente. O original apresenta uma instrução de interrupção para índice fora da faixa e pressupõe dispositivo válido.

[Resultados](../../validation/zte-tpd-zlog-check-20270101/). A entrega foi comparada em 4.608 casos com relógio de 250 Hz e serviços simulados. Foram observadas 2.192 entregas e 2.416 supressões em 18 tipos. O registro inicial e o transporte real de logs não foram testados.

LLVM and Ghidra corroborated the rate-accounting flow. Modeled delivery matched for the tested inputs. The defensive invalid-state behavior differs as described above. Physical operation remains unverified.
