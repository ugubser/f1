/* Shared USB state machine. The platform supplies the device, clock,
 * random session ID, cancellable transport and latest-record reader. */
#include "display_session.h"

/* Godot owns the write end. Discard superseded frames during setup or
 * stalls, close on EOF and stop displaying stale data after half a second. */
static int live(DisplayDevice dev, unsigned counts[4])
{
    if (!pipe_ready()) return 0;
    uint16_t generation = 0;
    int active = 0, ok = 1;
    unsigned group = 0;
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
        if (memcmp(frame, "DRV2", 4) || frame[7] > 3) { ok = 0; break; }
        /* A busy receiver skips superseded snapshots. Rotate on completed
         * writes so repeated drops cannot starve wear or temperature. */
        frame[7] = (uint8_t)group;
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
            group = 0;
            active = 1;
            ok = begin_session(dev);
            /* Wait for a fresh sample after the startup delay. */
            continue;
        }
        ok = transmit(dev, reports, bytes);
        if (ok) {
            counts[group]++;
            group = (group + 1u) % 4u;
        }
    }
    if (active && !control(dev, SF_END, 0)) ok = 0;
    return ok;
}
