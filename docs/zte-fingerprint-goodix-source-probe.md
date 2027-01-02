# zte_fingerprint · comparação com Goodix / Goodix comparison

## Português

O Build ID do `zte_fingerprint` carregado no NX809J coincidiu com o do módulo original arquivado. A consulta foi somente de leitura. [Identidade observada](../validation/zte-fingerprint-live-identity.json).

Os originais `zte_fingerprint` e `fp_goodix` têm 30 nomes de funções com bytes brutos e chamadas externas diretas coincidentes. Os 74 CRCs de importação e as 23 etiquetas KCFI coincidem. As relocações e os dados diferem, incluindo textos de log e metadados de módulo. A comparação dos bytes anteriores à relocação não demonstra equivalência dos dois módulos. [Revisão dos originais](../validation/zte-fingerprint-stock-variant-review.json).

A reconstrução [Goodix fixada](../references/coding-br-fp-goodix/SOURCE.md) foi preparada em uma árvore temporária com o nome `zte_fingerprint` e os prefixos de log correspondentes. O código anterior em `drivers/zte_fingerprint` foi preservado. Duas compilações independentes produziram objetos idênticos. Dos 30 nomes originais, 25 coincidiram em bytes e chamadas externas diretas. A normalização de chamadas internas elevou o resultado a 26. As 23 etiquetas KCFI coincidiram.

Foram comparados 270 cenários de GPIO, reset e alimentação e 32 cenários de abertura com serviços simulados em ARM64. Todos coincidiram nos resultados observados pelo teste. A comparação do runtime completo ainda diverge. `gf_ioctl`, `gf_open`, `gf_parse_dts` e `gf_probe` seguem com diferenças após a normalização de chamadas internas. `gf_compat_ioctl` coincide após essa normalização.

A comparação de `gf_ioctl` com REA e Ghidra mostrou diferenças no texto descompilado e nas instruções. Uma emulação adicional comparou 1.020 combinações de comandos, estado de abertura, cópia e eventos de tecla. Os resultados observados coincidiram, com serviços simulados e sem comparar mensagens de log. A cópia com falha foi simulada integralmente. [Revisão REA](../validation/zte-fingerprint-gf-ioctl-rea.json) · [Teste de ioctl](../tools/test_zte_fingerprint_ioctl_emulation.py).

Para `gf_parse_dts`, 52 cenários simulados cobriram inicialização, pinctrl, regulador, GPIO e falhas. As chamadas e os resultados observados coincidiram. O código de máquina segue diferente. [Revisão REA](../validation/zte-fingerprint-gf-parse-dts-rea.json) · [Teste](../tools/test_zte_fingerprint_parse_emulation.py).

Para `gf_probe`, 20 cenários simulados cobriram a criação do dispositivo, a lista de menores, a entrada e falhas de inicialização. As chamadas e os resultados selecionados coincidiram. O teste usa serviços simulados e não verifica o trabalho assíncrono real. [Revisão REA](../validation/zte-fingerprint-gf-probe-rea.json) · [Teste](../tools/test_zte_fingerprint_probe_emulation.py).

No teste de abertura, 16 dos 32 cenários registraram uma escrita em `device_list + 0x70` quando não havia dispositivo correspondente. O original e a candidata fizeram a mesma escrita no modelo emulado. Esse caminho merece revisão de segurança de memória antes de qualquer ensaio físico. [Teste de abertura](../tools/test_zte_fingerprint_open_emulation.py).

Uma segunda etapa vinculou duas candidatas completas para diagnóstico, com SHA-256 idêntico. Os 74 CRCs de importação coincidiram com os originais após geração a partir de fontes, sendo 68 do kernel e 6 dos provedores de módulo. O provedor `zlog_common` permanece parcial e o runtime normalizado da candidata ainda diverge. Metadados, comportamento integral e hardware ainda exigem validação. Nenhum módulo foi instalado.

Na revisão seguinte, o Kbuild gerou a identificação `vermagic` do original arquivado usando a versão de compilação extraída dele. As seções executáveis coincidem com as da candidata anterior. O aparelho informou uma versão de kernel diferente na consulta de leitura. O código histórico local de `same_magic` ignora o prefixo de versão quando há CRCs. A identidade desse código com o kernel em execução ainda não foi demonstrada. [Auditoria dos metadados](../validation/zte-fingerprint-vermagic-review.json).

A [implementação Linux 6.12.23 de `same_magic`](https://github.com/gregkh/linux/blob/v6.12.23/kernel/module/version.c#L73-L82) também contém essa condição. A [documentação do Kbuild](https://docs.kernel.org/kbuild/modules.html) descreve a preparação de módulos externos e a necessidade de informações de versão. O [auditor](../tools/audit_zte_fingerprint_vermagic.py) registra a origem e os limites da comparação.

## English

The loaded `zte_fingerprint` build ID matched the archived stock module. The device query was read-only. [Observed identity](../validation/zte-fingerprint-live-identity.json).

The stock `zte_fingerprint` and `fp_goodix` modules share 30 names with matching raw function bytes and direct external calls. Their 74 import CRCs and 23 KCFI tags match. Relocations and data differ, including log strings and module metadata. Pre-relocation bytes alone do not establish module equivalence. [Stock comparison](../validation/zte-fingerprint-stock-variant-review.json).

The [pinned Goodix reconstruction](../references/coding-br-fp-goodix/SOURCE.md) was staged under the `zte_fingerprint` module name with matching log prefixes. The existing `drivers/zte_fingerprint` source was preserved. Two independent builds produced identical objects. Of 30 original names, 25 matched in raw bytes and direct external calls. Internal-call normalization raised this to 26. All 23 KCFI tags matched.

The selected ARM64 simulations matched in 270 GPIO, reset and power cases and 32 open-path cases with mocked services. Full runtime comparison still differs. `gf_ioctl`, `gf_open`, `gf_parse_dts` and `gf_probe` remain different after internal-call normalization. `gf_compat_ioctl` matches after normalization.

REA and Ghidra showed decompiled text and instruction differences in `gf_ioctl`. An additional simulation compared 1,020 command, open-state, copy and key-event combinations. Observed results matched with mocked services and logging excluded. Copy failures were simulated as complete failures. [REA review](../validation/zte-fingerprint-gf-ioctl-rea.json) · [Ioctl test](../tools/test_zte_fingerprint_ioctl_emulation.py).

For `gf_parse_dts`, 52 simulated cases covered initialization, pinctrl, regulator, GPIO and failures. Observed calls and results matched. Machine code still differs. [REA review](../validation/zte-fingerprint-gf-parse-dts-rea.json) · [Test](../tools/test_zte_fingerprint_parse_emulation.py).

For `gf_probe`, 20 simulated cases covered device creation, the minor bitmap, input and initialization failures. Selected calls and results matched. The test uses mocked services and does not verify real asynchronous work. [REA review](../validation/zte-fingerprint-gf-probe-rea.json) · [Test](../tools/test_zte_fingerprint_probe_emulation.py).

In the open-path test, 16 of 32 scenarios recorded a write to `device_list + 0x70` when no matching device existed. Stock and candidate made the same write in the emulated model. This path warrants memory-safety review before any physical test. [Open test](../tools/test_zte_fingerprint_open_emulation.py).

A second stage linked two diagnostic candidates with identical SHA-256 hashes. All 74 import CRCs matched stock after generation from source, including 68 kernel and 6 module-provider CRCs. The `zlog_common` provider remains partial and the candidate's normalized runtime still differs. Metadata, complete behavior and hardware still need validation. No module was installed.

The subsequent Kbuild review generated the archived stock module's `vermagic` using its observed build release. Executable sections match the previous candidate. The device reported a different running kernel release in a read-only query. The historical local `same_magic` source skips the release prefix when CRCs are present. Its identity with the running kernel remains unproven. [Metadata audit](../validation/zte-fingerprint-vermagic-review.json).

The [Linux 6.12.23 `same_magic` implementation](https://github.com/gregkh/linux/blob/v6.12.23/kernel/module/version.c#L73-L82) contains the same condition. The [Kbuild documentation](https://docs.kernel.org/kbuild/modules.html) describes external-module preparation and version information. The [audit tool](../tools/audit_zte_fingerprint_vermagic.py) records the source and comparison limits.

## Evidências e reprodução / Evidence and reproduction

[Relatório da candidata / Candidate report](../validation/zte-fingerprint-goodix-source-probe/report.json) · [Manifesto de fontes / Source manifest](../references/coding-br-fp-goodix/manifest.json) · [Teste de abertura / Open test](../tools/test_zte_fingerprint_open_emulation.py)

[Relatório vinculado / Linked report](../validation/zte-fingerprint-goodix-linked-candidate.json) · [Plano dos provedores / Provider plan](../references/nx809j-zte-fingerprint-source-providers/plan.json) · [Reprodutor / Reproducer](../tools/build_zte_fingerprint_linked_review.py)

As análises REA anteriores à revisão de `vermagic` identificam a candidata anterior pelo SHA-256. A auditoria compara as seções executáveis das duas versões. / REA analyses before the `vermagic` revision identify the previous candidate by SHA-256. The audit compares executable sections of both versions.

Para reproduzir a candidata vinculada, use uma pasta de saída nova e a cadeia de compilação configurada para o kernel. / To reproduce the linked candidate, use a new output directory and the configured kernel toolchain.

~~~sh
python3 tools/build_zte_fingerprint_linked_review.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock-dir "$STOCK_DIR" --output "$OUT" --test-python "$TEST_PYTHON"
~~~

~~~sh
export KERNEL_SOURCE KERNEL_OUT STOCK OUT TEST_PYTHON
bash tools/build_zte_fingerprint_source_probe.sh
~~~

Use uma saída nova sem espaços ou parênteses. O script copia a saída do kernel e não carrega o objeto. Requer LLVM Android, pyelftools e Unicorn. / Use a new output path without spaces or parentheses. The script copies the kernel output and never loads the object. Android LLVM, pyelftools and Unicorn are required.
