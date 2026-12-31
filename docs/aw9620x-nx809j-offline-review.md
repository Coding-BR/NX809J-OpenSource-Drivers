# AW9620x no NX809J · revisão local

## Português

A candidata do sensor SAR capacitivo foi recompilada para ARM64. Duas compilações separadas, com a mesma árvore de kernel preparada, produziram o mesmo arquivo. Os 63 CRCs de importação coincidem com os do módulo original. Isso confirma a correspondência das importações e a repetibilidade desta compilação.

A equivalência completa continua pendente. A comparação estrita dos corpos de função aprovou 10 de 80 nomes na união e a comparação normalizada do módulo divergiu. `aw9620x_get_err_info` aparece apenas no original e `aw9620x_para_loaded` apenas na candidata. O sensor físico não foi testado e nenhum módulo foi instalado.

As correções locais cobrem a escrita mascarada, a seleção de endereço ISP, a sequência de abertura e fechamento APB e a recuperação do valor de ajuste. Foram revisados também os pontos de chamada de leitura dos checksums. A rotina de recuperação foi ligada aos caminhos de inicialização e atualização identificados no original.

## Testes e limites

| Rotina | Casos ARM64 simulados | Resultado |
| --- | ---: | --- |
| Escrita mascarada | 260 | Transações e retorno coincidem com leitura bem-sucedida. Três erros de leitura adicionais interrompem a escrita na candidata. |
| Leitura com acesso APB | 320 | Sequência, retorno e saída coincidem nos caminhos simulados. |
| Leitura ISP | 384 | Seleção do comando por endereço, retorno e saída coincidem. |
| Espera de conclusão ISP | 12 | Leituras, atrasos e retorno coincidem, incluindo limite e erro de leitura. |
| Recuperação de ajuste | 342 | Transações coincidem. Em 38 casos de falha de escrita do ajuste, a candidata retorna erro após tentar fechar o acesso. |

São 1.318 comparações com serviços simulados. Os testes cobrem as rotinas indicadas e não comprovam funcionamento integral, sensores, atualização de firmware ou comportamento em suspensão. As diferenças deliberadas de tratamento de erro precisam de revisão na integração.

O caminho de identificação de chip no original também usa leitura APB no endereço `0x4190`. A integração equivalente na candidata ainda precisa ser analisada. Os demais caminhos de firmware, registro de dispositivo e remoção exigem validação própria.

## Fontes e evidências

- [Fonte GPL do NX769J, revisões e hashes](../references/nx809j-aw9620x-source-abi/sources.json)
- [Diferenças aplicadas à fonte](../references/nx809j-aw9620x-source-abi/port.patch) · [Busca e referências de revisão](../references/nx809j-aw9620x-source-abi/search-20261231.json)
- [Compilações e CRCs](../validation/aw9620x-nx809j-bits/build-comparison.json) · [Funções](../validation/aw9620x-nx809j-bits/functions.json) · [Runtime](../validation/aw9620x-nx809j-bits/runtime.json)
- Resultados individuais em [validation/aw9620x-nx809j-bits](../validation/aw9620x-nx809j-bits/). Os testes usam o módulo original extraído da coleta autorizada.

Os arquivos descompilados públicos foram usados como referência de leitura e conferidos com as instruções do módulo original. As buscas em árvores truncadas não comprovam ausência de outras fontes. O código-base continua sendo a fonte GPL identificada do NX769J.

## English

The ARM64 SAR sensor candidate builds reproducibly against the same prepared kernel output. Both module builds were byte-identical and all 63 import CRCs matched stock. Strict function comparison matched 10 of 80 names and normalized module comparison still differed. No module was installed and the physical sensor was not tested.

Five routines were compared in 1,318 simulated ARM64 cases. Masked writes, APB and ISP reads, ISP polling and trim recovery were revised. Three additional candidate-only read errors prevent writes. In 38 trim-write failure cases the candidate reports the failure after attempting to close access. The stock behavior differs there.

The stock chip-identification path also reads address `0x4190` through APB. Candidate integration and the remaining firmware, registration and removal paths still need review. The source and evidence links above identify the inputs and test results.

## Reproduzir / Reproduce

Prepare a saída Kbuild ARM64 e os provedores de símbolos conforme [a configuração](../references/nx809j-aw9620x-source-abi/diagnostic.json). O diagnóstico estrito pode encerrar com erro enquanto houver diferenças. Use o módulo gerado somente nos testes locais. / Prepare the ARM64 Kbuild output and symbol providers. Strict diagnosis may exit with an error while differences remain. Use the generated module for local tests only.

```sh
python3 tools/build_source_diagnostic.py --module aw9620x \
  --reference nx809j-aw9620x-source-abi --kernel-source /path/kernel-source \
  --kernel-out /path/prepared-kernel-out --stock /path/aw9620x.ko \
  --test-python /path/venv/bin/python3 --output /path/new-output
python3 tools/test_aw9620x_reg_read_all_val.py --stock /path/aw9620x.ko \
  --candidate /path/new-output/module/aw9620x.ko --output /path/read-all.json
```

Os demais testes seguem o mesmo formato com os scripts em `tools/test_aw9620x_*.py`. Para comparar duas compilações locais, use `tools/compare_aw9620x_builds.py` com `--stock`, `--candidate`, `--repeat` e `--output`. / The other test scripts use the same arguments. The build comparison also accepts a second candidate with `--repeat`.
