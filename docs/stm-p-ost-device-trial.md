# stm_p_ost · Ensaio físico

[Português](#português) · [English](#english)

## Português

**Boot e identidade aprovados.** O `stm_p_ost` Coding-BR está ativo com `stm_core`. A versão é `coding-br-stm-p-ost-1`. O hash do arquivo e o Build ID carregado coincidem com o candidato. O Android concluiu o boot com SELinux enforcing.

O TWRP `3.7.1_16-ZTE-SM88XX` confirmou o slot A, os mapeamentos, tamanhos e alvos desmontados e graváveis. Os hashes das imagens e do par anterior foram conferidos. As duas partições autorizadas foram gravadas e verificadas por leitura. Não foi necessária restauração.

As fontes STM observadas permaneceram sem vínculo. A entrega real de mensagens OST ainda não foi testada. Os dados de rastreamento podem incluir identificadores de processos e horários.

[Resultado pós-boot](../validation/stm-p-ost-device-result.json) · [Reconstrução e testes](stm-p-ost-reconstruction.md) · [Fontes Qualcomm e Linux](../references/qualcomm-stm-p-ost/SOURCE.md).

~~~sh
su -c 'cat /sys/module/stm_p_ost/version'
~~~

## English

**Boot and identity passed.** The Coding-BR module and `stm_core` are live. The file hash and loaded Build ID match the candidate. Android completed boot with SELinux enforcing.

The authorized TWRP write checked target mappings, sizes, writable and unmounted state, and image hashes. Readback matched both test images. No rollback was needed.

Observed STM sources remained unlinked. Physical OST message delivery remains untested. [Post-boot evidence](../validation/stm-p-ost-device-result.json) · [Source references](../references/qualcomm-stm-p-ost/SOURCE.md).
