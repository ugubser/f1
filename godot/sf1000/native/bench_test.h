/* One local TS-XW experiment. The host supplies a monotonic clock, a check
 * for cancellation and wheel motion, a paced wait, and a bounded writer.
 * No command-line effect parameters, slot selection or telemetry stream. */
#include "tsxw_effects.h"

enum steering_issue {
    STEERING_OK, STEERING_MISSING, STEERING_SHORT, STEERING_STALE, STEERING_FORMAT,
    STEERING_GAP, STEERING_OFF_CENTRE, STEERING_MOVED
};

struct steering_check {
    uint64_t first, last;
    unsigned samples, low, high, latest;
    enum steering_issue invalid;
};

/* B692 report 7 contains an unsigned 16-bit X axis after the report ID.
 * The stationary base issues a report every 250 ms. Reject gaps, excessive
 * displacement and motion rather than guessing the centre from one sample. */
static void sample_steering(struct steering_check *s, const uint8_t *input,
                            size_t size, uint64_t ms)
{
    if (size != 15 || !input || input[0] != 7) {
        if (!s->invalid) s->invalid = STEERING_FORMAT;
        return;
    }
    unsigned x = input[1] + 256u * input[2];
    if (!s->samples) {
        s->first = ms;
        s->low = s->high = x;
    } else if (!s->invalid && (ms < s->last || ms - s->last > 325)) {
        s->invalid = STEERING_GAP;
    }
    if (x < s->low) s->low = x;
    if (x > s->high) s->high = x;
    if (!s->invalid && (x < 31130 || x > 34406)) s->invalid = STEERING_OFF_CENTRE;
    if (!s->invalid && s->high - s->low > 128) s->invalid = STEERING_MOVED;
    s->latest = x;
    s->last = ms;
    s->samples++;
}

static enum steering_issue steering_status(const struct steering_check *s, uint64_t now)
{
    if (s->invalid) return s->invalid;
    if (!s->samples) return STEERING_MISSING;
    if (now < s->last || now - s->last > 325) return STEERING_STALE;
    if (s->samples < 3 || s->last - s->first < 480) return STEERING_SHORT;
    return STEERING_OK;
}

static int steering_ready(const struct steering_check *s, uint64_t now)
{
    return steering_status(s, now) == STEERING_OK;
}

enum bench_effect { TEST_NONE, TEST_KERB, TEST_SPRING, TEST_DAMPER };

static enum bench_effect selection(int steering_test, const char *input, size_t length)
{
    if (!steering_test)
        return length == 5 && !memcmp(input, "KERB\n", 5) ? TEST_KERB : TEST_NONE;
    if (length != 7) return TEST_NONE;
    if (!memcmp(input, "SPRING\n", 7)) return TEST_SPRING;
    if (!memcmp(input, "DAMPER\n", 7)) return TEST_DAMPER;
    return TEST_NONE;
}

enum bench_result { BENCH_COMPLETE, BENCH_CANCELLED, BENCH_LATE, BENCH_FAILED, BENCH_STOP_FAILED };

/* Even a timed-out definition could be active. Never gate cleanup on the
 * paddle, signal, sensor, focus or original error. Never retry playback. */
static enum bench_result finish_test(enum bench_result result)
{
    const enum tsxw_command cleanup[] = {
        TSXW_STOP, TSXW_STOP, TSXW_SESSION_BOUNDARY, TSXW_SESSION_END
    };
    for (size_t i = 0; i < sizeof cleanup / sizeof *cleanup; ++i) {
        if (!bench_send(cleanup[i], NULL)) result = BENCH_STOP_FAILED;
        bench_wait(clock_ms() + 8, 0);
    }
    return result;
}

/* Fixed choices only. The original bench check is the first cycle of the
 * PC ramp. The two Drive bursts repeat the captured STOP / START pair. */
static unsigned bench_cycles(unsigned level)
{
    return level == 333 ? 1u : tsxw_rumble_cycles(level, level == TSXW_HARD_HIT, 1);
}

static enum bench_result vibration_once(unsigned level)
{
    static const struct force_sample initial = {0, 0, 33, 70};
    const struct force_sample first = {0, 0, level, 70};
    if (level != 333 && level != TSXW_FIRM_KERB && level != TSXW_HARD_HIT) return BENCH_CANCELLED;
    unsigned cycles = bench_cycles(level);
    const enum tsxw_command setup[] = {
        TSXW_SESSION_BEGIN, TSXW_SESSION_BOUNDARY, TSXW_STOP, TSXW_DEFINE, TSXW_UPDATE
    };
    if (!bench_ready()) return BENCH_CANCELLED;
    enum bench_result result = BENCH_COMPLETE;
    uint64_t begin = clock_ms();
    for (size_t i = 0; i < sizeof setup / sizeof *setup; ++i) {
        enum tsxw_command cmd = setup[i];
        const struct force_sample *s = cmd == TSXW_DEFINE ? &initial :
                                       cmd == TSXW_UPDATE ? &first : NULL;
        if (!bench_send(cmd, s)) {
            result = BENCH_FAILED;
            break;
        }
        bench_wait(clock_ms() + 8, 1);
        if (!bench_ready() || clock_ms() - begin >= 150) {
            result = BENCH_CANCELLED;
            break;
        }
    }
    for (unsigned i = 0; result == BENCH_COMPLETE && i < cycles; i++) {
        if (i) {
            if (!bench_send(TSXW_STOP, NULL)) { result = BENCH_FAILED; break; }
            bench_wait(clock_ms() + 8, 1);
            if (!bench_ready()) { result = BENCH_CANCELLED; break; }
            if (clock_ms() - begin >= 150 + 100 * i) { result = BENCH_LATE; break; }
        }
        uint64_t deadline = clock_ms() + first.period_ms;
        if (!bench_send(TSXW_START, NULL)) result = BENCH_FAILED;
        else {
            bench_wait(deadline, 1);
            if (!bench_ready()) result = BENCH_CANCELLED;
        }
    }
    return finish_test(result);
}

static enum bench_result kerb_once(void)
{
    return vibration_once(333);
}
