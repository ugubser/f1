/* Common handshake for a single display writer on the base. */
static int control(DisplayDevice dev, enum sf_command cmd, uint32_t id)
{
    uint8_t reports[3 * SF_REPORT_BYTES];
    size_t n = sf_session_reports(reports, sizeof reports, cmd, id);
    return transmit(dev, reports, n);
}

static int begin_session(DisplayDevice dev)
{
    uint32_t id;
    if (!session_id(&id)) return 0;
    int ok = control(dev, SF_HELLO, id);
    delay_ms(17);
    if (ok && !stopping) ok = control(dev, SF_HELLO, id);
    delay_ms(26);
    if (ok && !stopping) ok = control(dev, SF_ACTIVATE, id);
    delay_ms(480);
    return ok;
}
