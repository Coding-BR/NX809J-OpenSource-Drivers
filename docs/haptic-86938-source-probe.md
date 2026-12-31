# Haptic AW86938 · pesquisa de fonte / source probe

## Português

A base pública AWINIC da revisão [atomx-sm8350](https://github.com/atomx-sm8350/android_driver_awinic_vibrator/tree/1ed2f4e518aa38809c95918ab9223505177729ee/hv_haptics) contém suporte ao identificador AW86938. Os quatro arquivos usados estão em [fontes](../references/nx809j-haptic-86938-source-probe/sources.json), com URL, revisão e hashes. A cópia local converte apenas finais de linha CRLF para LF.

A compilação exploratória adaptou a inclusão de pinctrl e a assinatura de `aw_i2c_probe` à API I²C do kernel 6.12. Foi gerado um objeto ARM64 com a família AW8693X habilitada. A comparação encontrou 5 funções brutas coincidentes entre 160 funções do original e 153 do objeto candidato. O objeto ainda apresenta diferenças nas importações. Não foi produzido um módulo com CRCs validados.

O original contém recursos adicionais, incluindo funções Richtap. A fonte exploratória precisa de revisão substancial. Uma [segunda fonte SM8850](../references/nx809j-haptic-86938-source-probe/alternative-sources.json) foi examinada. A tentativa de compilar essa base sem adaptações adicionais parou em referências e tipos específicos do fornecedor. As duas bases permanecem pistas de pesquisa.

Nenhum módulo foi instalado ou carregado. O [relatório](../validation/haptic-86938-source-probe/report.json) e as [comparações](../validation/haptic-86938-source-probe/functions.json) registram o alcance da tentativa.

### Reproduzir

Com o compilador Android build 12833971 no PATH, as fontes e a saída preparada do kernel, o módulo original verificado e o Python de testes disponíveis, use uma pasta de saída nova.

```bash
"$TEST_PYTHON" tools/probe_haptic_86938_source.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$STOCK_DIR/haptic_86938.ko" --test-python "$TEST_PYTHON" \
  --output "$NEW_OUTPUT"
```

O script copia a saída do kernel para a pasta de trabalho e compila apenas o objeto de diagnóstico.

## English

The pinned public AWINIC source supports the AW86938 chip. The probe adapted a pinctrl include and the I²C probe signature to kernel 6.12, then built an ARM64 object. Five raw function bodies matched among 160 stock functions and 153 candidate functions. Import names still differ. No module with verified CRCs was produced.

The stock module contains additional features, including Richtap functions. A second SM8850 source was examined. Its unadapted build encountered vendor-specific references and type differences. Both sources remain research leads. No device installation or loading occurred. The linked report and command record the scope of the probe.

## Segunda base Awinic OnePlus / Second Awinic OnePlus base

A [fonte OnePlus fixada](../references/nx809j-haptic-86938-oneplus-probe/sources.json) inclui identificação explícita do AW86938S e código condicionado por AAC_RICHTAP. O objeto foi compilado com a configuração Oplus da fonte. Para comparar os símbolos, a grafia `aw8693xs` foi mapeada para `aw8693x`. A mudança de nome não estabelece equivalência dos circuitos.

A comparação encontrou 71 nomes compartilhados, 15 corpos brutos coincidentes com destinos externos coincidentes e 15 após normalização. O original tem 160 funções e o objeto tem 310, pois inclui outras famílias de chips. Os 11 nomes `richtap_*` do original continuam sem correspondência direta. Há 19 importações exclusivas do original e 18 da candidata. As integrações Oplus e a organização do código ainda exigem adaptação. O resultado é uma pesquisa de objeto, sem módulo com CRCs validados ou teste físico.

[Relatório](../validation/haptic-86938-oneplus-probe/report.json) · [Funções](../validation/haptic-86938-oneplus-probe/functions.json). Os arquivos são obtidos pelas URLs fixadas e verificados por SHA-256. Os cabeçalhos sem licença explícita são identificados como NOASSERTION e não foram redistribuídos no repositório.

The pinned OnePlus source explicitly identifies AW86938S and includes code gated by AAC_RICHTAP. The object uses the source's Oplus configuration. For comparison, `aw8693xs` symbols were mapped to `aw8693x`. There are 71 shared names and 15 raw matches with matching external call targets. The object contains 310 functions across several chips, while stock has 160. The 11 stock `richtap_*` names remain unmatched. The object has 18 additional and 19 missing import names. Module CRCs and runtime behavior remain unverified.

### Reproduzir / Reproduce

Use o Clang Android 12833971 no PATH, uma saída nova e Python com pyelftools. `--download` busca somente arquivos ausentes nas URLs fixadas. Sem essa opção, o cache de fontes deve estar preenchido. / Use Android Clang 12833971 on PATH, a new output directory and Python with pyelftools. The optional download fetches missing pinned sources.

~~~sh
python3 tools/probe_haptic_86938_oneplus.py \
  --kernel-source /path/kernel-source --kernel-out /path/prepared-kernel-out \
  --stock /path/originals/haptic_86938.ko --test-python /path/venv/bin/python3 \
  --source-cache /path/source-cache --download --output /path/new-output
~~~

### Diferenças de layout / Layout differences

A comparação de instruções ARM64 identificou duas funções de mesmo tamanho em que as instruções coincidem, exceto pelo deslocamento de acesso a memória a partir do primeiro argumento. As contagens de chamadas externas também coincidem. Em `aw8693x_auto_bst_enable`, o original usa 0x18 e a candidata usa 0x0c, correspondente a `auto_boost` no layout compilado. Em `aw8693x_set_ram_addr`, o original usa 0x458 e a candidata 0x478, dentro de `ram.base_addr`. A identificação dos campos no original permanece uma hipótese. É necessário conferir a origem dos registradores, referências de dados e outras funções antes de alterar o layout.

[Auditoria de layout](../validation/haptic-86938-oneplus-probe/layout.json) · [Ferramenta](../tools/audit_haptic_86938_layout.py). A ferramenta requer `pahole`, pyelftools e o objeto `aw8693xs.o` da compilação.

Two equal-size functions differ only in first-argument-based memory offsets under this narrow instruction comparison. External call counts match. The candidate DWARF identifies `auto_boost` at 0x0c and `ram.base_addr` at 0x478. The stock accesses use 0x18 and 0x458 respectively. Stock field identities remain hypotheses pending register and data-reference review.

### Simulação I²C / I²C simulation

A simulação ARM64 isolou três funções e substituiu as escritas I²C por registros de teste. Com cinco entradas por função, `aw8693x_auto_bst_enable` e `aw8693x_set_ram_addr` produziram as mesmas operações nas cinco entradas, usando os deslocamentos de campo inferidos. `aw8693x_vbat_mode_config` divergiu nas cinco. A diferença inclui o endereço de registrador 0x4c no original e 0x4d na candidata. A base OnePlus exige revisão dos registradores antes de ser aplicada ao AW86938 do aparelho.

[Resultados](../validation/haptic-86938-oneplus-probe/i2c-emulation.json) · [Simulador](../tools/test_haptic_86938_i2c_emulation.py). O teste usa operações simuladas, sem comunicação com o smartphone. Os deslocamentos são hipóteses e o teste não cobre o driver completo.

The isolated ARM64 simulation recorded mocked I²C writes. Auto boost and RAM address setup matched for five inputs each under the inferred layouts. Battery mode differed in all five cases, including register 0x4c in stock and 0x4d in the candidate. Register definitions need review for the device's chip. This simulation does not validate physical hardware or the full driver.

~~~sh
python3 tools/test_haptic_86938_i2c_emulation.py \
  --stock /path/originals/haptic_86938.ko --candidate /path/output/src/aw_haptic/haptic_86938.o \
  --layout /path/layout.json --output /path/i2c-emulation.json
~~~

O simulador requer Unicorn e pyelftools. Gere `layout.json` com a auditoria anterior para o mesmo objeto candidato. / Generate the layout evidence for the same candidate object.


## Operações AW8693X adaptadas · revisão offline

A [etapa intermediária VBAT](../validation/haptic-86938-nx809j-vbat/report.json)
corrigiu o endereço e a máscara do registrador de bateria. O objeto passou de
15 para 16 corpos brutos coincidentes e os [15 casos I²C](../validation/haptic-86938-nx809j-vbat/i2c-emulation.json)
passaram. A variante seguinte incorpora essa correção.

A variante `--nx809j-chip-ops` adapta 13 operações da fonte Awinic fixada para a base OnePlus. O código revisado está em [aw8693xs.c](../drivers/haptic_86938_review/aw8693xs.c) e [registros](../drivers/haptic_86938_review/nx809j_aw8693x_regs.h). A [proveniência](../references/nx809j-haptic-86938-chip-ops/sources.json) identifica entradas, licenças e hashes. A compilação usa os demais arquivos do [manifesto OnePlus](../references/nx809j-haptic-86938-oneplus-probe/sources.json).

A adaptação usa os registros AW8693X com nomes próprios, inclui o modo PWM de 8 kHz observado no original e remove um registro de log adicional da configuração de boost. O código de integração OnePlus e outras famílias de chips permanecem na base. O objeto ARM64 apresentou 17 corpos brutos coincidentes com chamadas externas correspondentes, entre 160 funções do original e 310 da candidata. Restam 19 nomes de importação exclusivos do original e 18 da candidata.

A [simulação de operações](../validation/haptic-86938-nx809j-chip-ops/chip-ops-emulation.json) passou em 598/598 cenários de 14 funções isoladas. PWM e tensão de boost receberam todos os 256 valores de um byte. As demais funções receberam entradas selecionadas, com leituras I²C sintéticas e serviços de tempo simulados. A [simulação complementar](../validation/haptic-86938-nx809j-chip-ops/i2c-emulation.json) passou em 15/15 casos de boost automático, VBAT e endereço de RAM. O layout dos campos do original continua inferido. Os testes não cobrem erros de barramento, concorrência, inicialização completa ou hardware.

[Relatório](../validation/haptic-86938-nx809j-chip-ops/report.json) · [Funções](../validation/haptic-86938-nx809j-chip-ops/functions.json) · [Layout](../validation/haptic-86938-nx809j-chip-ops/layout.json) · [Simulador](../tools/test_haptic_86938_chip_ops.py).

A [tentativa estrita de montagem](../validation/haptic-86938-nx809j-chip-ops/modpost.json) falhou no modpost. O ambiente usado não contém o `Module.symvers` do kernel. Dos 84 símbolos indefinidos do objeto, 77 não constavam no arquivo de provedores fornecido. Esse número inclui símbolos comuns do kernel e não representa 77 dependências específicas do aparelho.

O [mapa de importações](../validation/haptic-86938-nx809j-chip-ops/import-map.json) associa os 18 nomes exclusivos da candidata às referências diretas no ELF. Por exemplo, a integração de registro usa `common_haptic_data_alloc`, `register_common_haptic_device` e `rst_mutex` em `awinic_i2c_probe`. A análise não rastreia chamadas indiretas. Desligar globalmente a opção OnePlus [falhou na compilação](../validation/haptic-86938-nx809j-chip-ops/framework-neutral-attempt.json), com diferenças de tipos, nomes e funções.

O módulo completo permanece sem validação de CRCs ou comportamento no aparelho. A próxima etapa é separar a integração específica do fornecedor, revisar ciclo de vida e funções Richtap, obter provedores verificáveis e comparar o módulo resultante. Nenhuma alteração foi feita no smartphone.

### Reproduzir a variante

Use o ambiente descrito na seção OnePlus e uma pasta de saída nova.

~~~sh
python3 tools/probe_haptic_86938_oneplus.py \
  --kernel-source /path/kernel-source --kernel-out /path/prepared-kernel-out \
  --stock /path/originals/haptic_86938.ko --test-python /path/venv/bin/python3 \
  --source-cache /path/source-cache --download --nx809j-chip-ops \
  --output /path/new-output
/path/venv/bin/python3 tools/test_haptic_86938_chip_ops.py \
  --stock /path/originals/haptic_86938.ko \
  --candidate /path/new-output/src/aw_haptic/haptic_86938.o \
  --output /path/chip-ops-emulation.json
~~~

## Selected AW8693X operations · offline review

The chip-operations variant ports 13 operations from the pinned Awinic source into the OnePlus base. The ARM64 object has 17 matching raw bodies with matching external call targets. Fourteen isolated operations passed 598 simulated cases, including every byte value for PWM and boost voltage. The separate three-function simulation passed 15 cases. The original field layout remains inferred, and bus errors, concurrency, full initialization and hardware remain untested. The strict module build failed at modpost with the available symbol inputs. The kernel Module.symvers was absent. A direct relocation map identifies the candidate-only imports, and disabling the OnePlus option globally caused compilation errors. The complete module and its CRCs remain unverified. No device changes were made.

## Limpeza RichTap · revisão R5 offline

O original chama `richtap_clean_buf` no caminho de ioctl observado em
`richtap_file_unlocked_ioctl`. A função zera 1.000 bytes de dados em cada um
dos 16 buffers ligados e marca o estado como 0xff. A base OnePlus anterior
marcava o estado sem zerar os dados. A [implementação revisada](../drivers/haptic_86938_review/nx809j_richtap_clean_buf.h)
foi adicionada à variante de compilação por `--nx809j-richtap-clean`.
Na base OnePlus, a chamada fica em `aw_stream_mode`. A equivalência do
caminho de ioctl e da sincronização ainda precisa ser investigada.

Os [12 cenários ARM64](../validation/haptic-86938-nx809j-richtap-clean/buffer-emulation.json)
compararam os bytes finais e a sequência de 16 chamadas a memset em listas
com ordem e conteúdo variados. Os deslocamentos da cabeça da lista são
0x610 no original e 0x588 na candidata. O segundo foi identificado pelo
DWARF da estrutura compilada. O teste usa memória válida e serviços simulados.

Duas compilações produziram a mesma seção de código
[conforme o registro](../validation/haptic-86938-nx809j-richtap-clean/reproducibility.json).
O [relatório](../validation/haptic-86938-nx809j-richtap-clean/report.json)
registra 72 nomes compartilhados e 17 corpos brutos coincidentes com
destinos externos correspondentes. A regressão das operações de chip passou em [598 casos](../validation/haptic-86938-nx809j-richtap-clean/chip-ops-regression.json). O módulo completo continua parcial, com
integração Oplus e CRCs pendentes. Nenhum módulo foi instalado.

Também foram examinados arquivos das bases LineageOS Xiaomi SM8250,
OnePlus SM8250 e OnePlus SM8350. O [registro de pesquisa](../references/nx809j-haptic-86938-chip-ops/reviewed-sources.json)
contém as URLs, revisões e hashes. Esses arquivos serviram apenas para
consulta e não forneceram o código da nova função. As bases examinadas não
contêm a função com o nome pesquisado.

### Reproduzir

Acrescente `--nx809j-richtap-clean` ao comando da variante
`--nx809j-chip-ops`. Para testar o objeto resultante, use Python com
pyelftools e Unicorn.

```sh
python3 tools/probe_haptic_86938_oneplus.py \
  --kernel-source /path/kernel-source --kernel-out /path/kernel-out \
  --stock /path/originals/haptic_86938.ko --test-python /path/venv/bin/python3 \
  --source-cache /path/source-cache --download --nx809j-chip-ops \
  --nx809j-richtap-clean --output /path/new-output
/path/venv/bin/python3 tools/test_haptic_86938_richtap_clean.py \
  --stock /path/originals/haptic_86938.ko \
  --candidate /path/new-output/src/aw_haptic/haptic_86938.o \
  --candidate-offset 0x588 --output /path/buffer-emulation.json
```

## RichTap cleanup · R5 offline review

The stock function clears 1,000 payload bytes and sets status 0xff for
each of 16 linked buffers. The prior OnePlus base only set status. Twelve
ARM64 simulations matched the resulting buffers and memset calls. Two
builds produced identical code sections. The candidate invokes the helper
from `aw_stream_mode`, while the stock caller is an ioctl path. Call-site
semantics, synchronization, vendor integration, module CRCs and hardware
behavior remain unverified. No device installation took place. The
[reviewed sources](../references/nx809j-haptic-86938-chip-ops/reviewed-sources.json)
were consulted only.

## Callbacks de arquivo RichTap · R6 offline

Foram reconstruídos `richtap_file_open`, `richtap_file_release`,
`richtap_read` e `richtap_write` em
[callbacks](../drivers/haptic_86938_review/nx809j_richtap_file_ops.h).
A abertura solicita uma referência ao módulo e associa o contexto ao arquivo.
O fechamento libera a referência. A leitura retorna zero e a escrita retorna
a contagem recebida, como no binário original examinado.

Os [14 casos ARM64](../validation/haptic-86938-nx809j-richtap-file-ops/file-ops-emulation.json)
compararam retorno, dados privados e chamadas simuladas de referência.
O [objeto R6](../validation/haptic-86938-nx809j-richtap-file-ops/report.json)
apresentou 76 nomes compartilhados e 21 corpos brutos coincidentes com
destinos externos correspondentes. Os callbacks foram compilados como
funções isoladas. Ainda faltam a integração e o registro do dispositivo,
incluindo os caminhos de mmap e ioctl. Não houve instalação.

Para reproduzir, acrescente `--nx809j-richtap-file-ops` ao comando R5 e execute

```sh
/path/venv/bin/python3 tools/test_haptic_86938_richtap_file_ops.py \
  --stock /path/originals/haptic_86938.ko \
  --candidate /path/new-output/src/aw_haptic/haptic_86938.o \
  --output /path/file-ops-emulation.json
```

## RichTap file callbacks · R6 offline

Four callbacks were reconstructed and checked in 14 ARM64 simulations with
mocked module reference services. The object has 21 matching raw bodies with
matching external targets. The callbacks are compiled for comparison and
remain unregistered. The mmap and ioctl paths, integration and module CRCs
remain pending. No device installation took place.

## Mapeamento RichTap · R7 offline

A [candidata mmap](../drivers/haptic_86938_review/nx809j_richtap_mmap.h)
confere a proteção da página, o tamanho de quatro páginas e solicita o
mapeamento dos buffers alocados pelo driver. A alocação candidata agora
zera as páginas desde o início. Os ponteiros inválidos recebem erro explícito
na candidata. O callback continua sem registro no dispositivo.

Os [72 cenários](../validation/haptic-86938-nx809j-richtap-mmap/mmap-emulation.json)
compararam retornos e argumentos de serviços simulados. A emulação aplicou
a alternativa de CPU `ALWAYS_SYSTEM` que substitui a instrução de desvio
por NOP. As demais alternativas presentes nesse trecho foram verificadas
como equivalentes a NOP ou desvio para a próxima instrução. A comparação
usa ponteiros válidos e não cria mapeamentos reais.

O [relatório R7](../validation/haptic-86938-nx809j-richtap-mmap/report.json)
registra 77 nomes compartilhados e 21 corpos brutos coincidentes.
[Duas compilações](../validation/haptic-86938-nx809j-richtap-mmap/reproducibility.json)
produziram a mesma seção de código. Registro, ioctl, integração Oplus,
CRCs e funcionamento físico permanecem pendentes. Nenhuma instalação ocorreu.

Para reproduzir, acrescente `--nx809j-richtap-mmap` às opções R6 e execute

```sh
/path/venv/bin/python3 tools/test_haptic_86938_richtap_mmap.py \
  --stock /path/originals/haptic_86938.ko \
  --candidate /path/new-output/src/aw_haptic/haptic_86938.o \
  --candidate-buf-offset 0x588 --candidate-dev-offset 0x2c0 \
  --output /path/mmap-emulation.json
```

## RichTap mapping · R7 offline

The mmap callback checks page protection and the four-page size before
requesting a mapping of the driver allocation. The candidate now zeroes the
backing pages on allocation. Invalid pointers return an explicit error.
Seventy-two simulated cases matched stock results and service arguments.
The stock CPU alternative was modeled as described above. Two builds had
identical code sections. Registration, ioctl, vendor integration, CRCs and
physical behavior remain unverified. No installation took place.

## Trabalhador de parada RichTap · R9 offline

A [rotina candidata](../drivers/haptic_86938_review/nx809j_richtap_stop_work.h)
usa um item de trabalho separado. Sob o mutex, solicita limpeza da interrupção
e parada do chip. Após liberar o mutex, desativa a interrupção de FIFO e
limpa o indicador de modo RTP. A identificação do indicador no original é
inferida pelo uso do campo de 32 bits em 0x6bc. Na candidata ele é booleano.

A primeira tentativa escreveu no campo `state`. A comparação ARM64 revelou
a divergência. A revisão R9 corrigiu o campo e passou nos dois estados
válidos do indicador. O [layout candidato](../validation/haptic-86938-nx809j-richtap-stop/candidate-layout.json)
foi obtido por DWARF. O teste simula mutex e callbacks do chip. A rotina
é inicializada, mas ainda não é agendada pelo caminho de ioctl reconstruído.

O [relatório R9](../validation/haptic-86938-nx809j-richtap-stop/report.json)
continua parcial. Registro, ioctl, integração do fornecedor, CRCs e
funcionamento físico permanecem pendentes. Sem instalação.

O [registro de busca em árvores públicas](../references/nx809j-haptic-86938-chip-ops/public-tree-search.json)
inclui os repositórios consultados e indica árvores truncadas. A busca
filtrou nomes de arquivos e não forneceu código para a candidata. Árvores
truncadas não permitem concluir ausência de uma implementação.

Para reproduzir, acrescente `--nx809j-richtap-stop` às opções R7 e execute

```sh
/path/venv/bin/python3 tools/test_haptic_86938_richtap_stop.py \
  --stock /path/originals/haptic_86938.ko \
  --candidate /path/new-output/src/aw_haptic/haptic_86938.o \
  --candidate-layout validation/haptic-86938-nx809j-richtap-stop/candidate-layout.json \
  --output /path/stop-emulation.json
```

## RichTap stop worker · R9 offline

The worker uses a separate work item. It clears the interrupt and stops
the chip under the mutex, then disables the FIFO interrupt and clears the
RTP mode flag. The stock flag identity is inferred from the use of the
32-bit field at 0x6bc. The candidate uses a boolean. An earlier attempt
wrote to the wrong field and failed emulation. The corrected version
matched both valid flag states with mocked services. Scheduling and
integration remain pending. No device installation occurred.

## Início RTP RichTap · R11 offline

A [sequência candidata](../drivers/haptic_86938_review/nx809j_richtap_rtp_start.h)
solicita o modo RTP e o início da reprodução, aguarda o estado 0x08 em até
200 consultas e solicita a parada em caso de esgotamento. O teste detectou
uma espera adicional na primeira tentativa de timeout. A revisão R11
removeu essa espera do caminho de falha.

Os [21 cenários simulados](../validation/haptic-86938-nx809j-richtap-rtp-start/rtp-start-emulation.json)
comparam chamadas, ordem, esperas e retorno. A comparação normaliza o valor
do modo RTP, que é 2 no original e 3 na enumeração da base candidata.
As mensagens foram comparadas por categoria. A redação do log candidato
difere do original. A duração real e o comportamento do chip seguem sem teste.

[Regressões](../validation/haptic-86938-nx809j-richtap-rtp-start/regression-summary.json)
e [duas compilações](../validation/haptic-86938-nx809j-richtap-rtp-start/reproducibility.json)
passaram. O [objeto R11](../validation/haptic-86938-nx809j-richtap-rtp-start/report.json)
tem 79 nomes compartilhados e 21 corpos brutos coincidentes. A sequência
está compilada para comparação e ainda não foi ligada ao ioctl. O módulo
completo e seus CRCs continuam pendentes. Sem instalação.

Para reproduzir, acrescente `--nx809j-richtap-rtp-start` às opções R9 e execute

```sh
/path/venv/bin/python3 tools/test_haptic_86938_richtap_rtp_start.py \
  --stock /path/originals/haptic_86938.ko \
  --candidate /path/new-output/src/aw_haptic/haptic_86938.o \
  --output /path/rtp-start-emulation.json
```

## RichTap RTP start · R11 offline

The start sequence passed 21 simulated scenarios covering readiness and
timeout. A first attempt had an extra sleep on timeout; the corrected
revision matches the service sequence. RTP enum values and log categories
are normalized for comparison. Candidate log wording differs. Two code
sections matched and prior simulated regressions passed. Ioctl integration,
full module CRCs and physical behavior remain unverified. No installation
took place.

## Cópia FIFO RichTap · R12 offline

A [rotina candidata](../drivers/haptic_86938_review/nx809j_richtap_fifo.h)
copia dados dos buffers ligados para a área RTP, avança o cursor ao consumir
um buffer e solicita a escrita no chip. O cursor é inicializado na criação
dos buffers. A candidata confere os limites de comprimento e deslocamento
antes de copiar. Entradas inválidas podem encerrar a cópia mais cedo.

Os [30 cenários ARM64](../validation/haptic-86938-nx809j-richtap-fifo/fifo-emulation.json)
compararam dados, cursor, alterações nos buffers e sequência de serviços.
Incluem buffers parciais, completos, finalizados e publicação simulada durante
a espera. O [layout candidato](../validation/haptic-86938-nx809j-richtap-fifo/candidate-layout.json)
vem do DWARF. Os campos do original foram inferidos pela análise do binário.

O [objeto R12](../validation/haptic-86938-nx809j-richtap-fifo/report.json)
tem 80 nomes compartilhados e 21 corpos brutos coincidentes. As
[regressões](../validation/haptic-86938-nx809j-richtap-fifo/regression-summary.json)
passaram e [duas compilações](../validation/haptic-86938-nx809j-richtap-fifo/reproducibility.json)
produziram a mesma seção de código. O fluxo de reprodução e o ioctl ainda
precisam chamar as rotinas adaptadas. CRCs e hardware continuam sem validação.
Sem instalação.

Para reproduzir, acrescente `--nx809j-richtap-fifo` às opções R11 e execute

```sh
/path/venv/bin/python3 tools/test_haptic_86938_richtap_fifo.py \
  --stock /path/originals/haptic_86938.ko \
  --candidate /path/new-output/src/aw_haptic/haptic_86938.o \
  --candidate-layout validation/haptic-86938-nx809j-richtap-fifo/candidate-layout.json \
  --output /path/fifo-emulation.json
```

## RichTap FIFO copying · R12 offline

The candidate copies linked buffer data into the RTP area, advances the
cursor and requests a chip write. It checks lengths and offsets before
copying. Thirty simulated cases matched for valid buffers, including
simulated publication during waits. Earlier regression checks passed and
two builds had identical code sections. Playback and ioctl integration,
module CRCs and hardware remain unverified. No installation took place.

## Reprodução RichTap · R16 offline

O [trabalhador candidato](../drivers/haptic_86938_review/nx809j_richtap_rtp_work.h)
preenche a área RTP a partir dos buffers ligados, inicia a reprodução e
consulta o espaço do FIFO antes de solicitar mais dados. A saída consulta o
estado do chip e ajusta os callbacks na ordem observada no original. O
significado de alguns campos do original foi inferido pelo uso no binário.
O candidato também limita comprimentos e ponteiros antes de copiar.

Os [73 cenários ARM64](../validation/haptic-86938-nx809j-richtap-rtp-work/rtp-work-emulation.json)
compararam chamadas, dados, cursores e estado final com serviços simulados.
Incluem falha de início, reprodução interrompida, buffers parciais e
publicação durante a espera. A primeira versão divergiu na ordem dos
callbacks e na consulta inicial ao FIFO. A revisão R16 corrigiu essas
diferenças.

O [objeto R16](../validation/haptic-86938-nx809j-richtap-rtp-work/report.json)
mantém 81 nomes de funções compartilhados e 21 corpos brutos coincidentes.
As [regressões](../validation/haptic-86938-nx809j-richtap-rtp-work/regression-summary.json)
passaram e [duas compilações](../validation/haptic-86938-nx809j-richtap-rtp-work/reproducibility.json)
produziram a mesma seção de código. O trabalhador está compilado para
comparação, sem agendamento pelo caminho de ioctl. Integração completa,
concorrência, CRCs do módulo e comportamento físico seguem pendentes.
Nenhuma instalação foi feita.

Para reproduzir, acrescente `--nx809j-richtap-rtp-work` às opções R12 e execute

```sh
/path/venv/bin/python3 tools/test_haptic_86938_richtap_rtp_work.py \
  --stock /path/originals/haptic_86938.ko \
  --candidate /path/new-output/src/aw_haptic/haptic_86938.o \
  --candidate-layout validation/haptic-86938-nx809j-richtap-rtp-work/candidate-layout.json \
  --output /path/rtp-work-emulation.json
```

## RichTap playback · R16 offline

The candidate pre-fills the RTP area from linked buffers, starts playback,
checks FIFO space and requests more data. Cleanup callbacks follow the
observed stock order. Some stock field meanings are inferred. The candidate
also checks lengths and pointers before copying.

Seventy-three ARM64 scenarios matched with simulated services. Earlier
callback ordering and FIFO checks were corrected. Prior regressions passed
and two builds had identical code sections. The worker is compiled for
comparison and is still unscheduled by ioctl. Full integration, concurrency,
module CRCs and physical behavior remain unverified. No installation
took place.

## Comandos RichTap selecionados · R19 offline

O [candidato parcial](../drivers/haptic_86938_review/nx809j_richtap_simple_ioctl.h)
implementa a consulta do tipo de atuador `0x5203`, o ajuste de ganho
`0x5205` com limite de 128, e os retornos observados para `0x5206` e
`0x5213`. A consulta usa `copy_to_user` e retorna `-EFAULT` quando a
cópia falha. O ajuste chama o callback de ganho. O comando `0x520a`
também executa ações de reprodução e permanece por implementar.

Os [12 casos simulados](../validation/haptic-86938-nx809j-richtap-simple-ioctl/ioctl-emulation.json)
compararam retorno, bytes copiados e chamadas de ganho com o binário original.
Os testes incluem falha de cópia, ponteiro nulo e valores de ganho acima do
limite. A cópia para o usuário e os logs foram simulados. O candidato ainda
não está registrado no ioctl e os demais comandos seguem pendentes.

O [objeto R19](../validation/haptic-86938-nx809j-richtap-simple-ioctl/report.json)
foi compilado duas vezes. As [regressões](../validation/haptic-86938-nx809j-richtap-simple-ioctl/regression-summary.json)
e a [comparação de código](../validation/haptic-86938-nx809j-richtap-simple-ioctl/reproducibility.json)
registram o escopo verificado. CRCs do módulo completo, concorrência e
hardware seguem sem validação. Sem instalação.

As referências são o binário original identificado pelo SHA-256 no relatório,
a [base pública fixada](../references/nx809j-haptic-86938-oneplus-probe/sources.json),
a [documentação Linux de acesso à memória de usuário](https://docs.kernel.org/kernel-hacking/hacking.html)
e a [documentação de ioctl](https://docs.kernel.org/driver-api/ioctl.html).
A busca por nomes no grep.app recebeu HTTP 429 e não forneceu código.

Para reproduzir, acrescente `--nx809j-richtap-simple-ioctl` às opções R16
e execute

```sh
/path/venv/bin/python3 tools/test_haptic_86938_richtap_simple_ioctl.py \
  --stock /path/originals/haptic_86938.ko \
  --candidate /path/new-output/src/aw_haptic/haptic_86938.o \
  --output /path/ioctl-emulation.json
```

## Selected RichTap commands · R19 offline

The partial candidate handles actuator type query `0x5203`, gain setting
`0x5205` capped at 128, and the observed returns for `0x5206` and `0x5213`.
Twelve simulated cases matched return values, copied bytes and gain calls.
The stream command `0x520a` also performs playback actions and remains
unimplemented. The subset is unregistered. Full integration, module CRCs,
concurrency and hardware remain unverified. No installation took place.

## Enfileiramento de parada RichTap · R20 offline

O comando `0x5212` do original enfileira o trabalhador de parada e ignora
o retorno da fila. O [candidato](../drivers/haptic_86938_review/nx809j_richtap_simple_ioctl.h)
usa a fila do dispositivo e o trabalhador separado. Se a fila estiver ausente,
retorna `-ENODEV` antes de tentar enfileirar. Essa proteção é uma diferença
deliberada.

A análise do original encontrou a alocação de uma fila ordenada em
`aw_i2c_probe`, chamada `aw_haptic_vibrator_work_queue`. A base candidata
ainda não inicializa essa fila. A criação, o tratamento de falhas e a
destruição precisam ser integrados ao ciclo de vida do dispositivo antes de
registrar o ioctl. A [documentação Linux de filas de trabalho](https://docs.kernel.org/core-api/workqueue.html)
foi consultada junto ao código da árvore de compilação.

Os [14 casos de ioctl](../validation/haptic-86938-nx809j-richtap-queue-stop/ioctl-emulation.json)
incluem dois retornos simulados de enfileiramento e o teste da proteção de fila
ausente. As [regressões](../validation/haptic-86938-nx809j-richtap-queue-stop/regression-summary.json)
e [duas compilações](../validation/haptic-86938-nx809j-richtap-queue-stop/reproducibility.json)
passaram. O objeto R20 continua parcial e sem registro do ioctl. CRCs,
concorrência e hardware seguem pendentes. Sem instalação.

## RichTap stop queue · R20 offline

Command `0x5212` queues the separate stop worker and ignores the queue return
value. The candidate returns `-ENODEV` when the queue is missing. The stock
probe allocates an ordered queue. Candidate queue creation, failure handling
and destruction still need lifecycle integration. Fourteen simulated ioctl
cases and prior regressions passed. Two code sections matched. The ioctl is
unregistered and hardware remains unverified. No installation took place.

## Consulta F0 RichTap · R21 offline

O comando `0x5211` copia quatro bytes para o usuário. O campo do original
é identificado como F0 pelo uso em `aw8693x_get_f0`. A
[rotina candidata](../drivers/haptic_86938_review/nx809j_richtap_simple_ioctl.h)
copia o valor armazenado e retorna `-EFAULT` quando a cópia falha.

Os [19 casos de ioctl](../validation/haptic-86938-nx809j-richtap-f0/ioctl-emulation.json)
incluem cinco casos novos para F0, com zero, valor típico, valor máximo,
falha de cópia e ponteiro nulo. As
[regressões](../validation/haptic-86938-nx809j-richtap-f0/regression-summary.json)
passaram e [duas compilações](../validation/haptic-86938-nx809j-richtap-f0/reproducibility.json)
produziram a mesma seção de código. O ioctl continua sem registro.
Integração, CRCs e hardware seguem pendentes. Sem instalação.

## RichTap F0 query · R21 offline

Command `0x5211` copies four bytes to userspace. The stock field is
identified as F0 from its use in `aw8693x_get_f0`. Five F0 cases matched,
including copy failures and a null pointer. Prior regressions passed and two
code sections matched. The ioctl remains unregistered. Integration, CRCs and
hardware remain unverified. No installation took place.
