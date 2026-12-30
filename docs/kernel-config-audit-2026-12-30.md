# Auditoria da configuração do kernel usada no Wi-Fi

Comparação local da configuração do aparelho previamente coletada com a `.config` usada na compilação candidata QCACLD3 v10. Não houve nova leitura do aparelho nesta auditoria. A compilação externa de módulos não altera automaticamente a configuração do kernel em execução.

## Evidências

- Configuração coletada: `.build/wifi-abi-investigation/device-config.gz`. SHA-256 descompactado `be5ff2bf6ef47c79a6288e0d6c2191949a867c031171aece6cc9cb3a3e0c3b0a`.
- Configuração de build: `/tmp/nx809j-qcacld3-chain-v10.W2DOA7/kernel-out/.config`. SHA-256 `0c8419c79a0520843d3421618b4443a7975b529867ebf8a5a9947698067e9a25`. O diretório temporário pode ser removido após o trabalho.
- A comparação considera uma opção ausente equivalente a `n` apenas para selecionar as diferenças abaixo. A tabela distingue ausência de `n`. Valores derivados da ferramenta e opções dependentes também aparecem.

## Diferenças de opções

| Opção | Aparelho coletado | Build v10 |
| --- | --- | --- |
| `CONFIG_ANDROID_BINDER_IPC_RUST` | `m` | `ausente` |
| `CONFIG_ASHMEM_C` | `ausente` | `y` |
| `CONFIG_ASHMEM_RUST` | `y` | `ausente` |
| `CONFIG_BINDGEN_VERSION_TEXT` | `"bindgen 0.69.5"` | `ausente` |
| `CONFIG_CFG80211` | `n` | `m` |
| `CONFIG_CFG80211_DEFAULT_PS` | `ausente` | `y` |
| `CONFIG_CFG80211_REQUIRE_SIGNED_REGDB` | `ausente` | `y` |
| `CONFIG_CFG80211_USE_KERNEL_REGDB_KEYS` | `ausente` | `y` |
| `CONFIG_MAC80211` | `ausente` | `m` |
| `CONFIG_MAC80211_HAS_RC` | `ausente` | `y` |
| `CONFIG_MAC80211_RC_DEFAULT` | `ausente` | `"minstrel_ht"` |
| `CONFIG_MAC80211_RC_DEFAULT_MINSTREL` | `ausente` | `y` |
| `CONFIG_MAC80211_RC_MINSTREL` | `ausente` | `y` |
| `CONFIG_MODULE_SIG_PROTECT` | `y` | `ausente` |
| `CONFIG_MODULE_SIG_PROTECT_LIST` | `"protected_module_names_list"` | `""` |
| `CONFIG_NL80211_TESTMODE` | `ausente` | `y` |
| `CONFIG_PAHOLE_VERSION` | `125` | `131` |
| `CONFIG_RUST` | `y` | `ausente` |
| `CONFIG_RUSTC_LLVM_VERSION` | `190001` | `210108` |
| `CONFIG_RUSTC_VERSION` | `108200` | `109301` |
| `CONFIG_RUSTC_VERSION_TEXT` | `"rustc 1.82.0-dev (f6e511eec 2024-10-15) (Android Rust Toolchain version linux-12909517)"` | `ausente` |
| `CONFIG_RUST_IS_AVAILABLE` | `y` | `ausente` |
| `CONFIG_RUST_OVERFLOW_CHECKS` | `y` | `ausente` |
| `CONFIG_TRIM_UNUSED_KSYMS` | `y` | `n` |
| `CONFIG_UNUSED_KSYMS_WHITELIST` | `"abi_symbollist.raw"` | `ausente` |

## Limites da comparação

A build usa também opções do Kbuild e definições `KCFLAGS` específicas do módulo. Elas podem divergir da `.config`. Em particular, os defines de SMMU/IOMMU usados no candidato foram inferidos e `CONFIG_ARM_SMMU` está desativado na configuração coletada. A linha de compilação v10 está registrada no arquivo local `.build/qcacld3-chain-v10-make.sh`.

O perfil de teste habilita `cfg80211`, `mac80211` e test mode e altera a lista de proteção de assinatura. Isso não reproduz toda a configuração de produção. O log de build ainda informa ausência de `Module.symvers` do kernel. A correspondência de CRCs com tabelas diagnósticas não comprova equivalência integral nem funcionamento no hardware.

Para uma próxima compilação, comparar com a configuração coletada, registrar cada desvio e sua justificativa, obter os artefatos ABI correspondentes e verificar separadamente as opções de cada módulo. Qualquer mudança no aparelho exige autorização específica.
