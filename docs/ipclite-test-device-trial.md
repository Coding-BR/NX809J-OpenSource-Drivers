# ipclite_test · Ensaio no NX809J / NX809J trial

## Português

O arquivo Coding-BR foi instalado em `vendor_dlkm_a`. O TWRP verificou as partições e o par anterior antes da gravação, conferiu os hashes depois dela e o Android concluiu o boot com SELinux enforcing. O arquivo instalado corresponde ao candidato assinado. O módulo permaneceu ausente de `/sys/module`, como no estado original. O módulo de teste não foi carregado manualmente. A aceitação pelo carregador e o funcionamento do teste continuam sem validação.

## English

The Coding-BR file was installed in `vendor_dlkm_a`. TWRP checked the partitions and previous pair before writing, verified hashes afterward, and Android completed boot with SELinux enforcing. The installed file matches the signed candidate. The module remained absent from `/sys/module`, as in the original state. The test module was not manually loaded. Kernel loader acceptance and test functionality remain unverified.

[Resultado / Result](../validation/ipclite-test-device-result.json) · [Gravação / Write log](../validation/ipclite-test-twrp-write.txt) · [Hashes](../validation/ipclite-test-trial-images.json) · [Pré-verificação / Preflight](ipclite-test-image-preflight.md)
