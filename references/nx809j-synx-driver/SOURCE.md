# synx-driver · Fontes / Sources

## Português

A fonte completa do Synx não estava no pacote local NX809J. A base dos cabeçalhos e da lista de objetos veio do [CodeLinaro](https://git.codelinaro.org/clo/la/platform/vendor/opensource/synx-kernel/-/tree/ddac69c78e301eff72591a928d529c2e9d549723). Foram comparadas revisões públicas do histórico com o módulo original coletado. As sete unidades C selecionadas vêm de revisões diferentes. O [manifesto](sources.json) registra o endereço, a revisão e os hashes de cada arquivo.

Foi incluído `linux/of.h` em `synx.c` para declarar as funções de árvore de dispositivos usadas pela fonte. A [alteração](of-include.patch) preserva o restante do arquivo. Os avisos de licença foram mantidos.

## English

The complete Synx source was absent from the local NX809J package. The headers and object list are based on [CodeLinaro](https://git.codelinaro.org/clo/la/platform/vendor/opensource/synx-kernel/-/tree/ddac69c78e301eff72591a928d529c2e9d549723). Public revisions were compared with the captured original module. The seven selected C units come from different revisions. The [manifest](sources.json) records each file's URL, revision and hashes.

The `linux/of.h` include was added to `synx.c` to declare device-tree functions used by the source. The [patch](of-include.patch) preserves the rest of the file. Original license notices were retained.
