# zte_misc · Identificação da compilação / Build identity

## Português

A verificação por ADB confirmou o kernel em execução `6.12.23-android16-5-gf1bdb13583da-ab13761046-4k`. O candidato local e a compilação anterior têm esse identificador no `vermagic`. A referência em disco no aparelho contém `6.12.23-maybe-dirty-4k`. A afirmação anterior de que o candidato divergia do kernel em execução estava incorreta.

No código GKI de referência, a função `same_magic` ignora o primeiro componente ao comparar módulos com CRCs, mantendo a comparação do restante. Isso ajuda a explicar a diferença observada. O carregador exato do fabricante ainda não foi verificado integralmente. Consulte o [código de referência](https://android.googlesource.com/kernel/common/+/f1bdb13583da85a47fcf1632a78ef52d6e6da651/kernel/module/version.c).

A [auditoria](../validation/zte-misc-build-identity.json) registra o candidato de SHA-256 `f05547ffc40483ffa7a853b324d40abb293dee84204ef01af13ae6cd5504606a`. Os três CRCs exportados, a classe e os namespaces coincidem. Os 30 CRCs de importação foram encontrados nos 15 módulos coletados, sem conflitos. Os três imports adicionais `kfree`, `mutex_lock` e `mutex_unlock` têm referências em outros módulos coletados. KCFI e a emulação ARM64 selecionada passaram novamente com este candidato. Os [79 cenários de bateria](../validation/zte-misc-current-battery.json) incluem a entrada vazia, limites com valores injetados e leituras de capacidade simuladas.

O dispositivo informa `CONFIG_MODULE_SIG_PROTECT=y` e `CONFIG_TRIM_UNUSED_KSYMS=y`. O ambiente local não reproduz essas opções integralmente. O candidato e o arquivo original não apresentam marcador de assinatura anexada. O dispositivo informa `sig_enforce=N`, SELinux ativo e `zte_misc` em estado `live`. A política de proteção de símbolos pode restringir o carregamento mesmo nessas condições. A lista de proteção efetiva e a aceitação do candidato continuam desconhecidas. O arquivo em disco tem o hash arquivado, sem comparação dos bytes em memória.

O parâmetro de identificação da bateria retornou “operação não permitida” na leitura por ADB. O binário original passa uma entrada vazia a `kstrtoint` e retorna -1 quando a conversão falha. A reconstrução reproduz esse caminho. A última entrada da tabela limita a faixa e não é selecionada como fornecedor. Os valores injetados nos testes são artificiais. A capacidade de projeto retornou 7500.

A compilação usa uma tabela diagnóstica, sem `Module.symvers` completo, `vmlinux` ou BTF correspondente. O compilador NDK utilizado difere do compilador do kernel em execução. A próxima etapa é resolver as diferenças de configuração e revisar duração e concorrência dos callbacks e a entrada da bateria. Qualquer ensaio de carregamento exige autorização específica e recuperação planejada. Nenhuma gravação ou instalação foi feita nesta etapa.

Para repetir a auditoria local, forneça a versão obtida por leitura do aparelho e os caminhos dos arquivos coletados.

~~~sh
python3 tools/audit_zte_misc_build_identity.py \
  --stock "$STOCK" --candidate "$CANDIDATE" \
  --kernel-release "$RUNNING_RELEASE" \
  --observed-modules "$COLLECTED_MODULES" --device-config "$DEVICE_CONFIG"
~~~

## English

The running kernel release matches the candidate and the previous candidate's vermagic. The stock file on the device reports `6.12.23-maybe-dirty-4k`. The earlier statement that the candidate differed from the running kernel was incorrect.

The reference GKI `same_magic` implementation skips the release component when CRCs are present. The exact vendor loader has not been fully verified. The [audit](../validation/zte-misc-build-identity.json) records matching export CRCs, classes and namespaces, and 30 matching import CRCs observed across 15 collected modules. KCFI and selected ARM64 emulation tests passed again for this candidate. The [79 battery cases](../validation/zte-misc-current-battery.json) cover empty input, injected boundary values and simulated capacity readings.

The stock battery vendor callback passes an empty buffer to `kstrtoint` and returns -1 on conversion failure. The device read returned “Operation not permitted”, consistent with that path. The final table entry bounds the range and is never selected as a vendor. Injected values are synthetic. The design capacity read returned 7500.

The device enables module signature protection and trims unused symbols. The local build does not fully reproduce those settings. Both files lack an appended signature marker. The device reports `sig_enforce=N` and SELinux enforcing. Effective symbol protection and loader acceptance remain unknown. No device writes or installations were performed.

The build uses diagnostic symbols and lacks the full kernel build artifacts and BTF. The compiler differs from the running kernel's compiler. Next, investigate configuration differences, callback lifetime and concurrency, and battery input. A physical loading test requires specific authorization and a recovery plan.
