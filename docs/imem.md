# NX809J IMEM · Validação com Magisk

> A sonda foi removida do Magisk e descarregada em 26 de dezembro de 2026. O [IMEM completo](imem-deployment-result.md) permanece ativo. Os resultados abaixo são históricos.

O módulo experimental `nx809j_imem_probe` lê o identificador da placa e os dados da memória DDR pelo IMEM. Executa em paralelo ao `zte_imem_info` original. O serviço do Magisk espera a inicialização do Android e compara as leituras dos dois módulos.

**Escopo** · Fonte e evidências de um único aparelho. Este repositório não contém ZIP instalável, binário do kernel, chave privada ou imagens da ROM.

## Resultado observado

| Item | Evidência |
| --- | --- |
| Ambiente | NX809J, Android 16 userdebug, Magisk 31.1 |
| Kernel ARM64 | `6.12.23-android16-5-gf1bdb13583da-ab13761046-4k` |
| Após reinicialização | Ambos os módulos ativos, serviço OK e Build ID confirmado |
| Leituras | Placa 3 e SAMSUNG-NA-NA-16GB-LPDDR5 nas quatro interfaces de cada campo |
| Ensaio curto anterior | 960 leituras sequenciais em 120 ciclos e 200 concorrentes sem divergência |
| Build ID da variante | `8499e2d74724de591df6a5b9b9264b0f69da9ef4` |
| SHA-256 do módulo assinado | `b228d141b6ab4f7f081ca31b29e2c172c9fb3137300f6b0a02a9ecb977f422b0` |

[Resultado da revalidação](../validation/imem.txt) · [Código do driver](../drivers/nx809j_imem_probe/nx809j_imem_probe.c) · [Serviço testado](../magisk/nx809j_imem_probe/service.sh)

O ensaio não substituiu o original, não exporta `request_board_id` e não certifica outros kernels, estabilidade prolongada ou compatibilidade AVB. O certificado público identifica a assinatura do projeto. A verificação do arquivo instalado usa o hash conhecido e o Build ID em execução. O log sozinho não demonstra que houve uma nova inicialização.

## Repetir a validação

Com a instalação de referência já ativa, Python 3 e ADB com shell root, execute `python3 tools/validate_imem.py`. O script só lê dados. Use ADB para indicar o caminho do executável e ANDROID_SERIAL para selecionar o aparelho. Um novo build pode ter outra identidade e falhar nesta comparação.

O teste local simula hardware e falhas de criação das interfaces. Execute na raiz do repositório.

```sh
clang -O2 -Wall -Wextra -Werror -Wno-unused-parameter drivers/nx809j_imem_probe/tests/host_test.c -o host-test
./host-test
```

## Compilação e limites

Com uma árvore ARM64 configurada e compilada para o destino, símbolos de versão correspondentes e ferramentas LLVM disponíveis, a entrada Kbuild é `make -C "$KDIR" M="$PWD/drivers/nx809j_imem_probe" ARCH=arm64 LLVM=1 modules`. Essa é uma orientação de compilação. O experimento utilizou Clang 18 e CRCs diagnósticos derivados de módulos do aparelho. O ambiente completo do fabricante não foi reproduzido.

O serviço publicado exige o hash exato da versão testada. Se uma tentativa interrompida deixar o diretório pending, o serviço para antes de nova carga. Revisar os logs antes de qualquer intervenção. Para desativar a instalação existente, desabilitar o módulo no Magisk e reiniciar.

## Origem

Variante adaptada da reconstrução [Coding-BR/zte-kernel-nx809j-drivers](https://github.com/Coding-BR/zte-kernel-nx809j-drivers). O driver declara GPL-2.0-only. Ver [licença](../LICENSE).
