# btfm_slim_codec sources / Fontes

The [source manifest](sources.json) records each file, revision, license, hash and origin. / O manifesto registra cada arquivo, revisão, licença, hash e origem.

The three C files and most headers came from the preserved local NX809J vendor tree. They matched the [public NX809J tree](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/tree/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/bt-kernel). The local original `btfm_slim.h` lacks one declaration. The candidate uses the public header, which adds the declaration of `slim_stream_unprepare_disconnect_port`. The original kernel implementation and authoritative declaration were not available in the local source. Review this ABI before any trial.

Os três arquivos C e a maioria dos cabeçalhos vieram da árvore local preservada. O cabeçalho local `btfm_slim.h` não declara uma função usada pelo driver. O candidato usa o cabeçalho público, que acrescenta a declaração de `slim_stream_unprepare_disconnect_port`. A implementação e a declaração originais do kernel ainda precisam ser confirmadas.

O candidato acrescenta identificação Coding-BR ao arquivo principal. A comparação utiliza um mapa explícito de dois nomes gerados pelo compilador. Os objetos correspondentes e as relocações foram comparados. / The candidate adds Coding-BR metadata to the main file. The comparison maps two compiler-generated symbol names and checks their object contents and relocations.
