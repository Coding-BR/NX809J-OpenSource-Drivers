// SPDX-License-Identifier: GPL-2.0-only
#include <linux/unaligned.h>
#include "syna_tcm_buf_alloc_impl.h"

extern int syna_tcm_v1_parse_idinfo(struct tcm_dev *tcm, const void *data,
                                    unsigned int capacity, unsigned int length);
/* Drain an invalid continued message without dispatching its contents. */
static __always_inline int syna_tcm_v1_discard_message(struct tcm_dev *tcm)
{
  struct tcm_hw_platform *platform = (void *)tcm->transport;
  struct device *device;
  u32 length = tcm->max_read_size ? tcm->max_read_size : 64;
  u8 *data;
  unsigned int attempt;

  if (length > INT_MAX - 1 || !platform || !platform->read)
    return -242;
  device = syna_request_managed_device();
  if (!device)
    return -242;
  data = devm_kmalloc(device, length + 1, GFP_KERNEL | __GFP_ZERO);
  if (!data)
    return -242;

  for (attempt = 0; attempt < 100; attempt++) {
    if (platform->read(platform, data, length) < 0 || !data[1])
      break;
    usleep_range(1000, 2000);
  }
  device = syna_request_managed_device();
  if (device)
    devm_kfree(device, data);
  return -242;
}

/* Grow the message buffer while preserving its already received header. */
static __always_inline int syna_tcm_v1_grow_message(struct tcm_buffer *buf,
                                                    u32 size)
{
  struct device *device;
  u8 *old_data = buf->data;
  u8 *new_data;

  if (size <= buf->buf_size)
    return 0;
  device = syna_request_managed_device();
  new_data = device && size <= INT_MAX ?
             devm_kmalloc(device, size, GFP_KERNEL | __GFP_ZERO) : NULL;
  if (!new_data || !old_data) {
    device = syna_request_managed_device();
    if (device) {
      if (new_data)
        devm_kfree(device, new_data);
      if (old_data)
        devm_kfree(device, old_data);
    }
    buf->data = NULL;
    buf->buf_size = 0;
    return -243;
  }
  memcpy(new_data, old_data, buf->buf_size);
  device = syna_request_managed_device();
  if (device)
    devm_kfree(device, old_data);
  buf->data = new_data;
  buf->buf_size = size;
  return 0;
}

/* Restore the wire header and capture optional prediction fields. */
static __always_inline int syna_tcm_v1_finish_header(struct tcm_dev *tcm)
{
  struct tcm_buffer *buf = &tcm->message_buf;
  u32 length = tcm->continuation_size;
  int ret = 0;

  mutex_lock((struct mutex *)buf->mutex);
  buf->lock_depth++;
  if (!buf->data || buf->buf_size < 4) {
    ret = -241;
    goto unlock;
  }
  buf->data[0] = 0xa5;
  buf->data[1] = tcm->status_code;
  put_unaligned_le16((u16)length, buf->data + 2);
unlock:
  syna_tcm_buf_unlock(buf);
  if (ret || tcm->prediction_flag != 1 || !length)
    return ret;

  mutex_lock((struct mutex *)buf->mutex);
  buf->lock_depth++;
  if (buf->data && buf->buf_size >= 7 && length <= buf->buf_size - 7) {
    tcm->prediction_marker = get_unaligned_le16(buf->data + length + 5);
    /* The optional byte follows the two-byte prediction marker. */
    if (tcm->marker_byte_enabled == 1 && length < buf->buf_size - 7)
      tcm->marker_byte = buf->data[length + 7];
  }
  syna_tcm_buf_unlock(buf);
  return 0;
}

static __always_inline int syna_tcm_v1_duplicate_message(struct tcm_dev *tcm)
{
  struct tcm_data_duplicator_slot *slot = &tcm->data_duplicators[tcm->status_code];
  struct tcm_buffer *buf = &tcm->message_buf;
  int ret = 0;

  if (!slot->callback)
    return 0;
  mutex_lock((struct mutex *)buf->mutex);
  buf->lock_depth++;
  if (!buf->data || buf->buf_size < 4 ||
      tcm->continuation_size > buf->buf_size - 4)
    ret = -241;
  else
    slot->callback(tcm->status_code, buf->data + 4, tcm->continuation_size,
                   slot->callback_data);
  syna_tcm_buf_unlock(buf);
  return ret;
}

/* Read continuation frames while the caller holds the message buffer lock. */
static __always_inline int syna_tcm_v1_read_continuations(struct tcm_dev *tcm,
                                                         u32 total, u32 remaining,
                                                         u32 wire_left)
{
  struct tcm_buffer *message = &tcm->message_buf;
  struct tcm_buffer *scratch = &tcm->buffer_02d0;
  struct tcm_transport_overlay *transport = tcm->transport;
  u32 chunk = tcm->max_read_size ? tcm->max_read_size : total;
  u32 offset = tcm->continuation_size - remaining + 4;
  u32 count, index, failures = 0;
  u8 last_status = 0xff;
  int ret = 0;

  if (transport->chunk_enabled == 1) {
    u32 unit = transport->chunk_unit;
    chunk = unit ? chunk / unit * unit : 0;
  }
  if (chunk < 3 || !message->data || offset > message->buf_size)
    return -241;
  count = total ? 1 + (total - 1) / chunk : 1;
  mutex_lock((struct mutex *)scratch->mutex);
  scratch->lock_depth++;

  for (index = 0; index < count; index++) {
    u32 amount = wire_left <= chunk ? wire_left : chunk - 2;
    u32 read_size;

    if (amount == 1) {
      if (!wire_left || offset >= message->buf_size) {
        ret = -EINVAL;
        break;
      }
      message->data[offset++] = 0x5a;
      wire_left--;
      continue;
    }
    if (index + 1 == count && (transport->chunk_enabled & 1) &&
        amount > transport->chunk_limit) {
      u32 unit = transport->chunk_unit;
      u32 aligned = unit ? amount / unit * unit : 0;
      if (aligned < 2) {
        ret = -EINVAL;
        break;
      }
      amount = aligned - 2;
      if (amount != wire_left)
        count++;
    }
    if (amount > wire_left || amount > U32_MAX - 2 ||
        offset > message->buf_size || amount > message->buf_size - offset) {
      ret = -EINVAL;
      break;
    }
    read_size = amount + 2;
    if (read_size > scratch->buf_size) {
      ret = syna_tcm_buf_alloc_impl(scratch, read_size);
      if (ret < 0)
        break;
    } else if (!scratch->data) {
      ret = -243;
      break;
    }
    memset(scratch->data, 0, scratch->buf_size);
    scratch->data_length = 0;
    while (1) {
      if ((int)tcm->timing_0210 > 0 && (int)tcm->timing_0214 > 0)
        usleep_range_state(tcm->timing_0210,
                           max(tcm->timing_0210, tcm->timing_0214),
                           TASK_UNINTERRUPTIBLE);
      ret = syna_tcm_v1_read(tcm, read_size, scratch->data, scratch->buf_size);
      if (ret >= 0) {
        scratch->data_length = read_size;
        last_status = scratch->data[1];
        if (last_status == 3)
          break;
      }
      if (++failures >= 5) {
        /* Stock retains the previous status across failed reads. */
        if (last_status == 3)
          break;
        ret = -242;
        goto unlock_scratch;
      }
    }
    memcpy(message->data + offset, scratch->data + 2, amount);
    offset += amount;
    wire_left -= amount;
    ret = 0;
  }
  if (!ret)
    message->data_length = offset;
unlock_scratch:
  syna_tcm_buf_unlock(scratch);
  return ret;
}

/* Copy a complete message into a report or response buffer under its lock. */
static __always_inline bool syna_tcm_v1_copy_message(struct tcm_dev *tcm,
                                                     struct tcm_buffer *dest)
{
  struct tcm_buffer *message = &tcm->message_buf;
  u32 length = tcm->continuation_size;
  bool copied = false;

  mutex_lock((struct mutex *)dest->mutex);
  dest->lock_depth++;
  if (syna_tcm_buf_alloc_impl(dest, length) < 0)
    goto unlock_dest;

  mutex_lock((struct mutex *)message->mutex);
  message->lock_depth++;
  if (dest->data && message->data && message->buf_size >= 4 &&
      length <= message->buf_size - 4 && length <= dest->buf_size) {
    memcpy(dest->data, message->data + 4, length);
    dest->data_length = length;
    copied = true;
  }
  syna_tcm_buf_unlock(message);
unlock_dest:
  syna_tcm_buf_unlock(dest);
  return copied;
}

static __always_inline void syna_tcm_v1_complete_command(struct tcm_dev *tcm)
{
  if (!completion_done(&tcm->command_completion))
    complete(&tcm->command_completion);
}

/* Deliver reports and responses after the wire header has been restored. */
static __always_inline void syna_tcm_v1_dispatch(struct tcm_dev *tcm)
{
  u8 status = tcm->status_code;
  u32 length = tcm->continuation_size;
  struct tcm_buffer *buf;

  if (status >= 0x10) {
    if (!length) {
      tcm->report_buf.data_length = 0;
      return;
    }
    if (!syna_tcm_v1_copy_message(tcm, &tcm->report_buf))
      return;
    if (status == 0x10) {
      buf = &tcm->message_buf;
      mutex_lock((struct mutex *)buf->mutex);
      buf->lock_depth++;
      if (syna_tcm_v1_parse_idinfo(tcm, buf->data + 4,
                                  buf->buf_size - 4, length) < 0) {
        syna_tcm_buf_unlock(buf);
        return;
      }
      syna_tcm_buf_unlock(buf);
      if (tcm->command_status == 1) {
        u8 command = tcm->command_code;
        if (command == 4 || command == 20 || command == 31 || command == 49) {
          tcm->command_status = 0;
          syna_tcm_v1_complete_command(tcm);
          return;
        } else {
          tcm->command_status = tcm->command_flag_01f0 == 1 ? 0 : -1;
          syna_tcm_v1_complete_command(tcm);
        }
      }
    }
    {
      struct tcm_report_dispatcher_slot *slot = &tcm->report_dispatchers[status];
      if (slot->callback) {
        buf = &tcm->report_buf;
        mutex_lock((struct mutex *)buf->mutex);
        buf->lock_depth++;
        slot->callback(status, buf->data, buf->data_length, slot->callback_data);
        syna_tcm_buf_unlock(buf);
      }
    }
    return;
  }

  if (tcm->command_status != 1)
    return;
  tcm->response_code = status;
  if (!length) {
    tcm->resp_buf.data_length = 0;
  } else if (syna_tcm_v1_copy_message(tcm, &tcm->resp_buf) && tcm->command_code == 2) {
    buf = &tcm->resp_buf;
    syna_tcm_v1_parse_idinfo(tcm, buf->data, buf->buf_size, buf->data_length);
  }
  if (!status || status == 3)
    return;
  tcm->command_status = status == 1 ? 0 : -1;
  syna_tcm_v1_complete_command(tcm);
}

int syna_tcm_v1_read_message(struct tcm_dev *tcm, u8 *code)
{
  struct tcm_buffer *message;
  struct tcm_transport_overlay *transport;
  bool predict;
  u32 header = 4, length, remaining, total, wire;
  int ret;

  if (!tcm || !tcm->transport)
    return -241;
  transport = tcm->transport;
  message = &tcm->message_buf;
  predict = tcm->predict_reading_enabled == 1 && !tcm->command_status;
  if (code)
    *code = 0xff;
  tcm->status_code = 0;
  mutex_lock((struct mutex *)tcm->rw_mutex);
  mutex_lock((struct mutex *)message->mutex);
  message->lock_depth++;

  if (predict && tcm->predict_reading_offset) {
    u64 size = (u64)tcm->predict_reading_offset + tcm->marker_byte_enabled +
               (tcm->prediction_flag ? 6 : 4) + 1;
    if (size > U32_MAX) {
      ret = -241;
      goto initial_failed;
    }
    header = size;
  }
  if (transport->chunk_enabled == 1 && header > transport->chunk_limit) {
    u32 unit = transport->chunk_unit;
    header = unit ? header / unit * unit : 0;
  }
  if (header < 4) {
    ret = -241;
    goto initial_failed;
  }
  if (header > message->buf_size) {
    ret = syna_tcm_buf_alloc_impl(message, header);
    if (ret < 0)
      goto initial_failed;
  }
  ret = syna_tcm_v1_read(tcm, header, message->data, message->buf_size);
  if (ret < 0)
    goto initial_failed;
  if (!message->data || message->buf_size < 4) {
    ret = -241;
    goto initial_failed;
  }
  length = get_unaligned_le16(message->data + 2);
  tcm->continuation_size = length;
  tcm->status_code = message->data[1];
  syna_tcm_buf_unlock(message);

  if (length && message->data[1] == 3) {
    ret = syna_tcm_v1_discard_message(tcm);
    goto finish;
  }
  remaining = length > header - 4 ? length - (header - 4) : 0;
  if (remaining) {
    u8 crc = tcm->prediction_flag, marker = tcm->marker_byte_enabled;
    total = length + 5;
    wire = remaining + 1;
    if ((crc | marker) & 1) {
      u32 extra = (crc ? 2 : 0) + marker + 1;
      total += extra;
      wire += extra;
    }
    mutex_lock((struct mutex *)message->mutex);
    message->lock_depth++;
    ret = syna_tcm_v1_grow_message(message, total + 1);
    if (!ret)
      ret = syna_tcm_v1_read_continuations(tcm, total, remaining, wire);
    syna_tcm_buf_unlock(message);
    if (ret < 0)
      goto finish;
  }
  ret = syna_tcm_v1_finish_header(tcm);
  if (ret < 0 || syna_tcm_v1_duplicate_message(tcm) < 0) {
    ret = -241;
    goto finish;
  }
  syna_tcm_v1_dispatch(tcm);
  if (code)
    *code = tcm->status_code;
  if (predict) {
    u32 maximum = tcm->max_read_size;
    u32 next = maximum ? min(length, maximum - 5) : length;
    tcm->predict_reading_offset = tcm->status_code < 0x10 ? 0 : next;
  }
  ret = 0;
  goto finish;

initial_failed:
  syna_tcm_buf_unlock(message);
  tcm->continuation_size = 0;
  tcm->status_code = 0xff;
finish:
  if ((int)tcm->timing_0210 > 0 && (int)tcm->timing_0214 > 0)
    usleep_range_state(tcm->timing_0210, max(tcm->timing_0210, tcm->timing_0214),
                       TASK_UNINTERRUPTIBLE);
  mutex_unlock((struct mutex *)tcm->rw_mutex);
  return ret;
}
