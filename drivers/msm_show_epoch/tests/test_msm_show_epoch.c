// SPDX-License-Identifier: GPL-2.0-only
#define MSM_SHOW_EPOCH_HOST_TEST
#include "../msm_show_epoch.c"
#include <assert.h>
#include <errno.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>

static int fail_suspend, fail_resume, suspend_calls, resume_calls;
static void (*suspend_cb)(void *, u64, u64);
static void (*resume_cb)(void *, u64);
static char logbuf[1024];

int register_trace_android_vh_show_suspend_epoch_val(
	void (*cb)(void *, u64, u64), void *data)
{
	assert(!data);
	suspend_calls++;
	if (fail_suspend)
		return -ENOMEM;
	suspend_cb = cb;
	return 0;
}

int register_trace_android_vh_show_resume_epoch_val(
	void (*cb)(void *, u64), void *data)
{
	assert(!data);
	resume_calls++;
	if (fail_resume)
		return -EEXIST;
	resume_cb = cb;
	return 0;
}

void test_log(const char *fmt, ...)
{
	va_list args;
	size_t used = strlen(logbuf);
	va_start(args, fmt);
	vsnprintf(logbuf + used, sizeof(logbuf) - used, fmt, args);
	va_end(args);
}

static void reset(void)
{
	fail_suspend = fail_resume = suspend_calls = resume_calls = 0;
	suspend_cb = NULL;
	resume_cb = NULL;
	logbuf[0] = 0;
}

int main(void)
{
	reset();
	assert(msm_show_epoch_init() == 0);
	assert(suspend_calls == 1 && resume_calls == 1);
	assert(suspend_cb && resume_cb);
	suspend_cb(NULL, 123, 456);
	resume_cb(NULL, 789);
	assert(strstr(logbuf, "suspend ns:              123      suspend cycles:              456"));
	assert(strstr(logbuf, "resume cycles:              789"));

	reset();
	fail_suspend = 1;
	assert(msm_show_epoch_init() == -ENOMEM);
	assert(suspend_calls == 1 && resume_calls == 0 && !suspend_cb && !resume_cb);
	assert(strstr(logbuf, "suspend hook registration failed"));

	reset();
	fail_resume = 1;
	assert(msm_show_epoch_init() == 0);
	assert(suspend_cb && !resume_cb);
	assert(strstr(logbuf, "suspend hook remains active"));
	suspend_cb(NULL, 0, UINT64_MAX);
	assert(strstr(logbuf, "18446744073709551615"));

	puts("msm_show_epoch: 3 host scenarios passed");
	return 0;
}
