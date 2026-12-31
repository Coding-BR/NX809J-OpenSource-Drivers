# AW9620x · candidata parcial / partial candidate

[Revisão posterior e testes locais / Later review and local tests](aw9620x-nx809j-offline-review.md)

## Português

O AW9620x é o sensor SAR capacitivo. A fonte pública do NX769J foi portada para os cabeçalhos do kernel 6.12.23 e compilada localmente com Android Clang 12833971. O módulo gerado tem os mesmos 63 CRCs de importação do original, verificados contra 32 objetos de fonte do kernel. Ambos não exportam símbolos e têm as mesmas dependências declaradas.

A comparação estrita falhou. Dos 80 nomes de função na união dos dois módulos, 10 passaram na comparação de corpo bruto e chamadas externas. O runtime normalizado diverge. Há quatro nomes presentes apenas no original e um apenas na candidata. A fonte continua parcial e não foi instalada, assinada ou testada no aparelho.

A opção de alimentação do código upstream foi habilitada porque o original importa as funções de regulador. Os caminhos de leitura de inteiros de atributos sysfs foram ajustados para `kstrtouint` e `kstrtoint` com base zero, conforme as chamadas observadas no original. O [patch](../references/nx809j-aw9620x-source-abi/port.patch) registra as demais adaptações de API e os limites de tamanho. As mudanças não estabelecem equivalência de comportamento.

## English

AW9620x is the capacitive SAR sensor. Public NX769J source was ported to the 6.12.23 kernel headers and built locally with Android Clang 12833971. All 63 import CRCs match the stock module and were checked against 32 kernel source objects. Neither module exports symbols, and their declared dependencies match.

Strict comparison failed. Of 80 function names in the union, 10 passed raw-body and external-call comparison. Normalized runtime differs. Four names occur only in stock and one only in the candidate. This remains a partial source candidate. No installation, signing or device test took place.

The upstream power option was enabled because stock imports regulator functions. Sysfs integer parsing paths were changed to base-zero `kstrtouint` and `kstrtoint` following the calls observed in stock. The patch records the other API adaptations and size checks. These changes do not establish behavioral equivalence.

## Evidências / Evidence

- [Fonte e hashes / Source and hashes](../references/nx809j-aw9620x-source-abi/sources.json)
- [Provedores do kernel / Kernel providers](../references/nx809j-aw9620x-source-abi/kernel-providers.json)
- [Arquivo revisado e não utilizado / Reviewed, unused file](../references/nx809j-aw9620x-source-abi/reviewed.json)
- [Resultado / Result](../validation/aw9620x-nx769j-partial.json)
- [Funções / Functions](../validation/aw9620x-nx769j-partial/functions.json) · [Runtime](../validation/aw9620x-nx769j-partial/runtime.json)

## Reproduzir / Reproduce

Com a árvore e a saída Kbuild ARM64 preparadas, use um diretório de saída novo. O comando termina com falha na exigência de correspondência estrita e grava as comparações antes de sair. / With prepared ARM64 Kbuild inputs, use a new output directory. The command exits on the strict-match requirement after writing the comparisons.

~~~sh
python3 tools/build_source_diagnostic.py --module aw9620x \
  --reference nx809j-aw9620x-source-abi --kernel-source /path/kernel-source \
  --kernel-out /path/prepared-kernel-out --stock /path/aw9620x.ko \
  --test-python /path/venv/bin/python3 --output /path/new-output
~~~
