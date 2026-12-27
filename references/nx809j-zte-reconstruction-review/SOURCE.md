# Revisão ZTE / ZTE review

As fontes públicas Coding-BR foram avaliadas como pistas. A revisão usou análise estática do ELF original e comparação de funções. Nenhum módulo foi instalado. / Public Coding-BR sources were evaluated as leads using static analysis of the original ELF and function comparisons. No module was installed.

| Arquivo / File | Origem / Origin | Revisão / Revision | Licença / License | Git blob | SHA-256 | Caminho de trabalho / Working path |
|---|---|---|---|---|---|---|
| `zte_reboot_ext.c` | [Coding-BR](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/zte-drivers/zte_reboot_ext/zte_reboot_ext.c) | `efee6f411184886b0fbdaf63fc9db36b3ed96036` | GPL-2.0-only | `efef75f600fb0c25e5e727e0ab66852fdcb28cda` | `adffe308be475521c9b37221d9b819ed8326c0b79d099a850356978d57a50f82` | `.build/zte-new-source/zte_reboot_ext/zte_reboot_ext.c` |
| `zte_fingerprint.c` | [Coding-BR](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/zte-drivers/zte_fingerprint/zte_fingerprint.c) | `efee6f411184886b0fbdaf63fc9db36b3ed96036` | GPL-2.0-only | `6fe958d6e05cda3701a19ad2d1be00360cbf769b` | `dadd380d67ef721c169bd6435a4eac2988411ae8681338a780d2f5bc0af6d5f3` | `.build/zte-new-source/zte_fingerprint/zte_fingerprint.c` |

O `zte_reboot_ext` compilou com 2/14 funções iguais. A variante em [patch](zte-reboot-ext-variant.patch) ajusta tipos de callbacks, a verificação de caracteres e o retorno do notifier. Chegou a 4/14 funções e continua divergente. O `zte_fingerprint` falhou na etapa modpost por símbolos de wakeup não disponíveis na tabela de provedores. / `zte_reboot_ext` built with 2/14 matching functions. The patch adjusts callback types, character checks and notifier return. It reached 4/14 and remains divergent. `zte_fingerprint` failed modpost on unavailable wakeup symbols.

[Resultados estruturados / Structured results](results.json). Os dados de análise local ficam em `.build/zte-reconstruction-evidence/`. / Local analysis evidence is in `.build/zte-reconstruction-evidence/`.
