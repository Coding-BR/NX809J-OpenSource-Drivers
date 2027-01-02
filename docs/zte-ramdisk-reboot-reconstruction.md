# zte_ramdisk_reboot

## Português

A reconstrução permanece **parcial**. A candidata está em [drivers/zte_ramdisk_reboot](../drivers/zte_ramdisk_reboot/). A referência é o módulo original do NX809J, SHA-256 `598d5862b03a7f1fdc60318ca53fb6837716662c591991390e6f946aafb2d740`.

- O Kbuild gerou 30/30 CRCs de importação a partir do kernel local, incluindo `module_layout`.
- O CRC exportado de `zte_ramdisk_reboot_write` coincide com o original, `0x202c6005`. A assinatura candidata `int (u8 *ptr, int len)` foi confirmada pelo compilador após uma busca limitada que considerou também os nomes dos parâmetros. O CRC sozinho não prova que essa seja a única assinatura possível.
- A emulação ARM64 comparou 1.464 casos com serviços do kernel simulados. Foram 432 de escrita, 96 de extração, 120 de varredura, 600 de varredura com entradas variadas e 216 de inicialização. Não houve divergências nos resultados observados.
- Na revisão anterior, oito de 13 funções coincidiam em bytes brutos e chamadas externas diretas. O layout e as seções normalizadas divergiam. A verificação estrita rejeitou a candidata.

O código deriva da reconstrução anterior do projeto e da análise do ELF original. A [fonte SM8850 revisada](zte-source-leads.md) não foi incorporada. O [manifesto](../references/nx809j-boot-candidates/zte_ramdisk_reboot.json) registra arquivos, hashes, licenças e origens. A emulação não verifica concorrência, serviços reais do kernel ou hardware. Nenhum módulo foi instalado ou carregado.

[Diagnóstico](../validation/zte-ramdisk-reboot-diagnostic.json) · [Emulação](../validation/zte-ramdisk-reboot-arm64-emulation.json) · [Busca de parâmetros](../validation/zte-ramdisk-reboot-parameter-names.json) · [Funções](../validation/zte-ramdisk-reboot-functions.json) · [Layout](../validation/zte-ramdisk-reboot-layout.json) · [Provedores](../validation/zte-ramdisk-reboot-source-providers.json)

### Reprodução offline

Prepare o kernel e as ferramentas conforme o [processo de compilação](boot-qseecom-dma-reconstruction.md). Configure `KERNEL_SOURCE`, `KERNEL_OUT`, `VENDOR_BOOT`, `BOOT_MANIFEST` e `TEST_PYTHON`. O Python de emulação precisa de `tools/requirements-zte-misc-emulation.txt`.

```sh
export EMULATION_PYTHON=/caminho/para/python-com-unicorn
export OUT=/caminho/novo/ramdisk-diagnostic
bash tools/build_zte_ramdisk_diagnostic.sh
python3 tools/probe_zte_ramdisk_parameter_names.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --output /caminho/novo/parametros.json
```

A busca examinou 1.440 combinações de tipos e 183 nomes possíveis para cada parâmetro, totalizando 48.224.160 combinações. A [busca anterior](../validation/zte-ramdisk-reboot-export-types.json) usava nomes fixos.

## English

The reconstruction remains **partial**. All 30 import CRCs and the exported CRC `0x202c6005` match. The candidate signature `int (u8 *ptr, int len)` was compiler-confirmed after a bounded search including parameter names. CRC equality does not establish a unique original signature.

Selected ARM64 emulation paths passed 1,464 cases with modeled kernel services. Eight of 13 functions match in raw bytes and direct external calls. Normalized layout and runtime sections still differ, so the strict gate rejects the candidate. No installation or device test occurred. The sources, reports and reproduction commands above apply to both languages.

## Revisão de limites e remoção / Boundary and removal review

A [emulação ampliada](../validation/zte-ramdisk-extended-emulation.json) passou em 1.484 casos, incluindo 15 limites de ponteiros de erro e cinco cenários de remoção. O ponteiro global permanece igual após a remoção em ambos os binários. O modelo não libera a memória gerenciada pelo dispositivo nem desreferencia o ponteiro depois. A documentação de devres informa que os recursos são liberados ao desvincular o driver. Se houver chamadas à API depois disso, o ponteiro pode ficar inválido. A concorrência e a possibilidade real dessa sequência no aparelho continuam sem comprovação.

Seis ordens das comparações de `extract_sn_info` foram compiladas. Nenhuma produziu bytes brutos idênticos. As [instruções restantes](../validation/zte-ramdisk-instruction-review.json) incluem diferenças de seleção e ordem de instruções. A fonte principal permanece inalterada.

The expanded emulation passed 1,484 cases, including 15 error-pointer boundaries and five removal scenarios. The global pointer remains unchanged after removal in both binaries. The model does not free device-managed memory or dereference the pointer afterward. Devres releases resources on detach. A later API call could therefore encounter an invalid pointer. Actual call ordering and concurrency on the device remain unverified.

Six comparison orders in `extract_sn_info` were compiled. None matched raw bytes. The main source remains unchanged. No installation occurred.

[Fontes / Sources](../references/nx809j-ramdisk-lifecycle-review/SOURCE.md) · [Ordens testadas / Tested orders](../validation/zte-ramdisk-sn-order-review.json)

Para reproduzir as variantes, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `TEST_PYTHON` e `OUT`, com um diretório de saída novo, e execute `bash tools/build_zte_ramdisk_sn_order_review.sh`. Use o arquivo `providers.symvers` da compilação diagnóstica descrita acima. / Use the diagnostic build's `providers.symvers` and a new output directory.

## Revisão de inicialização e tipos KCFI / Initialization and KCFI type review

A candidata atual permanece **parcial**. A inicialização de `of_phandle_args` na declaração elevou a comparação de 8/13 para 9/13 corpos brutos com chamadas externas diretas. As quatro funções divergentes são `extract_sn_info`, `zte_check_xbl_log_lines`, `zte_ramdisk_reboot_probe` e `zte_ramdisk_reboot_write`.

A primeira palavra do objeto recebido pelos extratores é usada como ponteiro de dispositivo no ELF original. O nome de estrutura `zte_ramdisk_reboot` e a entrada `const char *` foram inferidos com hipóteses compiladas. As 12 marcas KCFI com nomes comparáveis coincidem após a correção. Essa coincidência restringe os tipos possíveis e não identifica de forma única o código-fonte original.

Os 30 CRCs importados foram gerados de fontes e a exportação `zte_ramdisk_reboot_write` coincide em `0x202c6005`. Duas compilações diferem em SHA-256 e coincidem na comparação de runtime normalizado entre si. O runtime comparado com o original continua divergente. A primeira compilação não incluía `maybe-dirty`. A revisão com a versão observada no original reproduziu o `vermagic` via Kbuild, preservando as seções executáveis e os 30 CRCs. A verificação estrita continua rejeitando a candidata.

A emulação ARM64 passou em 1.484 casos básicos e 5.472 ampliados com serviços simulados. Não cobre concorrência, serviços reais do kernel ou hardware. Nenhum módulo foi carregado ou instalado nesta revisão.

[Inicialização](../validation/zte-ramdisk-phandle-init-review.json) · [Tipos](../validation/zte-ramdisk-phandle-kcfi-types.json) · [KCFI](../validation/zte-ramdisk-phandle-kcfi.json) · [Funções](../validation/zte-ramdisk-phandle-functions.json) · [Layout](../validation/zte-ramdisk-phandle-layout.json) · [Runtime entre compilações](../validation/zte-ramdisk-phandle-repeat-runtime.json) · [Emulação básica](../validation/zte-ramdisk-phandle-emulation.json) · [Ampliada](../validation/zte-ramdisk-phandle-extended.json) · [Resumo](../validation/zte-ramdisk-phandle-source-candidate.json)

The candidate remains **partial**. Initializing the phandle argument at declaration improved raw function matches to 9/13. The inferred structure name and const input bring all 12 comparable KCFI prefixes into agreement. The original module uses the first word of the extractor context as a device pointer. Type hashes do not uniquely identify the original source. All 30 source-built import CRCs and the export CRC match. Two builds have different file hashes and matching normalized runtime between them. The initial build differed in vermagic. Kbuild now reproduces the stock vermagic with unchanged executable sections and import CRCs. Runtime and layout still differ from stock. The strict gate rejects the candidate. The 1,484 basic and 5,472 extended simulated cases passed. No device installation or loading occurred.

### Reprodução / Reproduction

Use a new output directory and the toolchain described in [the build guide](boot-qseecom-dma-reconstruction.md). Set `KERNEL_SOURCE`, `KERNEL_OUT`, `VENDOR_BOOT`, `TEST_PYTHON` and `EMULATION_PYTHON` as in the diagnostic guide above. The Python environments need the ELF and Unicorn dependencies.

```sh
export BOOT_MANIFEST=/caminho/novo/boot-manifest.json
python3 tools/make_verified_boot_manifest.py \
  --inventory inventory/vendor_boot_only.csv \
  --union "$VENDOR_BOOT/stock-union-manifest.json" \
  --stock-dir "$VENDOR_BOOT" --output "$BOOT_MANIFEST"
export OUT=/caminho/novo/ramdisk-build
bash tools/build_zte_ramdisk_diagnostic.sh
candidate="$OUT/build/module/zte_ramdisk_reboot.ko"
"$TEST_PYTHON" tools/compare_module_kcfi.py \
  --stock "$VENDOR_BOOT/zte_ramdisk_reboot.ko" --candidate "$candidate"
"$TEST_PYTHON" tools/probe_zte_ramdisk_kcfi_types.py --clang "$(command -v clang)" \
  --stock "$VENDOR_BOOT/zte_ramdisk_reboot.ko" --candidate "$candidate" \
  --output /caminho/novo/kcfi-types.json
"$EMULATION_PYTHON" tools/test_zte_ramdisk_extended.py \
  --stock "$VENDOR_BOOT/zte_ramdisk_reboot.ko" --candidate "$candidate" \
  --output /caminho/novo/extended.json
```

O ensaio de inicialização usa a fonte anterior preservada em [baseline](../references/nx809j-ramdisk-lifecycle-review/baseline/). Execute `tools/probe_zte_ramdisk_phandle_init.py --help` para os parâmetros. A comparação estrita do original continua ativa. O diagnóstico preserva os resultados da compilação rejeitada.

A documentação de [CFI do Clang](https://clang.llvm.org/docs/ControlFlowIntegrity.html) foi consultada para interpretar a codificação de tipos. A pesquisa pública pelos nomes dos três auxiliares não encontrou uma implementação adicional. A [fonte SM8850 revisada](zte-source-leads.md) permanece apenas como referência.

### Revisão da versão de compilação / Build-release review

O [relatório de versão](../validation/zte-ramdisk-phandle-vermagic.json) compara as seções executáveis antes e depois de preparar os cabeçalhos gerados pelo Kbuild com a versão observada no módulo original. A configuração não foi alterada. O kernel em execução no aparelho tem uma versão diferente e a aceitação pelo kernel não foi testada. / The running kernel reports a different release. Kernel acceptance was not tested.

A [ferramenta de compilação](../tools/build_zte_ramdisk_release_review.sh) usa uma cópia do diretório de compilação e os CRCs de provedores gerados na etapa anterior. Para repetir, defina `BUILD` como o diretório `build` criado pelo diagnóstico acima e `STOCK` como o arquivo original.

```sh
export BUILD=/caminho/ramdisk-build/build
export STOCK="$VENDOR_BOOT/zte_ramdisk_reboot.ko"
export OUT=/caminho/novo/ramdisk-release
bash tools/build_zte_ramdisk_release_review.sh
"$TEST_PYTHON" tools/audit_zte_fingerprint_vermagic.py \
  --stock "$STOCK" --candidate "$OUT/module/zte_ramdisk_reboot.ko" \
  --previous "$BUILD/module/zte_ramdisk_reboot.ko" \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$OUT/kernel-out"
```

O auditor é compartilhado com a revisão do fingerprint. Duas compilações independentes com a versão reproduzida coincidiram no runtime normalizado e tiveram hashes de arquivo diferentes. / Two release builds matched in normalized runtime and differed in file hashes.

### Revisão do extrator de número de série / Serial extractor review

Foram compiladas 61 variantes da ordem das condições de erro, incluindo retornos antecipados, saltos e indicações de probabilidade. Todas preservaram as chamadas externas diretas observadas em `extract_sn_info`. Nenhuma coincidiu em bytes brutos com o original. A fonte principal permaneceu inalterada nesta busca. [Resultados](../validation/zte-ramdisk-sn-control-flow-review.json).

The 61 variants covered guard ordering, early returns, jumps and branch hints. All matched the observed direct external calls. None matched the stock raw bytes. The main source was unchanged.

```sh
python3 tools/probe_zte_ramdisk_sn_control_flow.py \
  --source drivers/zte_ramdisk_reboot/zte_ramdisk_reboot.c \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_BOOT/zte_ramdisk_reboot.ko" --output "$NEW_OUTPUT"
```

A busca usa a fonte correspondente ao hash registrado no relatório. / The search uses the source hash recorded in the report.

A [auditoria de relocações](../validation/zte-ramdisk-phandle-relocations.json) encontrou nove corpos coincidentes no escopo suportado. As quatro diferenças permanecem após normalizar relocações identificáveis. / The relocation audit still finds four differing functions.
