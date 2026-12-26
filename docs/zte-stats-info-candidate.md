# zte_stats_info · Candidato / Candidate

> **Atualização / Update** O substituto está ativo e passou nas consultas PID/TGID. As notas abaixo registram a preparação anterior. / The replacement is live and passed PID/TGID queries. The notes below describe the earlier preparation. [Resultado / Result](zte-stats-info-deployment.md).

[Registro de validação / Validation record](../validation/zte-stats-info-candidate.json) · [Fonte / Source](../drivers/zte_stats_info/) · [Certificado / Certificate](../validation/certificates/coding-br-stats-info.pem)

[Preparação do teste / Test preparation](zte-stats-info-image-preflight.md)

## Português

O candidato ARM64 foi compilado e assinado localmente como **Coding-BR**. A assinatura PKCS#7 foi verificada com o certificado público do projeto. O módulo original continua ativo no NX809J. O candidato ainda não foi instalado ou executado no kernel.

O driver oferece estatísticas de tarefas por uma família Generic Netlink chamada `ZTE_TASKSTATS`. A análise do original examinou a inicialização, o registro de ouvintes, a leitura de máscaras de CPU, a criação de respostas e as consultas por PID e TGID. O manipulador de cgroup observado retorna zero sem produzir uma resposta de estatísticas.

### Correções e testes

- A máscara de ouvintes usa até 32 bits, como no caminho observado do original. O limite evita escrever além da variável local em sistemas com mais CPUs.
- A estrutura de resposta mantém os 352 bytes e os deslocamentos verificados. Sua representação aceita alinhamento de 4 bytes em mensagens Netlink.
- Os testes locais passaram com Clang e com AddressSanitizer e UndefinedBehaviorSanitizer. A simulação inclui consultas, registro, falhas de alocação e uma máscara fora do limite.
- A compilação ARM64 terminou. Os 45 CRCs de versões de símbolos coincidiram com o original. A tabela usada na compilação é diagnóstica e contém tipos de exportação provisórios.
- A assinatura foi verificada com OpenSSL. O certificado identifica a chave local Coding-BR e não estabelece confiança OEM.

Para repetir o teste local na raiz do repositório

```sh
mkdir -p .build/stats-review
gcc -std=gnu11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer \
  drivers/zte_stats_info/tests/host_test.c -o .build/stats-review/host-sanitized
UBSAN_OPTIONS=halt_on_error=1 .build/stats-review/host-sanitized
```

### Limites

O teste em espaço de usuário simula as primitivas do kernel. A compilação não dispõe do `Module.symvers` completo nem de `vmlinux` para BTF. A equivalência integral de ABI e comportamento segue sem comprovação. O módulo não oferece rotina de saída, como o original observado. Antes de qualquer substituição, é necessário preparar e verificar a recuperação e obter autorização específica para gravar no aparelho.

O arquivo assinado e a chave privada ficam apenas no computador. O registro público contém os hashes e o certificado público.

## English

The ARM64 candidate was built and signed locally as **Coding-BR**. Its PKCS#7 signature was verified using the project's public certificate. The original remains live on the NX809J. The candidate has not been installed or run in the kernel.

The driver provides task statistics through the `ZTE_TASKSTATS` Generic Netlink family. Analysis covered initialization, listener registration, CPU mask parsing, reply construction, and PID and TGID queries. The observed cgroup handler returns zero without producing a statistics reply.

The listener mask is bounded to 32 bits, matching the observed stock path and preventing writes beyond the local variable on systems with more CPUs. The 352-byte response layout and field offsets are checked, and the representation accepts 4-byte Netlink alignment. Host tests passed with Clang and with AddressSanitizer and UndefinedBehaviorSanitizer. The ARM64 build passed, all 45 symbol-version CRCs matched the original, and OpenSSL verified the signature.

The symbol table is diagnostic and uses provisional export types. The build lacks a complete `Module.symvers` and `vmlinux` for BTF. Host tests simulate kernel primitives. Full ABI and behavioral equivalence remain unproven. The module has no exit routine, as observed in the original. Any replacement requires a verified recovery plan and specific authorization to write to the device.

The signed module and private key remain on the computer. The public record contains hashes and the public certificate.
