# CNSS2 · Revisão offline / Offline review

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](cnss2-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**A comparação normalizada passou. A candidata ainda não foi instalada ou testada no hardware.** O CNSS2 gerencia a plataforma WLAN Qualcomm, incluindo PCI/MHI, QMI, energia e recuperação. O driver Wi-Fi `qca_cld3_peach_v2` depende dele.

| Verificação | Resultado |
|---|---|
| Funções nomeadas | 511/511 na comparação normalizada, 488/511 em bytes brutos |
| CRCs | 372/372 importações e 78/78 exportações |
| Metadados | Nome, licença, dependências, aliases e vermagic coincidem |
| Dados e estruturas | Tabelas MHI, dados alocados, referências, alternativas ARM64, KCFI, desenrolamento e tabelas de exportação comparados |
| Reprodutibilidade | Duas compilações limpas com o mesmo SHA-256 |
| Testes do comparador | Alterações de código e da tabela MHI rejeitadas |

SHA-256 da candidata `953399202da04e511a46018b0f9df3ebbbc3bfb771d98244baf85e27fc1e1b87`. Original `c5d0df2847437956770935f7d30c625d8c503d49e4c5c711ffb71b3a6f9542aa`.

A configuração de satélite MHI reproduziu as tabelas de canais e eventos. A comparação resolve referências locais e diferenças de ordenação, preservando os campos verificados. Foram registradas 26 diferenças de números de linha na tabela BUG e 87 nas etiquetas de alocação. Linhas reconhecidas de diagnósticos de assert, temporizador e fortify também são normalizadas. O original contém `built_with=DDK`. O BTF foi omitido pela ausência de vmlinux. A candidata permanece sem assinatura.

A sondagem ADB com root foi somente leitura. O aparelho NX809J, userdebug, estava no slot A com kernel 6.12.23. `cnss2` estava carregado e era utilizado por `qca_cld3_peach_v2`; `wlan0` estava ativo com portadora. O módulo carregado não expôs version ou srcversion. A coleta não identifica a candidata como o módulo em execução. Não houve gravação, carregamento ou remoção.

Os 14 provedores fornecidos ao Kbuild foram conferidos contra os CRCs da tabela de diagnóstico. Isso não comprova a identidade dos provedores em execução. Aceitação pelo kernel, firmware, DMA, interrupções, suspensão, recuperação e funcionamento real do Wi-Fi permanecem pendentes. Um teste físico exige autorização específica e um plano de recuperação, pois o Wi-Fi depende de CNSS2.

## English

**Normalized comparison passed. The candidate has not been installed or tested on hardware.** CNSS2 manages the Qualcomm WLAN platform, including PCI/MHI, QMI, power and recovery. The `qca_cld3_peach_v2` Wi-Fi driver depends on it.

All 511 named functions match after normalization, and 488 match in raw bytes. All 372 import and 78 export CRCs match. Name, license, dependencies, aliases and vermagic match. The comparison covers MHI tables, allocated data, references, ARM64 alternatives, KCFI, unwind and export tables. Two clean builds produced the same SHA-256 above. Code and MHI data mutations were rejected.

MHI satellite configuration reproduced the channel and event tables. Local references and ordering are resolved. The report records 26 BUG-table and 87 allocation-tag source-line differences. Recognized assertion, timer and fortify diagnostic lines are also normalized. The stock module has `built_with=DDK`. BTF was omitted without vmlinux. The candidate is unsigned.

Read-only root ADB access observed the NX809J userdebug device on slot A with kernel 6.12.23. `cnss2` was loaded and held by `qca_cld3_peach_v2`; `wlan0` was up with carrier. The loaded module exposed no version or srcversion. The snapshot does not identify the candidate as running. No device writes, loading or removal occurred.

The 14 Kbuild providers were checked against diagnostic CRCs. Their runtime identities remain unverified. Kernel acceptance, firmware, DMA, interrupts, suspend, recovery and physical Wi-Fi remain pending. A physical test needs specific authorization and a recovery plan because Wi-Fi depends on CNSS2.

## Evidências e reprodução / Evidence and reproduction

[Fontes / Sources](../references/oneplus-sm8850-cnss2/SOURCE.md) · [Código / Code](../drivers/cnss2/) · [Resumo / Summary](../validation/cnss2-candidate.json) · [Funções / Functions](../validation/cnss2-functions.json) · [CRCs](../validation/cnss2-versions.json) · [Runtime](../validation/cnss2-runtime.json) · [Metadados / Metadata](../validation/cnss2-metadata.json) · [Bytes brutos / Raw bytes](../validation/cnss2-raw-functions.json) · [Testes do comparador / Comparator tests](../validation/cnss2-comparator-tests.json) · [Reprodução / Reproducibility](../validation/cnss2-reproducibility.json) · [Aparelho / Device](../validation/cnss2-device-readonly.json)

Defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER_DIR` e `OUT` e execute [build_cnss2_review.sh](../tools/build_cnss2_review.sh). Use LLVM Android no PATH, Python com pyelftools e uma pasta OUT nova. PROVIDER_DIR deve conter os 14 módulos indicados no script. TEST_PYTHON permite selecionar o Python. O script compila e compara localmente sem acessar o aparelho. / Set these variables, use Android LLVM on PATH and Python with pyelftools, and choose a new OUT directory. PROVIDER_DIR must contain the 14 modules listed in the script. TEST_PYTHON selects Python. The script builds and compares locally without device access.

## Candidato assinado / Signed candidate

[Avaliação assinada / Signed assessment](../validation/cnss2-candidate.json) · [Comparação normalizada / Normalized comparison](../validation/cnss2-signed-runtime.json) · [Certificado / Certificate](../certificates/coding-br-cnss2-trial.pem).
