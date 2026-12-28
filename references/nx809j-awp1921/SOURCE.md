# AWP1921 · Fontes / Sources

| Material | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|
| `awp1921.ko`, coleta local / local collection, `../nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/awp1921.ko` | NX809J Android 16, 6.12.23 | GPL v2 in module metadata | `7574edbb00eb8bf3fa812a950796e5acd3b266661ebb5c0dab320e370de4d101` |
| [Código local / Local code](../../drivers/awp1921/awp1921.c) | Reconstrução local a partir do ELF / Local ELF reconstruction | GPL-2.0-only | `b537d791bb3d719e6177478d5eca3414b101933893b96844424fc94117bacf79` |

A análise utilizou Ghidra 12.2 via REA, símbolos, relocações e execução ARM64 com serviços simulados. A [revisão](../../validation/awp1921-ghidra-review.json) identifica as funções examinadas. Nenhuma árvore pública específica foi encontrada nas buscas por `awp1921_i2c_probe`, `enableMicroPump` e `awp1921 micropump`. A pista anterior de `trancevibrator.c` era heurística e não foi usada.

Analysis used Ghidra 12.2 through REA, symbols, relocations and ARM64 execution with mocked services. No matching public source tree was found in those searches. The earlier `trancevibrator.c` lead was heuristic and was not used.

## Documentação consultada / Documentation reviewed

As páginas oficiais abaixo orientaram a revisão das APIs. O comportamento específico veio do ELF. / These official pages informed API review. Device-specific behavior came from the ELF.

- [Drivers I²C](https://docs.kernel.org/6.12/i2c/writing-clients.html) · Linux 6.12 · [fonte da documentação / documentation source](https://github.com/torvalds/linux/blob/v6.12/Documentation/i2c/writing-clients.rst).
- [Workqueues](https://docs.kernel.org/6.12/core-api/workqueue.html) · Linux 6.12 · [fonte / source](https://github.com/torvalds/linux/blob/v6.12/Documentation/core-api/workqueue.rst).
- [Sistema /proc](https://docs.kernel.org/6.12/filesystems/proc.html) · Linux 6.12 · [fonte / source](https://github.com/torvalds/linux/blob/v6.12/Documentation/filesystems/proc.rst).

As páginas são referências de API consultadas. Os arquivos da documentação mantêm suas licenças no projeto Linux. / These pages are API references. Documentation licensing is recorded in the Linux project.

| Arquivo consultado / Reviewed file | Revisão / Revision | Licença / License | SHA-256 local |
|---|---|---|---|
| [`Documentation/i2c/writing-clients.rst`](https://github.com/torvalds/linux/blob/v6.12/Documentation/i2c/writing-clients.rst) | v6.12 | Sem SPDX no arquivo / no file SPDX; Linux COPYING | `3c796ac453aa279344b02b91a578453eac80f1b409a400185213a534bf4b64d2` |
| [`Documentation/core-api/workqueue.rst`](https://github.com/torvalds/linux/blob/v6.12/Documentation/core-api/workqueue.rst) | v6.12 | Sem SPDX no arquivo / no file SPDX; Linux COPYING | `c406ea880503a459a44d5152f13f058f31ccd55f70cbd59cc772d7d812cb8145` |
| [`Documentation/filesystems/proc.rst`](https://github.com/torvalds/linux/blob/v6.12/Documentation/filesystems/proc.rst) | v6.12 | GPL-2.0 (SPDX) | `4577fa50db8fadbce338af1b64535608da42316208c962aeb08f4d91fe68636e` |

As cópias locais em `/tmp/nx809j-full-build.4aQEXq/kernel/Documentation/` coincidiram com os hashes da revisão v6.12. / Local copies matched the v6.12 hashes.

A revisão dos diagnósticos e aliases utilizou as relocações e strings do mesmo ELF local. O hash do código acima corresponde à revisão atual. A versão anterior permanece no histórico Git. / The diagnostic and alias review used relocations and strings from the same local ELF. The code hash above identifies the current revision. The previous version remains in Git history.
