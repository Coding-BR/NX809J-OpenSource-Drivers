# rmnet_ctl · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](rmnet-ctl-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidata offline com revisão de ABI pendente.** O módulo liga a interface de controle RMNET ao transporte IPA. A fonte pública OnePlus SM8850 foi compilada localmente para ARM64 com o ambiente do kernel 6.12.23.

- Os bytes das 16 funções coincidem com os do original. Os 27 CRCs importados e os seis CRCs exportados coincidem.
- A comparação normalizada verificou funções, relocações, dados nomeados, strings e 16 registros de desenrolamento de pilha. A ordem das funções e o preenchimento de `.bss` diferem.
- Os provedores IPA foram conferidos diretamente no módulo original `ipam`. A atribuição dos símbolos de log IPC a `qcom_ipc_logging` foi inferida pelas dependências. Uma sondagem reproduziu os três CRCs IPC originais.
- Passaram 21 verificações de ciclo de vida em ambiente simulado. Elas não exercitam o hardware ou a concorrência real. A assinatura CMS local foi verificada com o certificado de teste Coding-BR.
- O BTF não foi gerado por falta de `vmlinux`. O prefixo da versão do kernel difere, embora os demais indicadores de vermagic coincidam. A aceitação pelo kernel e o funcionamento físico seguem sem teste. Nenhum módulo foi instalado.

[Fontes](../references/nx809j-rmnet-ctl/SOURCE.md) · [Código](../drivers/rmnet-ctl/) · [Auditoria](../validation/rmnet-ctl-candidate.json) · [Funções](../validation/rmnet-ctl-functions.json) · [Seções](../validation/rmnet-ctl-runtime.json) · [Layout](../validation/rmnet-ctl-layout.json) · [Testes](../validation/rmnet-ctl-host-test.txt) · [Certificado](../certificates/coding-br-rmnet-ctl.pem)

## English

**Offline candidate with ABI review pending.** The module connects RMNET control to the IPA transport. The public OnePlus SM8850 source was built locally for ARM64 using the 6.12.23 kernel environment.

- All 16 function byte sequences match stock. All 27 import CRCs and six export CRCs match.
- Normalized comparison checked functions, relocations, named data, strings and 16 stack unwind records. Function order and `.bss` padding differ.
- The IPA provider was checked directly against stock `ipam`. Ownership of IPC logging symbols by `qcom_ipc_logging` was inferred from dependencies. A type probe reproduced the three stock IPC CRCs.
- 21 simulated lifecycle checks passed. They do not exercise hardware or real concurrency. The local CMS signature was verified with the Coding-BR test certificate.
- BTF was unavailable without `vmlinux`. The kernel release prefix differs while the remaining vermagic flags match. Kernel acceptance and physical operation remain untested. No module was installed.

[Sources](../references/nx809j-rmnet-ctl/SOURCE.md) · [Code](../drivers/rmnet-ctl/) · [Audit](../validation/rmnet-ctl-candidate.json) · [Functions](../validation/rmnet-ctl-functions.json) · [Sections](../validation/rmnet-ctl-runtime.json) · [Layout](../validation/rmnet-ctl-layout.json) · [Tests](../validation/rmnet-ctl-host-test.txt) · [Certificate](../certificates/coding-br-rmnet-ctl.pem)

## Reproduzir / Reproduce

```sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/rmnet_ctl.ko PROVIDER_DIR=/path/stock-modules \
OUT=/tmp/rmnet-ctl-review TEST_PYTHON=python3 bash tools/build_rmnet_ctl.sh
```

Use uma pasta de saída nova sem espaços ou parênteses. O script gera uma candidata sem assinatura e relatórios locais. Requer LLVM, Python, pyelftools e kmod. / Use a new output directory without spaces or parentheses. The script produces an unsigned candidate and local reports. LLVM, Python, pyelftools and kmod are required.

[Sondagem IPC / IPC probe](../validation/ipc-logging-abi-probe.json) · [Fontes / Sources](../references/nx809j-ipc-logging-abi/SOURCE.md).

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-rmnet-ctl-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.


## Comparação adicional de ordem de funções / Additional function-order comparison

A [comparação com referências normalizadas](../validation/rmnet-ctl-mapped-runtime.json)
passou nas seções verificadas. O mapa de dados anônimos foi conferido com os
bytes dos dois módulos. O [relatório de versões](../validation/rmnet-ctl-mapped-versions.json)
registra os CRCs do novo candidato. A compilação usou CRCs do original como
entrada de diagnóstico. A validação independente dos provedores permanece pendente.
Nenhum acesso ao aparelho ocorreu nesta rodada.

The [mapped comparison](../validation/rmnet-ctl-mapped-runtime.json) passed its
checked sections. The anonymous data map was checked against bytes in both
modules. The [version report](../validation/rmnet-ctl-mapped-versions.json) records
the new candidate CRCs. The build used stock CRCs as diagnostic input.
Independent provider validation remains pending. No device access occurred in
this round.

[Duas compilações idênticas / Two identical builds](../validation/rmnet-ctl-mapped-reproducibility.json) usaram mapeamento de caminhos de depuração. / Debug paths were mapped for both builds.

## Auditoria adicional de fontes / Additional source audit

A [auditoria](../validation/rmnet_ctl-source-crc-audit.json) encontrou 23/27
CRCs em objetos de fontes compiladas. Três CRCs adicionais coincidiram em uma
[sondagem de tipos IPA](../validation/rmnet-ipa-type-probe.json). O CRC de
`ipa_rmnet_ctl_xmit` na sondagem foi `0x51425f13` e o original foi
`0xde742c08`. O export do módulo original `ipam` coincide com o consumidor.
A causa da diferença na sondagem permanece sem confirmação. A sondagem contém
funções vazias e nunca deve ser carregada. As [fontes IPA](../references/nx809j-rmnet-ipa-abi/sources.json)
foram conferidas por hash. A compilação da candidata reproduziu
`7cf278fc3726f62bbed1023a2774e946134046736a093a5c35d3797696c5b2be`.
Nenhum acesso ao aparelho ocorreu nesta rodada.

The [audit](../validation/rmnet_ctl-source-crc-audit.json) found 23 source-object
CRC matches and three additional type-probe matches. The `ipa_rmnet_ctl_xmit`
probe produced `0x51425f13` versus stock `0xde742c08`. The stock `ipam`
export matches the consumer. The cause of the probe difference remains
unconfirmed. The probe contains stubs and must never be loaded. The candidate
build reproduced the recorded hash. No device access occurred in this round.

## Reproduzir a auditoria / Reproduce the audit

Use [build_btfm_rmnet_kernel_crcs.sh](../tools/build_btfm_rmnet_kernel_crcs.sh)
com `KERNEL_SOURCE`, `KERNEL_OUT`, `STOCK_DIR` e `OUT` definidos.
Para a [sondagem IPA](../tools/build_rmnet_ipa_abi_probe.sh), defina também
`SYMVERS` e `VENDOR_SOURCE` e escolha uma saída nova. Execute
`python3 tools/audit_btfm_rmnet_source_crcs.py --stock-dir /path/stock --output-dir /path/output`
para reunir as evidências. / The scripts build and compare locally. They do
not load modules.
