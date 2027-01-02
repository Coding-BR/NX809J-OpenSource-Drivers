# cpucp_fast · comparação com WALT / WALT comparison

Duas compilações independentes produziram o mesmo módulo. Coincidiram 5/5 funções, 15/15 CRCs de importação e 5/5 marcas KCFI. O runtime normalizado coincidiu. Quatorze CRCs vieram de objetos do kernel e um do objeto WALT compilado de fontes.

A função `sched_walt_oscillate` e seu CRC coincidem no objeto WALT. O restante do objeto mantém funções e importações divergentes. A comparação de WALT é parcial e a ligação não comprova um módulo WALT carregável. O resultado de CPUCP FAST permanece parcial. Nenhum aparelho foi consultado ou alterado nesta etapa.

Two independent builds matched. All five functions, 15 import CRCs and five KCFI tags matched, along with normalized runtime. The WALT function and CRC match in the source-built object. Other WALT functions and imports differ, and a loadable WALT module remains unverified. No device access occurred.

- [Resultado / Result](../validation/cpucp-fast-source-linked-candidate.json) · [Evidências / Evidence](../validation/cpucp-fast-source-provider-20270102/)
- [Compilação CPUCP FAST](../tools/rebuild_cpucp_fast_source_provider.py) · [Compilação WALT](../tools/build_sched_walt_source_review.py)
- [Fontes CPUCP FAST](../references/nx809j-cpucp-fast-source-abi/) · [Pendências](../inventory/offline-remaining.md)
