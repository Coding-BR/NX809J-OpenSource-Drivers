# Wi-Fi · dependências entre candidatas

A auditoria leu os CRCs dos próprios arquivos ELF selecionados. A candidata `mac80211` usa 110 símbolos da candidata `cfg80211`. A candidata `qca_cld3_peach_v2` usa 43 símbolos de `cfg80211` e 66 de `cnss2`. Os CRCs dessas referências coincidiram. Os demais imports foram conferidos na tabela externa de diagnóstico.

| Módulo | Imports | Exportações | Falhas de CRC |
| --- | ---: | ---: | ---: |
| cfg80211 | 195 | 161 | 0 |
| mac80211 | 317 | 142 | 0 |
| cnss2 | 372 | 78 | 0 |
| qca_cld3_peach_v2 | 595 | 0 | 0 |

A tabela externa ainda inclui provedores originais e dados de diagnóstico. A auditoria não verifica carregamento, assinatura, firmware, DMA, rádio, suspensão ou recuperação. `qca_cld3_peach_v2` continua parcial e tem diferenças de código. Nenhum módulo foi carregado durante essa auditoria offline.

Na sondagem ADB posterior, `wlan0` estava ativo com portadora. Os [identificadores lidos](../validation/wifi-stack-live-identities.json) coincidiram com os originais de `cfg80211`, `mac80211` e `qca_cld3_peach_v2`. O identificador de `cnss2` coincidiu com a candidata registrada na [revisão CNSS2](cnss2-review.md).

[Resultado com hashes e símbolos](../validation/wifi-stack-closure.json) · [Auditor](../tools/audit_wifi_stack_closure.py) · [Revisão mac80211](mac80211-data-and-source-diagnostics.md) · [Revisão QCACLD3](qcacld3-review.md)

Para reproduzir, forneça os arquivos das quatro candidatas e a tabela externa usada no Kbuild.

~~~sh
python3 tools/audit_wifi_stack_closure.py \
  --module "cfg80211=$CFG_KO" --module "mac80211=$MAC_KO" \
  --module "cnss2=$CNSS_KO" --module "qca_cld3_peach_v2=$QCA_KO" \
  --external-symvers "$EXTERNAL_SYMVERS"
~~~

A [revisão posterior com 32 clientes](qcacld3-clients32-review.md) tem sua própria [auditoria da pilha](../validation/wifi-stack-clients32-closure.json). Os quatro módulos selecionados continuam sem falhas de CRC nos imports auditados. A candidata QCACLD3 permanece sem teste no aparelho.

A [revisão de configuração 132](qcacld3-config132-review.md) tem uma [nova auditoria da pilha](../validation/wifi-stack-config132-closure.json). Os CRCs auditados coincidem. O módulo QCACLD3 continua sem teste no aparelho.

A [revisão do caminho Wi-Fi](qcacld3-micode-dp-review.md) registra a candidata QCACLD3 atual e a [auditoria da pilha](../validation/wifi-stack-micode-dp-v7-closure.json). O [ensaio físico](qcacld3-micode-dp-review.md#ensaio-no-aparelho) confirmou boot, identidade e conectividade selecionada.

A [revisão EHT v9](qcacld3-eht-security-v9.md) registra o ensaio anterior. A [v10](qcacld3-chain-mask-v10.md) está ativa e tem uma [nova auditoria](../validation/wifi-stack-chain-v10-closure.json).
