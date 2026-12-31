// SPDX-License-Identifier: GPL-2.0-only
/* Offline reconstruction of the RichTap stop worker. */
static void richtap_stop_work(struct work_struct *work)
{
	struct aw_haptic *aw_haptic =
		container_of(work, struct aw_haptic, richtap_stop_work);

	mutex_lock(&aw_haptic->lock);
	aw_haptic->func->irq_clear(aw_haptic);
	aw_haptic->func->play_stop(aw_haptic);
	mutex_unlock(&aw_haptic->lock);
	aw_haptic->func->set_rtp_aei(aw_haptic, false);
	aw_haptic->haptic_rtp_mode = false;
}
