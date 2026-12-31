# NX809J · vendor_dlkm

> [Contagem atual do slot ativo / Current active-slot count](device-module-counts.md). Inventário histórico de vendor_dlkm / Historical vendor_dlkm inventory. [Estado atual no aparelho / Current device status](device-status.md).

[Português](pt.md) · [English](en.md) · [CSV](vendor_dlkm.csv)

[Progresso offline dos 416 módulos / Offline progress for 416 modules](offline-progress.csv)
separa a evidência de compilação do estado histórico no aparelho. As sondagens
parciais selecionadas estão em [source-probe-index.json](../validation/source-probe-index.json).
Uma sondagem parcial não comprova equivalência integral ou funcionamento físico.
The offline index separates build evidence from historical device state.
Selected partial probes are listed in the source-probe index.

## Português

A coleta do slot A contém **305 módulos**. Há 13 candidatos com o mesmo nome no projeto, incluindo o parcial `zte_tpd`. Para os **292 restantes**, a disponibilidade de fontes externos ainda está em investigação. A lista exclui system_dlkm e imagens de boot. O candidato zte_ramdisk_reboot e a variante nx809j_imem_probe não fazem parte dos 305.

- **C** abre o fonte candidato. A correspondência de nome não comprova equivalência. **?** indica informação ainda não verificada. O campo license_tag reproduz a licença declarada pelo módulo, sem comprovar que o fonte está disponível.
- **Função** mantém as descrições técnicas originais do modinfo em 266 casos. Há 37 estimativas pelo nome. IMEM usa a observação no aparelho. Para zlog_exception usamos o fonte, pois a descrição do módulo menciona carregamento de bateria.
- **PC** registra 12 aprovações em testes simulados entre os 13 candidatos. O touchscreen ainda não tem suíte. Apenas a variante IMEM foi validada no kernel em paralelo ao original. A coluna de aparelho se refere aos candidatos.
- **Dependências** mostra os nomes declarados por modinfo. O traço indica lista vazia. O CSV inclui também a lista de modules.dep, as regras opcionais de modules.softdep, o número de outras entradas de fornecedor que citam o módulo em modules.dep e o SHA-256 do arquivo original.
- **Prioridade de investigação** proposta para organizar a análise. P1 reúne os 13 candidatos, nubia_hw_version e zlog_test. P2 reúne outros módulos citados em modules.dep por pelo menos uma entrada de fornecedor. P3 reúne os demais. Essa ordem não autoriza instalação ou teste físico.

## English

The slot A inventory covers **305 modules**. Thirteen have same-name candidates, including the partial zte_tpd. Public source availability remains unverified for the **other 292**. This list excludes system_dlkm and boot images. Neither zte_ramdisk_reboot nor nx809j_imem_probe belongs to this set.

- **C** links to candidate source. A name match does not prove equivalence. **?** means unverified. The license tag alone does not establish source availability.
- **Function** uses 266 modinfo descriptions, 37 estimates based on names, device evidence for IMEM and source for zlog_exception, whose module description mentions battery charging.
- **Host** shows 12 simulated test passes among the 13 candidates. The touchscreen lacks a test suite. Only the isolated IMEM probe ran alongside the original in the device kernel. Device results refer to candidates.
- **Dependencies** lists modinfo declarations. A dash means an empty list. The CSV adds modules.dep entries, modules.softdep rules, counts of vendor entries listing each module in modules.dep and original file SHA-256 hashes.
- **Research priority** groups the 13 candidates plus nubia_hw_version and zlog_test under P1. P2 covers remaining modules referenced by vendor entries in modules.dep. P3 covers the rest. These are proposed research priorities, not installation instructions.

## Reprodução / Reproduction

Python 3 + kmod, na raiz do repositório / from the repository root

```sh
python3 tools/inventory.py /path/to/extracted/vendor_dlkm/lib/modules
```

[Gerador / Generator](../tools/inventory.py) · [Testes / Host tests](../validation/host.json)
