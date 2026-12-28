# ftmmod · Fontes / Sources

| Material | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|
| `ftmmod.ko`, local `nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/` | NX809J stock ELF | GPL per module metadata | `fe598a656ef1dbbcc48c78b0f9eb94ee1e6fe05c07f4e073f3e1c6470abbc4eb` |
| `kmparam.ko`, local `new-chat-5/work/nx809j/upstream/reference_modules/full_vendor_boot/` | NX809J provider | GPL per module metadata | `9813fc808fa7de6fd86494bb33fce596a7b131b1a6d6c0e4e8346335f3c814b0` |
| `qcom-scm.ko`, same local directory | NX809J provider | GPL v2 per module metadata | `0ce277e1903c855b49d274e0dc305628d6bdf817f8687c91db44bf699cb49d94` |
| [Código / Code](../../drivers/ftmmod/ftmmod.c) | Local reconstruction | GPL-2.0-only | `28c3c3490fca080d7149636887a9023fcd46b6a4bf18d31ca29e9fe0223e1122` |

A análise do ELF, das relocações e do ARM64 usou Ghidra. A [revisão](../../validation/ftmmod-ghidra-review.json) identifica as funções analisadas. Os provedores originais confirmam os CRCs e as classes de exportação de `is_secboot_device` e `qcom_scm_qseecom_call`. A origem dos arquivos locais é a coleta de referência do projeto.

ELF, relocation and ARM64 analysis used Ghidra. The stock providers establish the CRCs and export classes of the two external symbols. The local files came from the project's reference collection.

## Referência externa consultada / External reference reviewed

[Android common kernel qcom_scm.c](https://android.googlesource.com/kernel/common.git/+/14b6320953a3f856a3f93bf9a0e423395baa593d/drivers/firmware/qcom/qcom_scm.c), commit `14b6320953a3f856a3f93bf9a0e423395baa593d`, GPL-2.0-only, SHA-256 `8f1fbf64363590ea3c55b5bf4267a301792948473df9d837f4efa0206b9a5001`. A função de mesmo nome nessa árvore tem outra interface e nenhum código foi incorporado. / The same-named function in this tree has a different interface. No code was incorporated.

## Revisão do buffer / Buffer review

A desmontagem do provedor local `qcom-scm.ko` mostrou leituras até `0x57` e escritas até `0x6f` no argumento de `qcom_scm_qseecom_call`. A candidata agora reserva 0x70 bytes e verifica os deslocamentos em compilação. A emulação ampliada reproduziu falha de canário com a candidata anterior e passou com a atual. As mensagens foram conferidas no ELF de `ftmmod.ko`. / Disassembly of the local provider showed reads through offset 0x57 and writes through 0x6f. The candidate now reserves 0x70 bytes with compile-time offset checks. The expanded simulation triggered a stack canary failure on the previous candidate and passed with the current one. Diagnostic messages were checked against the stock FTM ELF.
