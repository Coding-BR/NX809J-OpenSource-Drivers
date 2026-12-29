# zte_reboot_ext · Revisão offline / Offline review

## Português

**Parcial, sem instalação.** A candidata compila para ARM64. Os 32/32 CRCs de importação coincidem. Nesta rodada o Kbuild gerou 31 a partir das fontes locais do kernel. O CRC `0x6462cbe7` de `get_ss_panic_buf_byte` veio do candidato compilado de `qcom_q6v5`. Esse provedor permanece parcial e usa CRCs diagnósticos para suas próprias dependências.

Os campos de metadados comparados coincidem. Há 8/14 funções coincidentes em bytes brutos e chamadas externas diretas. O runtime normalizado ainda diverge. A emulação ARM64 passou 4.453 cenários de pânico, buffers, contagem de formatos, NVMEM e ciclo de vida com serviços simulados. O candidato registra o sucesso do kretprobe e evita desregistrar um probe inativo. Quatro cenários conferem essa diferença deliberada após falha de registro.

O campo adicional aumenta a estrutura privada de 160 para 168 bytes. O compilador local difere do original e a compilação omite BTF por falta de vmlinux. Não houve teste de kernel, pânico real, NVMEM ou hardware.

[Relatório atual](../validation/zte-reboot-ext-source-abi-candidate.json) · [Emulação](../validation/zte-reboot-ext-source-abi-emulation.json) · [Funções](../validation/zte-reboot-ext-source-abi-functions.json) · [Runtime](../validation/zte-reboot-ext-source-abi-runtime.json) · [CRCs](../validation/zte-reboot-ext-source-abi-versions.json) · [Metadados](../validation/zte-reboot-ext-source-abi-metadata.json) · [Fontes do kernel](../references/nx809j-zte-reboot-ext/kernel-providers.json) · [Provedor Q6V5](qcom-q6v5-oneplus-trial.md) · [Revisão anterior](../validation/zte-reboot-ext-offline-review.json)

### Reprodução offline

Prepare o kernel e a cadeia de compilação conforme o [processo de compilação](boot-qseecom-dma-reconstruction.md). Use um Python com pyelftools e Unicorn. O script compila o provedor Q6V5 e a candidata em diretórios privados. A pasta de saída deve ser nova e seu caminho não deve conter espaços ou parênteses devido ao script de Q6V5.

```sh
python3 tools/build_zte_reboot_ext_source_abi.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock-dir "$VENDOR_BOOT" --test-python "$TEST_PYTHON" \
  --output /caminho/novo/reboot-ext

"$TEST_PYTHON" tools/test_zte_reboot_ext_emulation.py \
  --stock "$VENDOR_BOOT/zte_reboot_ext.ko" \
  --candidate /caminho/novo/reboot-ext/module/zte_reboot_ext.ko
```

O [registro do Q6V5](../references/nx809j-qcom-q6v5-oneplus/sources.json) fixa fontes, revisão, licença e adaptações. O script confere seus hashes antes de compilar. A coleta anterior de assinatura no dispositivo não valida esta candidata.

## English

**Partial, uninstalled.** All 32 import CRCs match. The kernel build generated 31 from local sources. The remaining CRC comes from the separately compiled partial Q6V5 candidate, whose own dependencies use diagnostic CRCs.

Compared metadata matches. Eight of 14 functions match in raw bytes and direct external calls. Normalized runtime still differs. ARM64 emulation passed 4,453 scenarios with modeled kernel services, including the intentional cleanup difference after failed kretprobe registration. No device, real panic, NVMEM or kernel loading test occurred. The source records and reproduction commands above apply to both languages.
