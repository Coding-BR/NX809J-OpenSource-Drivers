# stm_p_ost · Reconstrução e ensaio

[Português](#português) · [English](#english)

## Português

**Candidato preparado localmente e assinado como Coding-BR. Ainda não instalado.** O aparelho continua com o módulo original. O painel mantém 15 módulos Coding-BR ativos.

O `stm_p_ost` registra o protocolo MIPI Open System Trace em `stm_core`. Ele forma mensagens STP para fontes de rastreamento. A operação depende da configuração da entidade e do dispositivo de destino.

### Referências e diferenças

O [registro de fontes](../references/qualcomm-stm-p-ost/SOURCE.md) reúne as versões públicas da Qualcomm e o cabeçalho Linux. A análise do módulo original com Ghidra e a desmontagem ARM64 identificaram as entidades `ftrace` e `diag`, o cabeçalho de 24 bytes para `ftrace` e o caminho de dados de `diag` sem esse cabeçalho adicional.

O candidato foi adaptado dessas referências. Ele preserva a seleção de cabeçalho observada no binário, os callbacks de abertura e fechamento e a área de política de quatro bytes. A leitura de entidade usa `%9s` para limitar a entrada ao buffer de dez bytes. O desbloqueio ocorre também quando a leitura falha. O original usa `%s` sem limite. Essa alteração intencional pode mudar o comportamento de entradas excessivamente longas.

O [relatório](../validation/stm-p-ost-candidate.json) registra 15/15 CRCs coincidentes e a assinatura PKCS#7 verificada localmente com o [certificado Coding-BR](../certificates/coding-br-stm-p-ost.pem). O build preserva a dependência `stm_core`. O compilador difere do original e o build não gera BTF por falta de `vmlinux`. O `vermagic` também difere do original.

Dez cenários ARM64 simulados compararam inicialização, configuração de entidade, abertura, escrita, fechamento e falhas de registro, alocação e transporte. [Resultados](../validation/stm-p-ost-arm64.json). A simulação usa APIs de kernel substituídas por funções de teste. Ela não comprova equivalência integral nem entrega física.

### Imagens e pré-teste

Duas construções locais produziram imagens idênticas. Somente `stm_p_ost.ko` foi alterado na extração. Foram verificados os metadados EROFS de 319 caminhos, a árvore de hashes, a assinatura AVB, a chave e os parâmetros de rollback e os outros 23 descritores. [Relatório](../validation/stm-p-ost-trial-images.json).

O [pré-teste somente leitura](../validation/stm-p-ost-preflight.json) confirmou que o par de recuperação corresponde ao slot A ativo. As imagens estão em `.build/stm-p-ost-trial-images/`, nos diretórios `test` e `recovery`. O TWRP ainda precisa ser revalidado. A gravação de `vendor_dlkm_a` e `vbmeta_a` e o reinício exigem autorização específica. Uma falha pode impedir o boot e exigir restauração pelo TWRP.

O ensaio de boot deve manter as fontes sem vínculo. A entrega OST exige teste separado e controlado, pois os registros podem incluir identificadores de processos e horários.

### Reprodução local

~~~sh
KERNEL_SOURCE=/caminho/kernel \
KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/kernel-corrected.symvers \
STOCK=/caminho/stm_p_ost.ko \
OUT=/caminho/saida-nova \
TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_stm_p_ost.sh
~~~

O Python de teste precisa de `unicorn` e `pyelftools`. O script trabalha localmente.

## English

**Signed candidate prepared locally. Installation is pending.** The original module remains on the phone. The dashboard still records 15 active Coding-BR modules.

The driver registers MIPI Open System Trace with `stm_core`. The [reference record](../references/qualcomm-stm-p-ost/SOURCE.md) links the Qualcomm patches and Linux header. Binary analysis showed separate FTRACE and DIAG framing. FTRACE includes a 24-byte header and DIAG skips it.

All 15 imported CRCs match. The Coding-BR signature was verified locally. Ten ARM64 emulation cases matched selected stock paths, including error handling. The candidate bounds the entity input and unlocks the mutex on parse failure. The compiler and module metadata differ from stock. The diagnostic build lacks BTF.

Two local image builds were byte-identical. EROFS metadata and AVB checks passed. The read-only preflight matched the recovery pair to active slot A. TWRP revalidation, kernel acceptance and physical OST delivery remain pending. A separately authorized partition write and reboot can prevent boot and require TWRP recovery. Linking a source can expose process IDs and timestamps.
