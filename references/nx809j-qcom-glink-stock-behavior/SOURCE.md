# GLINK · variante de comparação com o original

A variante deriva de [qcom_glink_memshare.c](../../drivers/qcom_glink/qcom_glink_memshare.c), cuja origem é registrada em [Fontes](../nx809j-qcom-glink/SOURCE.md). O [patch](stock-behavior.patch) reproduz a subtração de 32 bits com verificação de sinal observada no módulo original. A variante é exclusiva de análise offline e pode reproduzir a aceitação de endereços ou comprimentos com retorno aritmético. A candidata original do projeto mantém verificações mais restritivas.

This comparison variant reproduces the stock 32-bit subtraction and sign check observed in the binary. It may reproduce address or length wraparound. The existing project candidate retains stricter bounds checks. No device installation.
