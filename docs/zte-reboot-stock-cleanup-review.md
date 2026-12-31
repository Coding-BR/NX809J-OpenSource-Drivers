# zte_reboot_ext · revisão da remoção / Removal review

## Português

A [variante experimental](../references/nx809j-zte-reboot-stock-cleanup/stock-cleanup.patch) reproduz a remoção incondicional do kretprobe observada no ELF original. Retira o campo adicional que registra se a instalação do kretprobe teve sucesso. A fonte principal conserva a verificação de sucesso.

Em duas compilações idênticas, a variante passou de 8/14 para 11/14 funções com bytes brutos e chamadas diretas coincidentes. Os 32 CRCs de importação e 12 prefixos KCFI coincidiram. A emulação passou em 4.453 cenários, incluindo quatro falhas de registro. O runtime normalizado ainda diverge em `entry_panic`, `save_panic_buf_data_to_nvmem` e `zte_reboot_ext_probe`.

A variante não foi instalada. A remoção incondicional também ocorre após falha de registro. Na [implementação Linux 6.12.23](https://github.com/gregkh/linux/blob/v6.12.23/kernel/kprobes.c), o caminho de remoção de kretprobes pode acessar recursos que não foram criados. A documentação descreve a remoção após o registro. O teste simula a chamada de remoção e não executa o kernel. Por isso a fonte principal mantém a proteção. A correspondência integral e o comportamento físico seguem pendentes.

## English

The [experimental variant](../references/nx809j-zte-reboot-stock-cleanup/stock-cleanup.patch) reproduces unconditional kretprobe removal observed in the stock ELF. It removes the added registration-success field. The main source retains the success check.

Two identical builds increased raw function and direct-call matches from 8/14 to 11/14. All 32 import CRCs and 12 KCFI prefixes matched. The 4,453 simulated scenarios passed, including four registration failures. Normalized runtime still differs in `entry_panic`, `save_panic_buf_data_to_nvmem` and `zte_reboot_ext_probe`.

The variant was not installed. Unconditional removal also follows registration failure. In [Linux 6.12.23](https://github.com/gregkh/linux/blob/v6.12.23/kernel/kprobes.c), the kretprobe removal path can access resources that were never created. The documentation describes removal after registration. The emulator mocks removal and does not execute the kernel. The main source therefore retains its guard. Full equivalence and physical behavior remain unverified.

## Evidências e reprodução / Evidence and reproduction

[Resumo](../validation/zte-reboot-stock-cleanup-summary.json) · [Funções](../validation/zte-reboot-stock-cleanup-functions.json) · [Instruções](../validation/zte-reboot-stock-cleanup-instructions.json) · [CRCs](../validation/zte-reboot-stock-cleanup-versions.json) · [KCFI](../validation/zte-reboot-stock-cleanup-kcfi.json) · [Runtime](../validation/zte-reboot-stock-cleanup-runtime.json) · [Emulação](../validation/zte-reboot-stock-cleanup-emulation.json)

Use [build_zte_reboot_stock_cleanup_review.sh](../tools/build_zte_reboot_stock_cleanup_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `TEST_PYTHON` e `OUT` definidos. `SYMVERS` deve ser o arquivo `providers.symvers` produzido pela [compilação com Q6V5 reconstruído](zte-reboot-ext-q6-rebuilt.md). O diretório de saída deve ser novo. Use Clang Android r536225 build 12833971 no `PATH`. O script trabalha apenas com arquivos locais. / The script only builds and compares local files.
