void tpd_id4_report_work(struct work_struct *work)
{
  (void)work;
  edge_long_press_up(point_report_info[4].input, 4);
}
