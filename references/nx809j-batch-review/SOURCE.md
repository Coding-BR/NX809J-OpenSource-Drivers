# Revisão em lote / Batch source review

[Plano / Plan](plan.json) · [Resultados e fontes / Results and sources](results.json) · [Revisões complementares / Supplemental reviews](supplemental.json) · [Ferramenta / Tool](../../tools/batch_source_trials.py)

## Português

O índice de funções e as regras Kbuild indicaram 48 fontes locais para tentativas adicionais. Todas coincidiram por SHA-256 com os arquivos da revisão pública indicada. A compilação exploratória produziu 23 módulos e falhou em 25. Apenas `adsp_loader_dlkm` passou nas comparações selecionadas de funções, CRCs e seções. Seu [relatório independente](../../docs/adsp-loader-dlkm-reconstruction.md) contém os limites e a assinatura. Os demais permanecem pendentes.

As regras Kbuild foram usadas como pistas. A ferramenta tenta um único objeto fonte por módulo e pode omitir objetos, cabeçalhos e configurações necessários. Uma falha não prova que o módulo seja impossível de reconstruir. Os resultados registram as diferenças observadas e os erros disponíveis. Nenhum teste carregou módulos no aparelho.

## English

The function index and Kbuild rules identified 48 local source leads for additional trials. All matched the indicated public revision by SHA-256. Exploratory builds produced 23 modules and failed for 25. Only `adsp_loader_dlkm` passed the selected function, CRC and section comparisons. Its [independent report](../../docs/adsp-loader-dlkm-reconstruction.md) records limits and signature verification. The others remain pending.

Kbuild rules were used as leads. The tool tries one source object per module and may omit required objects, headers and configuration. A failure does not establish that reconstruction is impossible. Results record observed differences and available errors. No test loaded modules on the phone.

~~~sh
python3 tools/batch_source_trials.py \
  --plan references/nx809j-batch-review/plan.json \
  --index references/nx809j-function-index/index.json \
  --common /path/kernel --vendor /path/vendor \
  --kernel-out /path/kernel-build --symvers /path/diagnostic.symvers \
  --stock /path/stock-modules --python /path/venv/bin/python \
  --tools "$PWD/tools" --output /path/new-trials
~~~

Acrescente `--build` para compilar. / Add `--build` to compile. A toolchain ARM64 compatível deve estar no PATH. / A compatible ARM64 toolchain must be on PATH.

A revisão complementar também testou cinco composições. `swr_dlkm` passou após ajustar a visibilidade dos tipos de regmap. [Relatório](../../docs/swr-dlkm-reconstruction.md). / The supplemental review also tested five composites. `swr_dlkm` passed after adjusting regmap type visibility. [Report](../../docs/swr-dlkm-reconstruction.md#english).
