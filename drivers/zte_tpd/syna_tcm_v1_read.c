// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

#define TCM_V1_MARKER 0xa5
#define TCM_V1_ERR_INVAL 241
#define TCM_V1_ERR_MESSAGE 242
#define TCM_V1_ERR_READ 245

/*
 * A transport may return a byte count or zero on success. The v1 protocol
 * checks the marker and returns zero to its caller in either case.
 */
int syna_tcm_v1_read(struct tcm_dev *tcm, unsigned int length, u8 *data,
		     unsigned int capacity)
{
	struct tcm_transport_overlay *transport;
	int ret;

	if (!data || !tcm)
		return -TCM_V1_ERR_INVAL;
	if (!length)
		return 0;
	if (length > capacity)
		return -TCM_V1_ERR_INVAL;
	if (tcm->max_read_size && length > tcm->max_read_size)
		return -TCM_V1_ERR_INVAL;
	transport = tcm->transport;
	if (!transport)
		return -TCM_V1_ERR_INVAL;
	if (!transport->read)
		return -TCM_V1_ERR_READ;
	ret = transport->read((struct tcm_hw_platform *)transport, data, length);
	if (ret < 0)
		return ret;
	return data[0] == TCM_V1_MARKER ? 0 : -TCM_V1_ERR_MESSAGE;
}
