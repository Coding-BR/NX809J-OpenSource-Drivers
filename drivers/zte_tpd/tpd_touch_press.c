// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

/* Coordinates at the inner boundary used by edge rejection. */
static __always_inline bool zte_tpd_inside_edge(const struct ztp_device *dev, int x, int y)
{
	if (x < dev->limit_landscape_left ||
	    x > (int)dev->max_x - dev->limit_landscape_right)
		return false;
	if ((dev->touch_rotation | 2) != 3)
		return true;
	if (y < dev->limit_landscape_top ||
	    y > (int)dev->max_y - dev->limit_landscape_bottom)
		return false;
	return !dev->limit_inset_enabled || y <= dev->limit_y_start ||
	       (x >= dev->limit_inset && x <= (int)dev->max_x - dev->limit_inset);
}

static __always_inline int zte_tpd_distance(int a, int b)
{
	return a > b ? a - b : b - a;
}

void tpd_touch_press(struct input_dev *input, u16 x, u16 y, u16 id,
		     u8 touch_major, u8 pressure)
{
	struct ztp_device *dev = (void *)(unsigned long)tpd_cdev;
	struct point_info_struct *point;
	int px = x, py = y;

	if (!input || id >= ARRAY_SIZE(point_report_info))
		return;
	if (dev->touch_rotation) {
		/* The rotated path maps coordinates zero and one to one. */
		px = max_t(int, x, 1);
		py = max_t(int, y, 1);
	}
	point = &point_report_info[id];
	point->input = input;

	if (point->field_80 == 1) {
		if (dev->edge_enabled && !(point->field_59 & 1) &&
		    (dev->touch_rotation | 2) != 3) {
			int quarter = dev->max_x >> 2;
			int upper = (3 * (int)dev->max_x) >> 2;

			if (px > quarter && px < upper)
				point->field_59 = 1;
			if (point->down_x < quarter || point->down_x > upper) {
				if (!zte_tpd_inside_edge(dev, px, py)) {
					unsigned long stamp;

					if (point->field_58 == 1) {
						stamp = point->reserved_0068;
					} else {
						point->edge_anchor_x = px;
						point->edge_anchor_y = py;
						point->field_58 = 1;
						stamp = jiffies;
						point->reserved_0068 = stamp;
					}
					if (jiffies_to_msecs(jiffies - stamp) >= 801) {
						if (zte_tpd_distance(point->edge_anchor_x, px) < 21 &&
						    zte_tpd_distance(point->edge_anchor_y, py) < 21) {
							tpd_touch_release(point->input, id);
							point->field_58 = 0;
							return;
						}
						point->edge_anchor_x = px;
						point->edge_anchor_y = py;
						point->reserved_0068 = jiffies;
					}
				} else {
					point->field_58 = 0;
				}
			}
		}
		goto process;
	}

	/* A first contact can be held at the edge until it moves inward. */
	if (point_is_in_limit_area(px, py) ||
	    (dev->edge_enabled && !zte_tpd_inside_edge(dev, px, py))) {
		bool limited = point_is_in_limit_area(px, py);

		if (!limited && dev->edge_enabled &&
		    !zte_tpd_inside_edge(dev, px, py)) {
			if (!(point->field_55 & 1)) {
				point->field_55 = 1;
				point->timestamp = jiffies;
			}
			for (int i = 0; i < 9; i++) {
				if (point_report_info[i].field_83 & 1)
					goto other_contact;
			}
			if (point_report_info[9].field_83 == 1) {
other_contact:
				point->field_56 = 1;
			}
		} else if (!(point->field_55 & 1)) {
			point->field_55 = 1;
		}
		if (!(point->field_51 & 1)) {
			point->x = px;
			point->y = py;
			point->touch_major = touch_major;
			point->touch_minor = pressure;
			point->field_51 = 1;
			return;
		}
		if (zte_tpd_distance(point->x, px) <= 100 &&
		    zte_tpd_distance(point->y, py) <= 100)
			return;
	}

	if (point->field_51 & 1) {
		point->edge_major = touch_major;
		point->edge_x = px;
		point->edge_y = py;
		point->edge_pressure = pressure;
		point->field_52 = 1;
	} else {
		point->field_52 = 0;
	}

process:
	point->field_80 = 1;
	if (point->field_52 == 1) {
		if (!(point->field_83 & 1)) {
			point->field_83 = 1;
			point->field_5a = 1;
			point->last_stamp = jiffies;
			dev->active_touch_count++;
			point->down_x = point->x;
			point->down_y = point->y;
			point_report_reset(id);
		}
		tpd_touch_report(input, point->x, point->y, id, touch_major, pressure);
		input_event(input, EV_SYN, SYN_REPORT, 0);
		usleep_range_state(1000, 1500, TASK_UNINTERRUPTIBLE);
		if (!(point->field_83 & 1)) {
			point->field_83 = 1;
			point->last_stamp = jiffies;
			point->field_5a = 1;
			dev->active_touch_count++;
			point->down_x = point->x;
			point->down_y = point->y;
			point_report_reset(id);
		}
		tpd_touch_report(input, point->edge_x, point->edge_y, id,
				 touch_major, pressure);
	} else if (dev->edge_jitter) {
		if (point->field_83 & 1) {
			if (point->field_57 == 1) {
				int threshold = dev->edge_jitter;

				if (jiffies_to_msecs(jiffies - point->last_stamp) < 101)
					threshold *= 3;
				if (zte_tpd_distance(point->down_x, px) > threshold ||
				    zte_tpd_distance(point->down_y, py) > threshold) {
					tpd_touch_report(input, px, py, id, touch_major, pressure);
					point->field_57 = 0;
				}
			} else {
				tpd_touch_report(input, px, py, id, touch_major, pressure);
			}
		} else {
			point->field_83 = 1;
			dev->active_touch_count++;
			point_report_reset(id);
			point->down_x = px;
			point->down_y = py;
			point->last_stamp = jiffies;
			point->field_57 = 1;
			tpd_touch_report(input, px, py, id, touch_major, pressure);
		}
	} else {
		if (!(point->field_83 & 1)) {
			point->field_83 = 1;
			dev->active_touch_count++;
			point->down_x = px;
			point->down_y = py;
			point_report_reset(id);
			point->last_stamp = jiffies;
		}
		tpd_touch_report(input, px, py, id, touch_major, pressure);
	}
	point->field_52 = 0;
	point->up_x = px;
	point->up_y = py;
}
EXPORT_SYMBOL_GPL(tpd_touch_press);
