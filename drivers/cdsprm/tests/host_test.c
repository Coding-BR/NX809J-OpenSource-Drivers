#include <assert.h>
#include <stdbool.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
struct seq_file { char text[160]; };
static int result, calls;
static int cdsprm_sysmon_dcvs_clients_votes(void *info, bool log)
{ assert(!info && log); ++calls; return result; }
static void seq_puts(struct seq_file *s, const char *text)
{ snprintf(s->text, sizeof(s->text), "%s", text); }
static void seq_printf(struct seq_file *s, const char *fmt, ...)
{ va_list args; va_start(args, fmt); vsnprintf(s->text, sizeof(s->text), fmt, args); va_end(args); }
#include "functions.inc"
int main(void)
{
    struct seq_file s = {{0}};
    assert(dcvs_clients_show(&s, NULL) == 0);
    assert(calls == 1 && strstr(s.text, "Check kernel log"));
    result = -5;
    assert(dcvs_clients_show(&s, NULL) == 0);
    assert(calls == 2 && strstr(s.text, "Error : -5"));
    puts("PASS: 4 simulated CDSP DCVS reporting checks");
}
