# cdsprm · Fontes / Sources

## Português

Base GPL-2.0-only do [kernel Xiaomi SM8750](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/soc/qcom/cdsprm.c), revisão `e3790eee85fb8ebee9df53b6fe198980b5a76467`. SHA-256 do C original `81b6a8acc0a62c1a5a86d358a734751999808f68e898bb337c361318ced86f1a`.

Os cabeçalhos GPL-2.0-only da mesma revisão são [cdsprm.h](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/soc/qcom/cdsprm.h) `0ed6624f2f7a8e158bed0382ad7fa494a19505eba05409cb6e19318903a0c556`, [cdsprm_cxlimit.h](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/soc/qcom/cdsprm_cxlimit.h) `cee499d8717168499282196ea5578149c55b3825a6e70686b8d767e09a430244` e [cdsprm_dcvs_clients_votes.h](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/soc/qcom/cdsprm_dcvs_clients_votes.h) `31cb120e0a87327f46a97637de6063a2b852aa83333851ec3d74a989bbf8d741`.

O [patch](../../drivers/cdsprm/reconstruction.patch) acrescenta a interface `/proc/dcvs_clients` observada no módulo NX809J, além dos metadados Coding-BR. A tabela de operações, a criação e a remoção foram inferidas das relocações, chamadas e textos do binário original. A comparação offline normalizada confirma as seções examinadas. Os nomes internos dos símbolos de alocação foram mapeados em [symbol-map.json](../../drivers/cdsprm/symbol-map.json).

## English

The GPL-2.0-only base is from the [Xiaomi SM8750 kernel](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/soc/qcom/cdsprm.c), revision `e3790eee85fb8ebee9df53b6fe198980b5a76467`. Original C SHA-256 `81b6a8acc0a62c1a5a86d358a734751999808f68e898bb337c361318ced86f1a`.

The three GPL-2.0-only headers from the same revision are linked above with their SHA-256 hashes. The [patch](../../drivers/cdsprm/reconstruction.patch) adds the NX809J `/proc/dcvs_clients` interface and Coding-BR metadata. The operations table, creation and removal were inferred from the original binary's relocations, calls and strings. The offline normalized comparison matches the examined sections. Internal allocation-tag symbols are mapped in [symbol-map.json](../../drivers/cdsprm/symbol-map.json).
