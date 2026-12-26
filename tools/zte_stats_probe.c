// SPDX-License-Identifier: GPL-2.0-only
/* Read-only Generic Netlink probe for the calling process. */
#include <errno.h>
#include <linux/genetlink.h>
#include <linux/netlink.h>
#include <linux/taskstats.h>
#include <poll.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

struct request {
	struct nlmsghdr n;
	struct genlmsghdr g;
	unsigned char attrs[256];
};

static int exchange(int fd, uint16_t family, uint8_t command, uint16_t type,
		    const void *value, size_t length, unsigned int seq,
		    unsigned char *reply, size_t capacity)
{
	struct request req = {0};
	struct sockaddr_nl kernel = { .nl_family = AF_NETLINK };
	struct pollfd pfd = { .fd = fd, .events = POLLIN };
	struct nlattr *attr = (struct nlattr *)req.attrs;
	ssize_t received;
	int ready;

	if (NLA_HDRLEN + length > sizeof(req.attrs)) {
		errno = E2BIG;
		return -1;
	}
	attr->nla_type = type;
	attr->nla_len = NLA_HDRLEN + length;
	memcpy(req.attrs + NLA_HDRLEN, value, length);
	req.n.nlmsg_len = NLMSG_HDRLEN + GENL_HDRLEN + NLA_ALIGN(attr->nla_len);
	req.n.nlmsg_type = family;
	req.n.nlmsg_flags = NLM_F_REQUEST;
	req.n.nlmsg_seq = seq;
	req.g.cmd = command;
	req.g.version = 1;
	if (sendto(fd, &req, req.n.nlmsg_len, 0,
		   (struct sockaddr *)&kernel, sizeof(kernel)) < 0)
		return -1;
	do {
		ready = poll(&pfd, 1, 3000);
	} while (ready < 0 && errno == EINTR);
	if (ready <= 0) {
		if (!ready)
			errno = ETIMEDOUT;
		return -1;
	}
	received = recv(fd, reply, capacity, 0);
	if (received < (ssize_t)(NLMSG_HDRLEN + GENL_HDRLEN)) {
		if (received >= 0)
			errno = EPROTO;
		return -1;
	}
	{
		struct nlmsghdr *n = (struct nlmsghdr *)reply;
		if (n->nlmsg_seq != seq || n->nlmsg_len > (unsigned int)received ||
		    n->nlmsg_len < NLMSG_HDRLEN + GENL_HDRLEN) {
			errno = EPROTO;
			return -1;
		}
		if (n->nlmsg_type == NLMSG_ERROR) {
			struct nlmsgerr *err = (struct nlmsgerr *)(reply + NLMSG_HDRLEN);
			if (n->nlmsg_len < NLMSG_HDRLEN + sizeof(*err)) {
				errno = EPROTO;
				return -1;
			}
			errno = err->error < 0 ? -err->error : EPROTO;
			return -1;
		}
		return n->nlmsg_len;
	}
}

static const unsigned char *find_attr(const unsigned char *data, size_t length,
				       unsigned int type, size_t *size)
{
	while (length >= NLA_HDRLEN) {
		const struct nlattr *a = (const struct nlattr *)data;
		size_t step;
		if (a->nla_len < NLA_HDRLEN || a->nla_len > length)
			return NULL;
		if ((a->nla_type & NLA_TYPE_MASK) == type) {
			*size = a->nla_len - NLA_HDRLEN;
			return data + NLA_HDRLEN;
		}
		step = NLA_ALIGN(a->nla_len);
		if (step > length)
			return NULL;
		data += step;
		length -= step;
	}
	return NULL;
}

static const unsigned char *reply_attr(const unsigned char *reply, int length,
				       unsigned int type, size_t *size)
{
	size_t offset = NLMSG_HDRLEN + GENL_HDRLEN;
	if (length < (int)offset)
		return NULL;
	return find_attr(reply + offset, (size_t)length - offset, type, size);
}

#ifndef ZTE_STATS_PROBE_LIBRARY
static int query(int fd, uint16_t family, uint16_t attr, unsigned int seq)
{
	_Alignas(8) unsigned char reply[8192];
	const unsigned char *nested, *stats;
	uint32_t pid = getpid(), reported_pid;
	uint16_t version;
	uint64_t cpu_count;
	size_t size, stats_size;
	int length = exchange(fd, family, TASKSTATS_CMD_GET, attr, &pid,
			      sizeof(pid), seq, reply, sizeof(reply));
	if (length < 0)
		return -1;
	nested = reply_attr(reply, length,
			    attr == TASKSTATS_CMD_ATTR_PID ?
			    TASKSTATS_TYPE_AGGR_PID : TASKSTATS_TYPE_AGGR_TGID,
			    &size);
	if (!nested || !(stats = find_attr(nested, size, TASKSTATS_TYPE_STATS,
					   &stats_size)) || stats_size < 0x160) {
		errno = EPROTO;
		return -1;
	}
	memcpy(&version, stats, sizeof(version));
	memcpy(&cpu_count, stats + 0x10, sizeof(cpu_count));
	memcpy(&reported_pid, stats + 0x80, sizeof(reported_pid));
	if (version != 10 || (attr == TASKSTATS_CMD_ATTR_PID && reported_pid != pid)) {
		errno = EPROTO;
		return -1;
	}
	printf("%s version=%u cpu_count=%llu bytes=%zu\n",
	       attr == TASKSTATS_CMD_ATTR_PID ? "PID" : "TGID",
	       version, (unsigned long long)cpu_count, stats_size);
	return 0;
}

int main(void)
{
	_Alignas(8) unsigned char reply[8192];
	struct sockaddr_nl local = { .nl_family = AF_NETLINK };
	static const char name[] = "ZTE_TASKSTATS";
	const unsigned char *id;
	uint16_t family;
	size_t size;
	int fd, length, result = 1;

	fd = socket(AF_NETLINK, SOCK_RAW | SOCK_CLOEXEC, NETLINK_GENERIC);
	if (fd < 0 || bind(fd, (struct sockaddr *)&local, sizeof(local)) < 0) {
		perror("netlink socket");
		if (fd >= 0)
			close(fd);
		return 1;
	}
	length = exchange(fd, GENL_ID_CTRL, CTRL_CMD_GETFAMILY, CTRL_ATTR_FAMILY_NAME,
			  name, sizeof(name), 1, reply, sizeof(reply));
	if (length < 0) {
		perror("family lookup");
		goto done;
	}
	id = reply_attr(reply, length, CTRL_ATTR_FAMILY_ID, &size);
	if (!id || size < sizeof(family)) {
		fprintf(stderr, "Invalid family response\n");
		goto done;
	}
	memcpy(&family, id, sizeof(family));
	printf("ZTE_TASKSTATS family=%u\n", family);
	if (query(fd, family, TASKSTATS_CMD_ATTR_PID, 2) < 0) {
		perror("PID query");
		goto done;
	}
	if (query(fd, family, TASKSTATS_CMD_ATTR_TGID, 3) < 0) {
		perror("TGID query");
		goto done;
	}
	result = 0;
done:
	close(fd);
	return result;
}
#endif
