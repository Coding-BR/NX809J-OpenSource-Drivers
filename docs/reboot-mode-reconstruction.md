# reboot-mode · Reconstrução e ensaio

[Português](#português) · [English](#english)

## Português

**Candidato assinado e validado localmente. Ainda não instalado.** O NX809J continua com o módulo original e o consumidor `qcom_pon` ativo.

A biblioteca lê os modos de reinício definidos na árvore de dispositivos e registra um notificador. Quando recebe um comando conhecido com valor diferente de zero, chama a função de escrita fornecida pelo consumidor.

### Fontes e validação

As [fontes Linux v6.12.23](../references/linux-reboot-mode/SOURCE.md) coincidem com a árvore preparada. O candidato preserva a implementação e acrescenta a identificação Coding-BR.

- 16/16 CRCs de importação e 4/4 CRCs de exportação coincidem com o original.
- O código ARM64, os dados selecionados, as strings e as relocações normalizadas comparados coincidem. [Comparação ELF](../validation/reboot-mode-elf-comparison.json).
- Nove cenários no computador passaram com notificadores e árvore de dispositivos simulados. Foram exercitados modos conhecidos e desconhecidos, falhas de alocação e recursos gerenciados. [Resultado](../validation/reboot-mode-host-test.txt).
- A assinatura PKCS#7 foi verificada com o [certificado Coding-BR](../certificates/coding-br-reboot-mode.pem). [Auditoria](../validation/reboot-mode-candidate.json).

O compilador e o `vermagic` diferem dos originais. O build de diagnóstico não gera BTF por falta de `vmlinux`. O teste de host usa implementações simuladas das APIs do kernel.

### Imagens e aparelho

Duas construções locais produziram imagens idênticas. Apenas `reboot-mode.ko` mudou na extração. Foram verificados os metadados EROFS de 319 caminhos, AVB, rollback e os outros 23 descritores. [Relatório](../validation/reboot-mode-trial-images.json).

O [pré-teste somente leitura](../validation/reboot-mode-preflight.json) confirmou a identidade original, `qcom_pon` ativo e os hashes do par de recuperação do slot A. As imagens estão em `.build/reboot-mode-trial-images/`. TWRP e carregamento pelo kernel ainda precisam de ensaio. Gravar `vendor_dlkm_a` e `vbmeta_a` e reiniciar exige autorização específica. Uma falha pode impedir o boot e exigir recuperação pelo TWRP.

O comportamento durante um reinício real permanece sem teste. Não foi acionado reinício para testar modos ou gravações do consumidor.

### Reprodução local

~~~sh
KERNEL_SOURCE=/caminho/kernel \
KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/kernel-corrected.symvers \
STOCK=/caminho/reboot-mode.ko \
OUT=/caminho/saida-nova \
TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_reboot_mode.sh
~~~

O Python precisa de `pyelftools`. O script trabalha localmente.

## English

**Signed candidate validated locally. Installation is pending.** The original module and its `qcom_pon` consumer are live on the phone.

The [Linux v6.12.23 sources](../references/linux-reboot-mode/SOURCE.md) match the prepared tree. The candidate adds Coding-BR metadata. All 16 imported and four exported CRCs match. Selected ELF sections and normalized relocations match. Nine host scenarios passed with mocked kernel APIs.

The compiler and vermagic differ from stock. The diagnostic build lacks BTF. Two local image builds were identical and AVB checks passed. Read-only preflight matched the recovery pair to active slot A. Kernel acceptance and real reboot-mode behavior remain unverified. Partition writes and reboot require specific authorization and may require TWRP recovery.
