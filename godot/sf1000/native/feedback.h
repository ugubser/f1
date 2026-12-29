/* No device acquisition on startup or for a stationary car. Explicitly stop
 * stale effects even if the driver ignores the requested 90 ms duration. */
#ifndef TRACE_STOP
#define TRACE_STOP(reason, elapsed) ((void)0)
#endif

static int feedback(void)
{
    if (!pipe_ready()) return 0;
    int acquired = 0, armed = 0, ok = 1;
    uint64_t last = 0, next_cycle = 0;
    unsigned vibration = 0;
    while (ok && !stopping) {
        uint8_t data[FORCE_BYTES];
        int status = read_latest(data, sizeof data);
        if (status < 0) {
            ok = status == -1;
            break;
        }
        int focused = foreground();
        uint64_t gap = clock_ms() - last;
        if (acquired && (!focused || gap >= 500)) {
            release();
            TRACE_STOP(focused ? "idle" : "focus", gap);
            acquired = armed = 0;
            vibration = 0;
        } else if (armed && gap >= IDLE_MS) {
            /* Always stop at 80 ms. Keep the stopped effects briefly so a
             * slow device setup cannot cause a repeated acquire/release loop. */
            if (!quiet()) { ok = 0; break; }
            TRACE_STOP("watchdog", gap);
            armed = 0;
            vibration = 0;
        }
        if (!status) {
            delay_ms(4);
            continue;
        }
        struct force_sample request;
        if (!decode_force(data, &request)) { ok = 0; break; }
        if (!focused) continue;
        if (!(request.spring | request.damper | request.bump)) {
            if (armed) {
                if (!quiet()) { ok = 0; break; }
                TRACE_STOP("zero", gap);
            }
            armed = 0;
            vibration = 0;
            continue;
        }
        if (!armed) {
            if (!acquired) acquired = ok = open_wheel();
            armed = acquired;
            last = clock_ms();
            continue; /* require another fresh request after any stop */
        }
        last = clock_ms();
        /* Let one full sine cycle play. Restarting it on every game frame
         * would repeatedly play just one side of the waveform. Stop before
         * restoring the full spring, even if a driver ignores duration. */
        if (vibration && (!request.bump || last >= next_cycle)) {
            if (!stop_bump()) { ok = 0; break; }
            vibration = 0;
        }
        int start = request.bump && !vibration;
        if (start) vibration = request.bump;
        unsigned room = SPRING_LIMIT - vibration;
        unsigned spring = request.spring < room ? request.spring : room;
        ok = apply(0, spring) && apply(1, request.damper);
        if (ok && start) {
            ok = play_bump(vibration, request.period_ms);
            next_cycle = clock_ms() + request.period_ms;
        }
    }
    release();
    return ok;
}
