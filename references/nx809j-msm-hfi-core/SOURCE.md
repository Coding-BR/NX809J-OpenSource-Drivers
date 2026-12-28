# MSM HFI core · Fontes / Sources

As unidades C, cabeçalhos e configuração vieram do pacote local NX809J em vendor/qcom/opensource/mm-drivers/. A lista de objetos segue hfi_core/Kbuild e define_hfi_core.bzl. O manifesto registra os hashes originais e locais. [Manifesto](sources.json).

A fonte local chamava rproc_set_state em set_power_vote. A desmontagem do módulo coletado mostrou que essa chamada não ocorre no original e a função retorna zero. A adaptação remove a chamada e conserva as posições dos logs. A comparação posterior coincidiu em todas as funções e seções verificadas. [Alteração](hfi-smmu-adaptation.patch).

The C units, headers and configuration came from the local NX809J package. The object list follows hfi_core/Kbuild and define_hfi_core.bzl. The manifest records original and local hashes. The supplied source called rproc_set_state in set_power_vote. Disassembly of the captured module showed no such call and a zero return. The adaptation removes the call while retaining log positions. The subsequent function and section comparisons matched. [Patch](hfi-smmu-adaptation.patch).
