void tpd_id3_report_work(struct work_struct *work)
{
  (void)work;
  edge_long_press_up(point_report_info[3].input, 3);
}
