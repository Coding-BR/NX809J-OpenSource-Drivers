# SLIMbus NGD · comparação offline / offline comparison

**Revisão posterior / Later review.** O [cabeçalho QMI correspondente](slim-qcom-ngd-qmi-source.md) resolveu as três diferenças normalizadas. / The matching QMI header resolved the three normalized differences.

## Português

O controlador `slim-qcom-ngd-ctrl` foi compilado da revisão fixa OnePlus SM8850 com os provedores SLIMbus, QMI, PDR, Remoteproc e IPC Logging gerados de fonte. Os 118 CRCs de importação coincidem com o módulo original. São 92 gerados de unidades do kernel e 26 de provedores compilados. As dependências também coincidem.

A comparação encontrou 31/44 corpos brutos coincidentes. Com chamadas internas normalizadas e chamadas externas diretas conferidas, 41/44 coincidem. A comparação normalizada do objeto completo diverge. As três funções ainda divergentes nessa comparação são `qcom_slim_ngd_enable`, `qcom_slim_qmi_power_request` e `qcom_slim_qmi_power_resp_cb`. O candidato permanece parcial. Não houve instalação ou teste físico nesta rodada.

O PDR foi recompilado com os provedores de fonte e apresentou 14/14 corpos coincidentes e runtime normalizado coincidente. Sua cadeia continua parcial por depender de Remoteproc e GLINK. O cabeçalho diagnóstico de PDR usa 9.000 ms, valor compatível com os 2.250 jiffies observados a HZ=250. A opção de timeout foi habilitada para reproduzir as importações do original. O valor exato da configuração de fábrica permanece desconhecido.

### Evidências

- [Relatório do controlador](../validation/slim-qcom-ngd-source-partial-candidate.json) · [Funções, runtime e PDR](../validation/slim-qcom-ngd-source-partial/).
- [Fontes e origem NGD](../references/nx809j-slim-qcom-ngd-source-partial/SOURCE.md) · [Manifesto](../references/nx809j-slim-qcom-ngd-source-partial/sources.json).
- [PDR e configuração](../references/nx809j-pdr-interface-source-partial/SOURCE.md) · [Cadeia Remoteproc](qcom-q6v5-source-remoteproc.md).

### Reproduzir

Prepare o kernel, o compilador Android build 12833971, o Python de testes e os módulos originais verificados. Use uma pasta nova para o resultado e outra para o cache desta sessão.

```bash
mkdir "$NEW_CACHE"
export NX809J_PROVIDER_CACHE_SESSION="$(python3 -c 'import uuid; print(uuid.uuid4())')"
"$TEST_PYTHON" tools/build_source_diagnostic.py \
  --module slim_qcom_ngd_ctrl --reference nx809j-slim-qcom-ngd-source-partial \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$STOCK_DIR/slim-qcom-ngd-ctrl.ko" --provider-directory "$STOCK_DIR" \
  --test-python "$TEST_PYTHON" --output "$NEW_OUTPUT" --provider-cache "$NEW_CACHE"
```

Os provedores parciais autorizados pela configuração são reutilizados apenas na mesma sessão, após verificação dos hashes. O cache pode ocupar vários GiB.

## English

The controller was compiled from the pinned OnePlus SM8850 sources with source-built SLIMbus, QMI, PDR, Remoteproc and IPC Logging providers. All 118 import CRCs and the dependency list match the original. The kernel generated 92 CRCs and compiled providers supplied 26.

The comparison matched 31/44 raw bodies and 41/44 after internal-call normalization and direct external-call checks. Whole-object normalized runtime differs. The three remaining normalized function differences are listed above. The candidate remains partial. No device installation or physical testing took place.

PDR matched 14/14 bodies and normalized runtime. Its provider chain remains partial through Remoteproc and GLINK. The diagnostic timeout is 9,000 ms, consistent with the observed 2,250 jiffies at HZ=250. The exact factory configuration value remains unknown. The linked manifests record the source inputs and origins. The command above builds the chain offline.
