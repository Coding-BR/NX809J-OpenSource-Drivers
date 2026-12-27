#include <assert.h>
#include <errno.h>
#include <stdio.h>
#include <string.h>
struct entity_idx_table { int entity_idx; const char *entity_label; };
#define ARRAY_SIZE(a) ((int)(sizeof(a)/sizeof((a)[0])))
#include "constants.inc"
#include "functions.inc"
int main(void)
{
    assert(get_id_by_label("IT21") == ENTITY_TYPE_IT_21);
    assert(get_id_by_label("CS24") == ENTITY_TYPE_CS_24);
    assert(get_id_by_label("TG23") == ENTITY_TYPE_TG_23);
    assert(get_id_by_label("unknown") == -EINVAL);
    assert(get_id_by_label("IT2") == ENTITY_TYPE_IT_21);
    puts("PASS: 5 simulated SDCA entity label checks");
}
