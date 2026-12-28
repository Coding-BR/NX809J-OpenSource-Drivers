# pm_debug · Fontes / Sources

A fonte principal da reconstrução é o módulo OEM local `vendor_dlkm/pm_debug.ko`, SHA-256 `2620130a995694eeeeab1cb91fe21e7f9c5c54ed38941346bcf6ee04676232a6`. O módulo declara licença GPL. O binário não foi publicado neste repositório. A cópia em `reference_modules/full_vendor_boot/pm_debug.ko` do arquivo local `zte-kernel-nx809j-drivers-main.zip` tem o mesmo hash. / The local OEM module is the primary source. The binary is not published here.

O [manifesto](manifest.json) contém os hashes dos 37 símbolos de função e dos cabeçalhos do kernel Android 16 local usados na compilação e na verificação de layout. O Ghidra 12.2, via REA, foi usado para analisar os 37 símbolos. Os identificadores de evidência pertencem à sessão de análise. As comparações com o binário local podem ser repetidas com os scripts do projeto. / The manifest records function and local kernel-header hashes. Ghidra evidence IDs are session-local.

A documentação oficial de [APIs de rede do Linux](https://docs.kernel.org/networking/kapi.html), [RCU](https://docs.kernel.org/RCU/whatisRCU.html) e [compilação de módulos externos](https://docs.kernel.org/kbuild/modules.html) foi consultada para as interfaces e o processo de compilação. Essas páginas não estabelecem o comportamento específico do NX809J. / The official documentation was reviewed for kernel interfaces and module builds. Device-specific behavior comes from the local binary.

Os cabeçalhos locais adicionais usados na reconstrução constam no manifesto com caminho, revisão do conjunto e SHA-256. As funções foram reconstituídas a partir das instruções ARM64, relocações e análise Ghidra. Os testes comparativos usam o binário local como referência e serviços simulados. A tabela diagnóstica fornece os CRCs de importação do original. A propriedade de `qcom_smem_get` pelo módulo `smem` foi inferida da dependência declarada. / The manifest lists local headers and hashes. Import CRCs came from the diagnostic table. The SMEM provider binary was unavailable for an independent check.

[Código / Code](../../drivers/pm_debug/) · [Revisão / Review](../../docs/pm-debug-review.md).
