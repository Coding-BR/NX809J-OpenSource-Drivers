# zlog_common · Ponte experimental de ABI / Experimental ABI bridge

> **Atualização / Update** · O substituto está ativo e passou pela sonda funcional. / The replacement is live and passed the smoke test. [Resultado atual / Current result](zlog-common-deployment.md). As notas abaixo registram a etapa anterior. / The notes below describe the earlier stage.

[Evidências / Evidence](../validation/zlog-common-abi-bridge.json) · [Revisão inicial / Initial review](zlog-common-review.md) · [Fonte / Source](../drivers/zlog_common/) · [Emulação / Emulation](zlog-common-lifecycle-emulation.md)

## Português

**A ponte de metadados passou na comparação offline. A compatibilidade integral ainda não foi comprovada.** O módulo de teste não foi assinado, carregado ou instalado. O original continua ativo no smartphone.

### O que foi verificado

- Foram examinados os sete módulos que mantêm uma referência ativa a `zlog_common`. Seus CRCs de importação observados correspondem aos do original.
- Os sete módulos contêm 11 descritores de registro identificados pelas chamadas ARM64. Os ponteiros de nomes aparecem nos deslocamentos `0x08`, `0x10`, `0x18` e `0x20`. O ponteiro de operações aparece em `0x28` quando presente.
- Os cinco callbacks encontrados em `zlog_test` têm o identificador KCFI `0xc2a6c845`, igual ao esperado pelo original e pelo candidato no ponto de chamada indireta. Os cinco identificadores KCFI das funções exportadas também coincidem entre original e candidato.
- O candidato compilado possui 32/32 CRCs importados compartilhados iguais. A função de limpeza acrescenta `destroy_workqueue`. A dependência declarada inclui `zlog_exception`.
- Os testes locais sanitizados passaram, incluindo 16.000 ciclos de registro em oito threads.

### Como a ponte funciona

A compilação comum gerou cinco CRCs exportados diferentes. A ponte experimental conserva os CRCs do original nos metadados gerados pelo Kbuild, após conferir a identidade dos arquivos, os descritores e os identificadores KCFI. A comparação do módulo resultante mostrou **5/5 CRCs exportados iguais**. Os bytes das seções executáveis foram conferidos e permaneceram iguais. O build gera `bridge-exports.symvers` com os CRCs da ponte. O `Module.symvers` original do Kbuild conserva os valores anteriores e não deve ser usado para essa variante.

Esses CRCs foram copiados deliberadamente. A igualdade de metadados não prova que os tipos de origem sejam idênticos. Os deslocamentos e KCFI são evidências limitadas. Ainda faltam testes em kernel real, callbacks completos, concorrência e comparação integral dos caminhos de erro. A tabela de símbolos é diagnóstica e o build não dispõe de BTF do fabricante.

### Reproduzir sem alterar o aparelho

Prepare a árvore e a saída de build ARM64 correspondentes. Informe uma tabela diagnóstica de símbolos que identifique `zlog_write_internal` como fornecido por `zlog_exception`. Os módulos originais e dos consumidores devem estar disponíveis localmente. O diretório de saída deve ser novo, absoluto e sem espaços.

~~~sh
python3 -m pip install --target .build/equivalence-deps unicorn==2.1.4 pyelftools==0.33
export PYTHONPATH="$PWD/.build/equivalence-deps"
export KERNEL_SOURCE=/caminho/para/kernel
export KERNEL_OUT=/caminho/para/build
export SYMVERS=/caminho/para/symvers-diagnostico
export STOCK=/caminho/para/zlog_common.ko
export CONSUMERS=/caminho/para/consumidores
export OUT="$PWD/.build/zlog-bridge-new"
export OBJDUMP=llvm-objdump
bash tools/build_zlog_abi_bridge.sh
~~~

O processo exige LLVM, `modprobe`, Python e `pyelftools`. O resultado é experimental. Para testar no aparelho seria necessário planejar a substituição com recuperação verificada e obter autorização específica. O módulo original não oferece saída e tem sete dependentes ativos.

## English

**The offline metadata bridge passed comparison. Full compatibility remains unproven.** The original is still live on the phone. No module was signed, loaded or installed.

Seven live consumers and 11 registration descriptors were inspected. The five observed callbacks in `zlog_test` match the original and candidate indirect-call KCFI identifier. All five exported-function KCFI identifiers also match. The 32 shared import CRCs match using diagnostic symbols, and the candidate declares its `zlog_exception` dependency. Sanitized host tests passed, including 16,000 registration cycles across eight threads.

The bridge explicitly copies the stock export CRCs into generated Kbuild metadata after static checks. The resulting artifact reports 5/5 matching export CRCs. Executable section bytes were checked and remained unchanged. The build writes `bridge-exports.symvers` with the bridged CRCs. The original Kbuild `Module.symvers` retains the earlier values. This is a metadata override, and equality does not establish identical source types or complete ABI. Kernel execution, full callback behavior and scheduling remain unverified. The build lacks the complete vendor symbol table and BTF.

The commands above reproduce the offline build. Device testing would require a verified recovery plan and specific authorization. The original has no exit routine and has seven active holders.
