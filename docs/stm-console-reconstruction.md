# stm_console · Reconstrução e ensaio

[Português](#português) · [English](#english)

## Português

**Boot e identidade aprovados no NX809J.** O candidato Coding-BR está ativo. A entrega de mensagens via STM permanece sem teste físico. [Resultado do ensaio](stm-console-device-trial.md).

O `stm_console` encaminha mensagens do console do kernel para um dispositivo STM quando ligado. Depende de `stm_core`. O aparelho informou os dois módulos ativos. Na coleta, `stm_console` estava listado como fonte STM e não em `/proc/consoles`.

### Reconstrução e testes

- O [fonte Linux v6.12.23](../references/linux-stm-console/SOURCE.md) coincide com a cópia da árvore local. O candidato preserva o código e acrescenta a identificação Coding-BR.
- Os seis CRCs de importação coincidem. A dependência `stm_core` foi preservada nos metadados do módulo. A lista de símbolos de diagnóstico rotulava esses três símbolos STM como `vmlinux`. O build corrige o nome do provedor para gerar `depends=stm_core`, mantendo os CRCs.
- As seções `.text`, `.data`, `.rodata.str1.1` e as relocações de código e dados coincidem após normalizar os símbolos. [Comparação ELF](../validation/stm-console-elf-comparison.json).
- A simulação ARM64 comparou registro, vínculo, escrita, desvínculo, saída e falha de registro. [Resultados](../validation/stm-console-arm64.json).
- A assinatura PKCS#7 foi verificada localmente com o [certificado Coding-BR](../certificates/coding-br-stm-console.pem). [Auditoria](../validation/stm-console-candidate.json).

O compilador e o release do build diferem dos usados pelo fabricante. O build de diagnóstico não dispõe do `Module.symvers` completo nem de `vmlinux` para BTF. O carregamento foi confirmado sob a política atual. A confiança na chave e a entrega real de mensagens via STM continuam sem comprovação.

### Imagens locais

As imagens estão em `.build/stm-console-trial-images/`. Duas construções produziram pares idênticos. O [relatório](../validation/stm-console-trial-images.json) registra os hashes. O teste altera somente `stm_console.ko` na extração e preserva os metadados EROFS, a chave AVB, rollback e os outros 23 descritores.

O [pré-teste somente leitura](../validation/stm-console-preflight.json) confirmou o par de recuperação no slot A. Uma gravação de `vendor_dlkm_a` e `vbmeta_a` exige autorização específica. Antes dela, revalidar TWRP, mapeamentos, tamanhos, alvos desmontados e hashes. Uma falha pode impedir o boot. A recuperação exige restaurar o par anterior e reiniciar.

### Reprodução local

~~~sh
KERNEL_SOURCE=/caminho/kernel \
KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/kernel-corrected.symvers \
STOCK=/caminho/stm_console.ko \
OUT=/caminho/saida-nova \
TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_stm_console.sh
~~~

O Python de teste precisa de `unicorn` e `pyelftools`. O script trabalha localmente e não carrega módulos.

## English

The Coding-BR candidate passed boot and identity checks on the NX809J. Actual STM trace delivery remains unverified. See the [physical trial](stm-console-device-trial.md#english).

All six imported CRCs match. The build preserves the `stm_core` dependency by correcting the provider name in the diagnostic symbol list. Code, data, strings and normalized relocations match stock. Simulated ARM64 registration, link, write, unlink, exit and registration failure checks passed. The CMS signature was verified locally.

Two local image builds produced identical test and recovery pairs. The read-only preflight matched the active slot A pair. Module loading was observed. Kernel trust in the key and actual STM trace delivery remain unverified. A physical trial requires specific authorization for partition writes and reboot, with TWRP and the recovery pair revalidated first.
