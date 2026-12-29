/* The same bounded, display-only diagnostic on both platforms. */
static int display_test(DisplayDevice dev, int demo, struct sf_sample sample, unsigned lights)
{
    if (lights > 15) return 0;
    sample.present = SF_GEAR | SF_SPEED | SF_RPM | SF_RPM_PERCENT;
    int ok = begin_session(dev);
    /* The Windows driver strips the USB session status from HID input.
     * Timings match the tested base. Write success only confirms delivery. */
    uint64_t start = clock_ms();
    while (ok && !stopping) {
        unsigned elapsed = (unsigned)(clock_ms() - start);
        if (elapsed >= 15000) break;
        if (demo) {
            unsigned phase = elapsed / 100 % 30;
            int high = elapsed / 3000 % 2;
            sample.gear = high ? '5' : '3';
            sample.speed_kmh_x10 = high ? 2050 : 1230;
            sample.rpm = high ? 14200 : 7800;
            sample.rpm_percent_x10 = high ? 975 : 520;
            lights = phase < 15 ? phase + 1 : 30 - phase;
        }
        uint8_t reports[3 * SF_REPORT_BYTES];
        uint16_t mask = (uint16_t)((1u << lights) - 1);
        size_t n = sf_dashboard_reports(reports, sizeof reports, &sample, mask);
        ok = transmit(dev, reports, n);
        delay_ms(80);
    }
    return control(dev, SF_END, 0) && ok;
}
