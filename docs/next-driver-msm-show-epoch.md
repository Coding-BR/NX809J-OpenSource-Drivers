# Próximo candidato · msm_show_epoch

**Avaliação inicial concluída.** Consulte a [reconstrução local](msm-show-epoch-reconstruction.md) para os testes e limites atuais. **Recomendação para análise e reconstrução local.** O módulo original está ativo no NX809J. Nenhuma alteração foi feita no aparelho durante esta avaliação.

## Evidências

- Arquivo original de 12.248 bytes, SHA-256 `032896f798ffba7901c8f0da185be5d7d6d23420a673cb998566b30082cd5b82`.
- Cinco versões importadas, incluindo `module_layout`. Duas correspondem aos tracepoints de suspensão e retomada, uma a `tracepoint_probe_register` e uma a `_printk`. Os CRCs coincidem com os símbolos da árvore de diagnóstico preparada.
- Nenhum símbolo exportado foi encontrado na tabela ELF. O campo `depends` está vazio. O aparelho informou estado `live`, sem módulos em `holders`, e a marca `[permanent]` em `/proc/modules`.
- A desmontagem mostra duas funções de callback que registram mensagens de suspensão e retomada. A inicialização registra os dois tracepoints e retorna zero. O binário não oferece `cleanup_module`.

## Referência pública

O [fonte Qualcomm no kernel MSM da Android](https://android.googlesource.com/kernel/msm/+/refs/heads/android-msm-p11-5.15-tm-wear-kr3-dr-p11/drivers/soc/qcom/msm_show_epoch.c) tem licença GPL-2.0-only e registra os mesmos dois hooks. O blob consultado é `8e08dbc01543b9d4eca91743dee6dfd8159434c1`. A [definição dos hooks](https://android.googlesource.com/kernel/msm/+/refs/heads/android-msm-p11-5.15-tm-wear-kr3-dr-p11/include/trace/hooks/epoch.h) e o cabeçalho da árvore local ajudam a conferir as assinaturas dos callbacks.

A referência é de outra versão do kernel. A correspondência dos pontos de entrada e das mensagens ainda precisa ser testada em um candidato compilado para 6.12.23.

## Cuidados

O driver registra callbacks no kernel. O original é permanente e a referência não desfaz o primeiro registro se o segundo falhar. A reconstrução deve tratar falhas parciais e verificar a disponibilidade e os CRCs das APIs de limpeza antes de escolher a estratégia de remoção. Não tentar descarregar o original em execução. Um ensaio de substituição futuro exigirá recuperação disponível e autorização específica para gravar as partições.

## Comparação de alternativas

- `governor_msm_adreno_ro` tem quatro importações com versão, mas registra um governador de frequência da GPU. A alteração pode afetar desempenho e energia.
- `stub_dlkm` tem cinco importações com versão e participa do subsistema de áudio. O aparelho informou uma referência de uso.
- `qti_thermal_vendor_hooks` tem cinco importações com versão e registra um hook térmico. A relação com a gestão térmica aumenta o impacto de uma falha.

A próxima etapa recomendada é compilar e comparar `msm_show_epoch` localmente, com testes de registro, falha parcial e callbacks. A instalação e a equivalência física continuam pendentes.
