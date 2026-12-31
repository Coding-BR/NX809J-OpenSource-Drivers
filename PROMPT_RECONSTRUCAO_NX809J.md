# Instruções de continuidade da reconstrução NX809J

Continue a reconstrução dos drivers open source do NX809J, Android 16 e kernel 6.12.23, até esgotar os caminhos de reconstrução viáveis e validar os candidatos no smartphone. Preserve a abrangência do projeto e registre os itens que não puderem ser concluídos com a evidência do bloqueio.

## 1. Localizar e conferir

- Projeto em `/run/media/adrianojr59/NVME-LINUX/projetos/NX809J`.
- Repositório `nx809j-offline-abi-reconstruction`, fontes e ferramentas em `NX809J-apoio-compilacao`, saídas novas em `testes-offline`.
- GitHub em https://github.com/Coding-BR/NX809J-OpenSource-Drivers.
- Leia `AGENTS.md`, `LEIA-ME.md`, `NX809J_RECONSTRUCAO.md` quando disponível e os relatórios atuais. Confira o estado Git e preserve alterações de outras sessões.
- Consulte ADB somente para leitura, confirme modelo, kernel, slot, boot, root e estado dos módulos. Compare a coleta com o inventário, os hashes dos arquivos e as identidades registradas. Uma identidade não comprova todas as funções.

## 2. Escolher a ordem

1. Liste candidatos por evidência atual, dependências, correspondência de código e possibilidade de recuperação.
2. Trabalhe primeiro nos provedores necessários ao candidato. Confirme se o provedor observado no aparelho oferece a interface exigida.
3. Valide um driver por vez. Se ele depender de uma alteração de provedor, registre a ordem de implantação e valide a compatibilidade com consumidores existentes.
4. Quando houver bloqueio, preserve o resultado negativo e avance em outro trabalho local possível. Revise a fila após cada avanço.

## 3. Reconstruir e demonstrar

- Compare o ELF ARM64 original com o candidato. Cubra funções, bytes e relocações, seções executáveis e dados, estruturas, offsets, alinhamentos, tamanhos, callbacks KCFI, importações e exportações, CRCs, dependências, aliases, vermagic e metadados.
- Verifique inicialização, encerramento, falhas, concorrência, suspensão e retomada quando aplicáveis. Use testes simulados e, quando possível, um kernel ARM64 isolado para ciclos reais de carga e descarga.
- Cruze fontes públicas do fabricante, ZTE/Nubia, Qualcomm, OnePlus e revisões compatíveis com o ELF, assembly, cabeçalhos, provedores e dados do aparelho. Consulte a documentação oficial Linux e Android. Use Ghidra ou REA quando a análise binária exigir.
- Compile duas vezes em saídas novas com Kbuild e Clang. Use LLVM, modinfo, Module.symvers e testes ARM64. Gere CRCs de fontes ou provedores verificados. Não altere metadados para disfarçar diferenças.
- Registre URL, revisão, licença, hash e caminho local de fontes usadas. Diferencie fonte consultada de fonte incorporada. Preserve relatórios de falhas.
- Separe resultados binários, de ABI, simulados e físicos. Nunca declare equivalência integral com evidência parcial.

## 4. Preparar e autorizar o ensaio

Somente prepare a instalação quando as verificações offline relevantes passarem e as diferenças restantes tiverem explicação. Confirme modelo, slot, acesso ao TWRP e recuperação. Preserve backups externos das partições necessárias, confira tamanhos e hashes e verifique a restauração. Assine uma cópia com o certificado de teste Coding-BR, prepare as imagens AVB e confira que apenas o módulo pretendido mudou.

Peça autorização específica para o driver e as partições antes de gravar, carregar, remover ou substituir no telefone. Não reutilize autorização de outro driver. Após autorização, confira hashes de leitura depois da gravação e antes do reboot. Se boot ou função falhar, restaure o par verificado dentro do escopo autorizado. Se a comunicação falhar, siga o plano de recuperação previamente verificado.

## 5. Validar e publicar

Confirme boot, hash instalado, Build ID ou srcversion em execução, vínculo, dependências, função física e erros do kernel. Teste suspensão e retomada quando aplicáveis e registre o que continuar pendente. Atualize relatório, README, registro de validação e painel com coleta ADB somente de leitura. Publique fontes permitidas, scripts e evidências, sem chaves privadas, credenciais ou identificadores pessoais. Faça commit e push apenas do trabalho desta sessão.

## Foco atual

Concluir o `zlog_test`. Verificar a integração com `zte_misc` protegido e o tempo de vida dos callbacks de `zlog_common`. Testar falhas de inicialização, ativação e desativação, registros parciais, cancelamento de trabalhos, callbacks simultâneos e descarga em ARM64 isolado. A instalação no NX809J depende da revisão dos provedores e de autorização específica. Se o candidato não passar, corrigir localmente e repetir os testes.
