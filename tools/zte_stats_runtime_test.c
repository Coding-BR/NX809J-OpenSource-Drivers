// SPDX-License-Identifier: GPL-2.0-only
/* Controlled runtime checks for ZTE_TASKSTATS. Queries only our own threads. */
#define ZTE_STATS_PROBE_LIBRARY
#include "zte_stats_probe.c"
#include <limits.h>
#include <pthread.h>
#include <stdlib.h>
#include <sys/syscall.h>

#define WORKERS 3
#define ROUNDS 12

struct sample {
	uint16_t version;
	uint32_t pid, uid, gid;
	uint64_t count, delay, real, virtual_time, utime, stime;
};

static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t condition = PTHREAD_COND_INITIALIZER;
static unsigned int ready;
static int released;
static uint32_t tids[WORKERS];

static void *worker(void *arg)
{
	size_t index = (size_t)arg;
	volatile uint64_t value = 1;
	uint64_t i;
	uint32_t tid = (uint32_t)syscall(SYS_gettid);

	for (i = 0; i < 12000000ULL + index * 4000000ULL; i++)
		value = value * 1664525U + i;
	(void)value;
	pthread_mutex_lock(&lock);
	tids[index] = tid;
	ready++;
	pthread_cond_broadcast(&condition);
	while (!released)
		pthread_cond_wait(&condition, &lock);
	pthread_mutex_unlock(&lock);
	return NULL;
}

static void field(void *dst, const unsigned char *stats, size_t offset, size_t len)
{
	memcpy(dst, stats + offset, len);
}

static int sample(int fd, uint16_t family, uint16_t attr, uint32_t id,
		  unsigned int seq, struct sample *out)
{
	_Alignas(8) unsigned char reply[8192];
	const unsigned char *nested, *stats;
	size_t size, stats_size;
	int length = exchange(fd, family, TASKSTATS_CMD_GET, attr, &id,
			      sizeof(id), seq, reply, sizeof(reply));
	if (length < 0)
		return -1;
	nested = reply_attr(reply, length, attr == TASKSTATS_CMD_ATTR_PID ?
			    TASKSTATS_TYPE_AGGR_PID : TASKSTATS_TYPE_AGGR_TGID, &size);
	if (!nested || !(stats = find_attr(nested, size, TASKSTATS_TYPE_STATS,
					   &stats_size)) || stats_size != 0x160) {
		errno = EPROTO;
		return -1;
	}
	field(&out->version, stats, 0, 2);
	field(&out->pid, stats, 0x80, 4);
	field(&out->uid, stats, 0x78, 4);
	field(&out->gid, stats, 0x7c, 4);
	field(&out->count, stats, 0x10, 8);
	field(&out->delay, stats, 0x18, 8);
	field(&out->real, stats, 0x40, 8);
	field(&out->virtual_time, stats, 0x48, 8);
	field(&out->utime, stats, 0x98, 8);
	field(&out->stime, stats, 0xa0, 8);
	if (out->version != 10 ||
	    (attr == TASKSTATS_CMD_ATTR_PID &&
	     (out->pid != id || out->uid != getuid() || out->gid != getgid()))) {
		errno = EPROTO;
		return -1;
	}
	return 0;
}

/* Registration is always followed by deregistration on the same socket. */
static int listener_ack(int fd, uint16_t family, uint16_t type,
			const char *mask, unsigned int seq)
{
	struct request req = {0};
	struct sockaddr_nl kernel = { .nl_family = AF_NETLINK };
	struct nlattr *attr = (struct nlattr *)req.attrs;
	struct pollfd pfd = { .fd = fd, .events = POLLIN };
	_Alignas(8) unsigned char reply[8192];
	struct nlmsghdr *n;
	struct nlmsgerr *err;
	ssize_t len;
	size_t size = strlen(mask) + 1;
	int ret;

	attr->nla_type = type;
	attr->nla_len = NLA_HDRLEN + size;
	memcpy(req.attrs + NLA_HDRLEN, mask, size);
	req.n.nlmsg_len = NLMSG_HDRLEN + GENL_HDRLEN + NLA_ALIGN(attr->nla_len);
	req.n.nlmsg_type = family;
	req.n.nlmsg_flags = NLM_F_REQUEST | NLM_F_ACK;
	req.n.nlmsg_seq = seq;
	req.g.cmd = TASKSTATS_CMD_GET;
	req.g.version = 1;
	if (sendto(fd, &req, req.n.nlmsg_len, 0,
		   (struct sockaddr *)&kernel, sizeof(kernel)) < 0)
		return -1;
	do {
		ret = poll(&pfd, 1, 3000);
	} while (ret < 0 && errno == EINTR);
	if (ret <= 0) {
		if (!ret)
			errno = ETIMEDOUT;
		return -1;
	}
	len = recv(fd, reply, sizeof(reply), 0);
	if (len < (ssize_t)(NLMSG_HDRLEN + sizeof(*err))) {
		if (len >= 0)
			errno = EPROTO;
		return -1;
	}
	n = (struct nlmsghdr *)reply;
	if (n->nlmsg_type != NLMSG_ERROR || n->nlmsg_seq != seq ||
	    n->nlmsg_len > (unsigned int)len) {
		errno = EPROTO;
		return -1;
	}
	err = (struct nlmsgerr *)(reply + NLMSG_HDRLEN);
	if (err->error) {
		errno = -err->error;
		return -1;
	}
	return 0;
}

static int monotonic(const struct sample *a, const struct sample *b)
{
	return b->count >= a->count && b->delay >= a->delay &&
	       b->real >= a->real && b->virtual_time >= a->virtual_time &&
	       b->utime >= a->utime && b->stime >= a->stime;
}

int main(void)
{
	_Alignas(8) unsigned char reply[8192];
	struct sockaddr_nl local = { .nl_family = AF_NETLINK };
	static const char name[] = "ZTE_TASKSTATS";
	const unsigned char *id;
	uint16_t family;
	uint32_t ids[WORKERS + 1], missing = INT_MAX;
	struct sample previous[WORKERS + 2] = {{0}}, current[WORKERS + 2];
	pthread_t threads[WORKERS];
	unsigned int seq = 1, i, round, created = 0;
	size_t size;
	int fd = -1, len, failed = 0, listener_result, cleanup_result;

	for (i = 0; i < WORKERS; i++) {
		if (pthread_create(&threads[i], NULL, worker, (void *)(size_t)i)) {
			fprintf(stderr, "pthread_create failed\n");
			failed = 1;
			goto cleanup;
		}
		created++;
	}
	pthread_mutex_lock(&lock);
	while (ready < WORKERS)
		pthread_cond_wait(&condition, &lock);
	pthread_mutex_unlock(&lock);
	ids[0] = getpid();
	for (i = 0; i < WORKERS; i++)
		ids[i + 1] = tids[i];
	fd = socket(AF_NETLINK, SOCK_RAW | SOCK_CLOEXEC, NETLINK_GENERIC);
	if (fd < 0 || bind(fd, (struct sockaddr *)&local, sizeof(local)) < 0) {
		perror("netlink socket");
		failed = 1;
		goto cleanup;
	}
	len = exchange(fd, GENL_ID_CTRL, CTRL_CMD_GETFAMILY, CTRL_ATTR_FAMILY_NAME,
		       name, sizeof(name), seq++, reply, sizeof(reply));
	id = len < 0 ? NULL : reply_attr(reply, len, CTRL_ATTR_FAMILY_ID, &size);
	if (!id || size < sizeof(family)) {
		perror("family lookup");
		failed = 1;
		goto cleanup;
	}
	memcpy(&family, id, sizeof(family));
	for (round = 0; round < ROUNDS; round++) {
		uint64_t counts = 0, utime = 0, stime = 0;
		for (i = 0; i <= WORKERS; i++) {
			if (sample(fd, family, TASKSTATS_CMD_ATTR_PID, ids[i], seq++,
				   &current[i]) < 0 ||
			    (round && !monotonic(&previous[i], &current[i]))) {
				fprintf(stderr, "PID sample failed round=%u thread=%u errno=%d\n",
					round, i, errno);
				failed = 1;
				goto cleanup;
			}
			counts += current[i].count;
			utime += current[i].utime;
			stime += current[i].stime;
		}
		if (sample(fd, family, TASKSTATS_CMD_ATTR_TGID, ids[0], seq++,
			   &current[WORKERS + 1]) < 0 ||
		    (round && !monotonic(&previous[WORKERS + 1], &current[WORKERS + 1])) ||
		    current[WORKERS + 1].count < counts ||
		    current[WORKERS + 1].utime < utime ||
		    current[WORKERS + 1].stime < stime) {
			fprintf(stderr, "TGID aggregation failed round=%u errno=%d\n", round, errno);
			failed = 1;
			goto cleanup;
		}
		memcpy(previous, current, sizeof(previous));
	}
	if (exchange(fd, family, TASKSTATS_CMD_GET, TASKSTATS_CMD_ATTR_PID,
		     &missing, sizeof(missing), seq++, reply, sizeof(reply)) >= 0 ||
	    errno != ESRCH) {
		fprintf(stderr, "Missing PID did not return ESRCH\n");
		failed = 1;
	}
	if (exchange(fd, family, TASKSTATS_CMD_GET, TASKSTATS_CMD_ATTR_TGID,
		     &missing, sizeof(missing), seq++, reply, sizeof(reply)) >= 0 ||
	    errno != ESRCH) {
		fprintf(stderr, "Missing TGID did not return ESRCH\n");
		failed = 1;
	}
	/* Invalid mask cannot register a listener. */
	if (listener_ack(fd, family, TASKSTATS_CMD_ATTR_REGISTER_CPUMASK,
			 "invalid", seq++) >= 0 || errno != EINVAL) {
		fprintf(stderr, "Invalid mask did not return EINVAL\n");
		failed = 1;
	}
	listener_result = listener_ack(fd, family, TASKSTATS_CMD_ATTR_REGISTER_CPUMASK,
				       "0", seq++);
	/* Attempt cleanup even if the registration acknowledgement was lost. */
	cleanup_result = listener_ack(fd, family, TASKSTATS_CMD_ATTR_DEREGISTER_CPUMASK,
				      "0", seq++);
	if (cleanup_result < 0)
		cleanup_result = listener_ack(fd, family, TASKSTATS_CMD_ATTR_DEREGISTER_CPUMASK,
					      "0", seq++);
	if (listener_result < 0 || cleanup_result < 0) {
		fprintf(stderr, "Listener registration or cleanup failed\n");
		failed = 1;
	}
	if (!failed)
		printf("PASS %u rounds, %u threads, PID/TGID identity and monotonic counters, "
		       "group aggregation, ESRCH, invalid mask, listener register/deregister\n",
		       ROUNDS, WORKERS + 1);
cleanup:
	if (fd >= 0)
		close(fd);
	pthread_mutex_lock(&lock);
	released = 1;
	pthread_cond_broadcast(&condition);
	pthread_mutex_unlock(&lock);
	for (i = 0; i < created; i++)
		pthread_join(threads[i], NULL);
	return failed;
}
