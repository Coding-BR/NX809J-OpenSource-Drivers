// SPDX-License-Identifier: GPL-2.0-only
/* Offline reconstruction of the RichTap RTP start sequence. */
static __used noinline int richtap_rtp_start(struct aw_haptic *aw_haptic)
{
	int retry;
	u8 state = 0;

	mutex_lock(&aw_haptic->lock);
	aw_haptic->func->play_mode(aw_haptic, AW_RTP_MODE);
	aw_haptic->func->play_go(aw_haptic, true);
	usleep_range(2000, 2000);

	for (retry = 0; retry < 200; retry++) {
		state = aw_haptic->func->get_glb_state(aw_haptic) & 0x0f;
		if (state == 0x08)
			break;
		usleep_range(2000, 2500);
	}

	if (state == 0x08) {
		pr_info("richtap_rtp_start: RTP_GO! glb_state=0x08\n");
		usleep_range(2000, 2500);
	} else {
		pr_info("richtap_rtp_start: no RTP_GO! glb_state=0x08\n");
		aw_haptic->func->play_stop(aw_haptic);
	}
	mutex_unlock(&aw_haptic->lock);
	return state == 0x08;
}
