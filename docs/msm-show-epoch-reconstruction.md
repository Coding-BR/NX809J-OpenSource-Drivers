# msm_show_epoch reconstruction

[Português](#português) · [English](#english)

## Português

**Candidato local assinado e testado.** A versão `coding-br-show-epoch-1` foi compilada para ARM64. Os cinco CRCs importados coincidem com os do original. O boot e a identidade foram confirmados no smartphone. [Resultado físico](msm-show-epoch-device-trial.md).

O driver registra callbacks de tracepoints de suspensão e retomada para imprimir contadores de época. A [referência pública GPL](../references/qcom-show-epoch/SOURCE.md) foi comparada com os símbolos, as mensagens e a inicialização do binário NX809J. Os IDs de tipo KCFI dos dois callbacks coincidem com os do original.

### Testes

- Três cenários de host passaram, incluindo falha no primeiro e no segundo registro.
- A emulação ARM64 comparou três conjuntos de contadores nos binários original e candidato. As mensagens e os registros dos callbacks coincidiram. Duas falhas do candidato foram simuladas.
- A assinatura PKCS#7 foi verificada localmente com o [certificado público Coding-BR](../certificates/coding-br-show-epoch.pem). A confiança do kernel nessa chave permanece sem teste.
- [Auditoria](../validation/msm-show-epoch-candidate.json) · [Resultados ARM64](../validation/msm-show-epoch-arm64.json) · [Fonte](../drivers/msm_show_epoch/msm_show_epoch.c).

### Permanência e limites

O original não fornece saída de módulo. O candidato também permanece carregado após o registro. Se o primeiro registro falhar, a inicialização retorna o erro. Se o segundo falhar, o primeiro callback permanece ativo e a falha é registrada no log. A inicialização retorna sucesso nesse caso para manter o código do callback residente. Essa diferença exige conferir os logs antes de considerar ambos os hooks ativos.

A compilação usou a árvore de diagnóstico preparada e um compilador diferente do fabricante. O build avisou sobre a ausência do `Module.symvers` completo e de `vmlinux` para BTF. O vermagic difere no release. Duas construções tiveram seções alocadas iguais, exceto o Build ID, e arquivos ELF completos diferentes. O carregamento foi confirmado no aparelho. A equivalência física dos hooks continua pendente.

### Reprodução local

Com a árvore preparada, o módulo original e Python com `unicorn` e `pyelftools`, execute

~~~sh
KERNEL_SOURCE=/caminho/kernel \
KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/kernel-corrected.symvers \
STOCK=/caminho/msm_show_epoch.ko \
OUT=/caminho/saida-nova \
TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_msm_show_epoch.sh
~~~

O script não acessa o aparelho. A chave privada usada para assinar fica fora do repositório. Uma substituição futura requer autorização específica, verificação do TWRP e par de recuperação.

## English

The local ARM64 candidate `coding-br-show-epoch-1` is signed and tested. All five imported CRCs match stock. Three host scenarios and three successful simulated ARM64 comparisons passed. Two candidate registration failures were also simulated. Both callback KCFI type IDs match stock.

The driver is permanent after registration, as is the stock module. A first registration failure returns an error. A second registration failure is logged and leaves the first callback resident, with initialization returning success to preserve its code. Check the logs before treating both hooks as active.

The diagnostic build differs from the vendor build in compiler and release. The complete kernel symbol table and BTF input were unavailable. Two builds differed in ELF metadata and Build ID. Boot and loaded identity were verified on the device. Physical hook behavior remains unverified. See the [trial result](msm-show-epoch-device-trial.md#english). Run the local build command above to reproduce the checks.
