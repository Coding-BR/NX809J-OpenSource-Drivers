# Comparação BTF com o kernel em execução / Runtime BTF comparison

## Português

O BTF base foi lido por ADB de `/sys/kernel/btf/vmlinux` no NX809J. Seu SHA-256 é `614c8e117a59442d807571e632d5075cd59175417afba408d988e3cce9e681d4`. O arquivo bruto permanece local. A leitura não altera o aparelho.

A comparação estruturada usa o BTF independente gerado do DWARF de cada candidata com pahole 1.25. Compara tamanho, nomes de membros, posições em bits, larguras de campos de bits e tipos normalizados. Qualificadores e typedefs são removidos e declarações antecipadas são comparadas pelo nome e espécie. Estruturas nomeadas apontadas por membros são comparadas apenas por nome e espécie, salvo quando selecionadas separadamente. Valores de enumeração, alinhamento geral de C e comportamento não são demonstrados pelo teste.

| Candidata | Tipos selecionados coincidentes | BTF reproduzido | Identidade ativa |
|---|---:|---|---|
| EVA | [20/20](../validation/eva-structured-btf-20270101.json) | [duas cópias](../validation/eva-btf-build-20270101.json) | [original](../validation/msm-eva-live-build-id-20270101.json) |
| FastRPC | [20/20](../validation/fastrpc-structured-btf-20270101.json) | [duas cópias](../validation/fastrpc-btf-build-20270101.json) | [original](../validation/frpc-adsprpc-live-build-id-20270101.json) |
| PCIe | [20/20](../validation/pci-structured-btf-20270101.json) | [duas cópias](../validation/pci-btf-build-20270101.json) | [original](../validation/pci-msm-drv-live-build-id-20270101.json) |

As [comparações EVA](../validation/eva-btf-runtime-comparison-20270101.json), [FastRPC](../validation/fastrpc-btf-runtime-comparison-20270101.json) e [PCIe](../validation/pci-btf-runtime-comparison-20270101.json) confirmam que inserir BTF não alterou as seções de execução e relocações normalizadas observadas. As diferenças de código, provedores e integração descritas nos relatórios individuais permanecem. Nenhuma candidata foi instalada nesta etapa.

## English

The running kernel's BTF was read over ADB. Selected shared types were compared with standalone BTF generated from each candidate's DWARF. The three sets each matched 20 selected types. Two split-BTF copies per candidate were identical and parsed with bpftool. These checks do not establish full private ABI, C alignment, enum values, code equivalence or hardware behavior. No device write occurred.

## Reprodução / Reproduction

Use Android pahole 1.25, LLVM objcopy and bpftool. Supply the authorized local base BTF, the linked ELF with DWARF and a new output directory. The scripts write only to the host.

~~~sh
python3 tools/build_split_btf_review.py --candidate "$LINKED_KO" \
  --base-btf "$RUNTIME_BTF" --out "$NEW_HOST_DIR"
python3 tools/compare_btf_struct_layouts.py --device-btf "$RUNTIME_BTF" \
  --candidate-btf "$NEW_HOST_DIR/standalone.btf" \
  --type device --type dma_fence --type scatterlist --type sg_table
PYTHONDONTWRITEBYTECODE=1 python3 tools/test_compare_btf_struct_layouts.py
~~~

Os relatórios JSON de cada candidata registram a lista completa de tipos selecionados e os hashes. A ferramenta retorna código 1 quando há tipo ausente ou diferença. / Each candidate report records the full selected type list and hashes. A missing or differing type returns exit status 1.
