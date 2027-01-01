# Origem do vermagic / Vermagic provenance

## Português

A configuração extraída do aparelho contém `CONFIG_LOCALVERSION="-4k"` e `CONFIG_LOCALVERSION_AUTO=y`. A árvore histórica local está sem metadados Git. O `scripts/setlocalversion` dessa árvore gerou `6.12.23-4k` na saída preparada. Os três módulos originais examinados usam `6.12.23-maybe-dirty-4k`.

O [Kleaf oficial fixado](../references/android-kleaf-build-review/sources.json) contém uma alternativa sem carimbo que usa `-maybe-dirty`. O código também pode acrescentar o prefixo de versão Android e geração KMI. A [regra de módulos externos](https://android.googlesource.com/kernel/build/+/76ceabc7a8f8298528c65e31e3a929e2b7f9c8bc/kleaf/impl/stamp.bzl) trata o carimbo externo separadamente. Isso oferece uma hipótese para o sufixo observado. A configuração e o processo de compilação usados pela ZTE continuam desconhecidos.

No código histórico local, `kernel/module/version.c` compara a parte posterior ao primeiro espaço quando `has_crcs` é verdadeiro. O chamador em `kernel/module/main.c` passa o índice da seção de versões. Um teste no computador compilou a função `same_magic` extraída dessa fonte. Para os três pares reais, a comparação coincidiu com CRCs, divergiu sem CRCs e rejeitou uma alteração das flags. Os módulos contêm entradas de versões. O kernel em execução pode conter alterações do fabricante. A verificação de CRCs, assinaturas, proteção GKI e outras condições de carregamento continua necessária.

Nenhum módulo foi alterado para simular o `vermagic` original. A diferença de texto isolada não estabelece aprovação ou rejeição no aparelho. Não houve ensaio de carregamento nesta rodada.

[Relatório reproduzível](../validation/module-vermagic-provenance-20270101.json) · [Fontes revisadas e hashes](../references/android-kleaf-build-review/sources.json)

~~~sh
python3 tools/audit_module_vermagic.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --kleaf-cache "$KLEAF_CACHE" \
  --pair llcc-qcom "$STOCK_DIR/llcc-qcom.ko" "$LLCC_CANDIDATE" \
  --output "$NEW_DIR/vermagic.json"
~~~

O cache Kleaf deve conter os arquivos do manifesto nos caminhos relativos indicados. O teste usa `cc`, `modinfo` e `modprobe` no computador.

## English

The device configuration sets `CONFIG_LOCALVERSION="-4k"` and enables automatic local versions. The historical local source tree has no Git metadata. Its `setlocalversion` produced `6.12.23-4k`. The three stock modules examined use `6.12.23-maybe-dirty-4k`.

The pinned official Kleaf source contains a non-stamped fallback using `-maybe-dirty`. Its kernel rule can also prepend the Android release and KMI generation. External module stamping is handled separately. This is a possible explanation. The OEM build process remains unknown.

The local historical kernel's `same_magic` skips the first space-delimited field when version CRCs are present. A host test compiled that exact function. All three pairs matched with CRCs, differed without CRCs and rejected changed flags. The modules contain version entries. The running kernel may contain OEM changes. CRC, signature, GKI protection and other loading checks remain necessary.

No module metadata was changed to imitate stock. The text difference alone does not establish device acceptance or rejection. No load test was performed.
