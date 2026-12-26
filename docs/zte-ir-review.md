# zte_ir · Revisão do candidato / Candidate review

> **Atualização / Update** · [O substituto está ativo e passou nos testes de vínculo e controle / The replacement is live and passed binding and control checks](zte-ir-deployment.md). As notas abaixo registram a etapa anterior / The notes below describe the earlier stage.

[Preparação de imagem / Image preflight](zte-ir-image-preflight.md) · [Dados de validação / Validation data](../validation/zte-ir-review.json) · [Fonte / Source](../drivers/zte_ir/) · [Certificado público / Public certificate](../certificates/coding-br-zte-ir.pem)

## Português

**Estado** · Candidato compilado e assinado localmente. O módulo original continua ativo no aparelho. A transmissão física e o carregamento do candidato ainda não foram testados.

O `zte_ir` fornece o transmissor infravermelho por SPI em `/dev/zte_ir`. Na consulta somente leitura, o dispositivo `spi15.0` estava vinculado ao driver original, sem módulos dependentes ativos. O SHA-256 do arquivo em `vendor_dlkm` coincidiu com o original analisado.

### O que foi verificado

- A fonte reconstrói abertura, fechamento, gravação, configuração de portadora, registro SPI e remoção. Os testes locais exercitam também falhas simuladas e passaram com sanitizadores de memória e comportamento indefinido.
- A rotina ARM64 de gravação do original foi emulada com chamadas do kernel simuladas. Em 89 casos, os bytes enviados ao SPI ou os erros de codificação coincidiram com o candidato. Foram incluídos pulsos nulos, arredondamento, alternância e limites do buffer.
- A comparação revelou que o original ignora bytes finais incompletos e solicita uma transferência SPI mesmo quando não há palavras. O candidato foi ajustado nesses caminhos.
- Os 28 CRCs de importação coincidiram na tabela diagnóstica. Nenhum dos dois módulos exporta símbolos. O candidato contém a marca `reconstruction=Coding-BR` e uma assinatura criptográfica local verificada com o certificado público acima.

### Limites

A tabela completa de símbolos do fabricante e o `vmlinux` não estavam disponíveis. A compilação usou uma versão diferente do compilador, e o texto de `vermagic` difere do original. A tabela de CRCs e a assinatura local não garantem aceitação pelo kernel.

O candidato limita o tamanho da escrita e a frequência da portadora de forma mais restritiva que o original. A emulação cobre o codificador com velocidades positivas selecionadas. Não comprova comportamento de concorrência, temporização real, suspensão, remoção do dispositivo ou equivalência completa da interface.

A chave privada foi mantida fora do repositório em `~/.local/share/nx809j/keys/zte_ir/`. O certificado é autoassinado e sua confiança pelo kernel não foi verificada. Nenhum módulo foi instalado ou carregado nesta revisão.

### Repetir no computador

~~~sh
mkdir -p .build
gcc -std=gnu11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer \
  drivers/zte_ir/tests/host_test.c -o .build/zte-ir-sanitized
UBSAN_OPTIONS=halt_on_error=1 .build/zte-ir-sanitized
PYTHONPATH="$PYTHON_DEPS" python3 tools/zte_ir/stock_write_emulator.py --stock "$STOCK"
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" SYMVERS="$SYMVERS" \
  STOCK="$STOCK" OUT="$NEW_OUT" bash tools/build_zte_ir_review.sh
~~~

`PYTHON_DEPS` deve disponibilizar `unicorn` e `pyelftools`. `STOCK` aponta para o arquivo original local com o SHA-256 registrado na validação. A compilação exige uma árvore ARM64 preparada e a tabela diagnóstica de símbolos. `NEW_OUT` deve ser um diretório novo sem espaços.

O próximo passo para comprovar funcionamento no aparelho é um ensaio autorizado de carregamento e vínculo SPI, seguido de transmissão controlada de um sinal conhecido e medição da forma de onda. Antes disso, verificar a confiança da assinatura e preparar a recuperação do módulo original. Não há validação física concluída.

## English

**Status** · The candidate was built and signed locally. The original remains live on the device. Candidate loading and physical transmission remain untested.

The driver exposes an SPI infrared transmitter through `/dev/zte_ir`. A read-only check found the stock driver bound to `spi15.0`, with no active module holders. The vendor file matched the analyzed stock SHA-256.

Host lifecycle and failure tests passed with sanitizers. Emulation of the stock ARM64 write routine matched the candidate encoder across 89 cases, including rounding, alternating pulses and buffer limits. The candidate now handles trailing bytes and empty SPI transfers like stock in the tested paths. All 28 import CRCs matched using a diagnostic symbol table. Neither module exports symbols.

The candidate has a `reconstruction=Coding-BR` marker and a locally verified signature. The public certificate is self-signed, and kernel trust has not been established. The private key remains outside the repository. The full vendor symbol table and `vmlinux` were unavailable. Compiler and `vermagic` differences remain, and the candidate enforces stricter input size and carrier limits.

The commands above repeat the host checks and build. A separately authorized device test should verify signature acceptance and SPI binding, then measure a known controlled transmission. Runtime timing, concurrency, power transitions and full equivalence remain unverified.
