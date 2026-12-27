void tpd_id1_report_work(struct work_struct *work)
{
  (void)work;
  edge_long_press_up(point_report_info[1].input, 1);
}
