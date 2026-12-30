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
