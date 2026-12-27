void tpd_id9_report_work(struct work_struct *work)
{
  (void)work;
  edge_long_press_up(point_report_info[9].input, 9);
}
