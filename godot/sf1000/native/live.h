/* Shared USB state machine. The platform supplies the device, clock,
 * random session ID, cancellable transport and latest-record reader. */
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

/* Godot owns the write end. Discard superseded frames during setup or
 * stalls, close on EOF and stop displaying stale data after half a second. */
static int live(DisplayDevice dev, unsigned counts[4])
{
    if (!pipe_ready()) return 0;
    uint16_t generation = 0;
    int active = 0, ok = 1;
    uint64_t last = 0;
    while (ok && !stopping) {
        uint8_t frame[SF_DRIVE_BYTES], reports[SF_DISPLAY_BYTES];
        int status = read_latest(frame, sizeof frame);
        if (status < 0) {
            ok = status == -1; /* EOF */
            break;
        }
        if (!status) {
            if (active && clock_ms() - last >= 500) {
                ok = control(dev, SF_END, 0);
                active = 0;
            }
            delay_ms(4);
            continue;
        }
        if (memcmp(frame, "DRV2", 4)) { ok = 0; break; }
        size_t bytes = sf_drive_reports(reports, sizeof reports, frame);
        if (!bytes) {
            ok = 0;
            break;
        }
        last = clock_ms();
        uint16_t next = (uint16_t)(frame[78] | frame[79] << 8);
        if (active && next != generation) {
            active = 0;
            if (!control(dev, SF_END, 0)) { ok = 0; break; }
        }
        if (!active) {
            generation = next;
            active = 1;
            ok = begin_session(dev);
            /* Wait for a fresh sample after the startup delay. */
            continue;
        }
        ok = transmit(dev, reports, bytes);
        if (ok) counts[frame[7]]++;
    }
    if (active && !control(dev, SF_END, 0)) ok = 0;
    return ok;
}
