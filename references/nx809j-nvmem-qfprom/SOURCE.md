# nvmem_qfprom · Fontes / Sources

- Base pública GPL-2.0-only / Public GPL-2.0-only base · [Coding-BR Nubia SM8850, revisão fixa](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/drivers/nvmem/qfprom.c). SHA-256 `3ab4ca6c2b92ec11bbb4bcc9bde1143d802a25c6495def02e8ae679837de2ff3`.
- Leitura alinhada / Aligned reads · [Patch Linux v2, Naman Jain](https://lkml.indiana.edu/hypermail/linux/kernel/2410.3/04255.html). A implementação da leitura segue o patch público. / The read implementation follows the public patch.
- As tabelas `sun` e `canoe` foram extraídas como dados do ELF local original NX809J, SHA-256 `048f5c91ced2b51f9c6804e6f31f20e0aead17a94dc2053199bacc24ce3f5444`. [Dados extraídos](keepouts.json) · [Extrator](../../tools/extract_qfprom_keepouts.py). A associação de `alor` à tabela `canoe` corresponde à relocação no módulo original. / The two tables were extracted as data from the local original ELF. The `alor` association with `canoe` follows the stock relocation.
- [Alterações sobre a base / Changes to base](changes.patch) · [Código / Code](../../drivers/nvmem_qfprom/).

O código recompilado usa os valores recuperados do original. A revisão independente das políticas de acesso a fusíveis continua recomendada antes de qualquer uso físico. / The rebuilt code uses values recovered from the original. Independent review of fuse access policy remains advisable before any physical use.

~~~sh
/path/venv/bin/python tools/extract_qfprom_keepouts.py /path/nvmem_qfprom.ko
~~~
