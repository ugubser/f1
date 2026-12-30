/* Compare the model to the isolated PC capture, entirely in memory.
 * No device API, recorded timestamps, raw command output or replay. */
#ifdef NDEBUG
#undef NDEBUG
#endif
#include <assert.h>
#include <stdio.h>
#include "../sf1000/native/tsxw_effects.h"

/* Run the standalone Mac test's actual sequencing with no IOKit linkage. */
static uint64_t now, cancel_at, start_at, stopped_at;
static unsigned calls, starts, fail_at, latency;
static unsigned vibration = 333;

static int bench_send(enum tsxw_command cmd, const struct force_sample *s);
static uint64_t clock_ms(void) { return now; }
static int bench_ready(void);
static void bench_wait(uint64_t until, int interruptible)
{
    if (interruptible && until > cancel_at) until = cancel_at;
    while (interruptible && now + 10 < until) {
        now += 10;
        if (!bench_ready()) return;
    }
    if (now < until) now = until;
}

#include "../sf1000/native/bench_test.h"
#include "../sf1000/native/condition_test.h"
#ifndef _WIN32
#include "../sf1000/native/bench_pipe.h"
#endif

static enum bench_effect testing;
static enum tsxw_command sent[MAX_WRITES];
static uint64_t submitted[MAX_WRITES];
static unsigned highest;
static struct paddle_hold held;

static void reading(struct paddle_hold *p, unsigned x, unsigned buttons, uint64_t ms)
{
    uint8_t b[15] = {7, (uint8_t)x, (uint8_t)(x >> 8)};
    b[11] = (uint8_t)buttons;
    b[12] = (uint8_t)(buttons >> 8);
    paddle_sample(p, b, sizeof b, ms);
}

static int bench_ready(void)
{
    if (testing == TEST_KERB) return now < cancel_at;
    reading(&held, 32832, now < cancel_at ? 1u : 0u, now);
    return paddle_live(&held, now);
}

static int bench_send(enum tsxw_command cmd, const struct force_sample *s)
{
    struct tsxw_report report;
    assert(calls < MAX_WRITES && tsxw_encode(&report, cmd, s));
    submitted[calls] = now;
    sent[calls++] = cmd;
    if (s || cmd == TSXW_START) {
        assert(bench_ready() && now < cancel_at);
        assert(!fail_at || calls <= fail_at);
    }
    if (testing != TEST_KERB) {
        if (s) {
            assert(!s->bump && !s->period_ms && !starts);
            assert((testing == TEST_SPRING) == (s->spring != 0));
            assert((testing == TEST_DAMPER) == (s->damper != 0));
            assert(s->spring <= 800 && s->damper <= 200);
            assert(s->spring + s->damper > highest);
            highest = s->spring + s->damper;
            if (cmd == TSXW_DEFINE) assert(calls == 4 && report.bytes[30] == 90 && !report.bytes[31]);
            else assert(cmd == TSXW_UPDATE && calls > 4 && calls <= 3 + ramp_count(testing));
        }
        if (cmd == TSXW_START) {
            assert(calls == 4 + ramp_count(testing) + starts && now + 90 <= HOLD_MS);
            assert(highest == (testing == TEST_SPRING ? 800u : 200u));
            starts++;
        }
    } else if (s) {
        assert(!s->spring && !s->damper && s->period_ms == 70);
        assert(s->bump == (cmd == TSXW_DEFINE ? 33u : vibration));
    }
    if (testing == TEST_KERB && cmd == TSXW_START) {
        assert(bench_ready() && calls == 6 + 2 * starts);
        if (!starts) start_at = now;
        starts++;
    }
    if (cmd == TSXW_STOP && starts && !stopped_at) stopped_at = now;
    now += latency;
    return calls != fail_at;
}

static enum bench_result attempt(unsigned failed_write, uint64_t cancel, unsigned delay)
{
    now = start_at = stopped_at = 0;
    calls = starts = highest = 0;
    memset(&held, 0, sizeof held);
    held.phase = PLAYING;
    held.latest = 32768;
    held.mask = 1;
    fail_at = failed_write;
    cancel_at = cancel;
    latency = delay;
    enum bench_result result = testing != TEST_KERB ? condition_once(testing) :
                               vibration == 333 ? kerb_once() : vibration_once(vibration);
    if (calls) {
        assert(calls >= 5 && sent[0] == TSXW_SESSION_BEGIN);
        assert(sent[calls-4] == TSXW_STOP && sent[calls-3] == TSXW_STOP);
        assert(sent[calls-2] == TSXW_SESSION_BOUNDARY && sent[calls-1] == TSXW_SESSION_END);
    }
    if (testing == TEST_KERB && starts) assert(stopped_at >= start_at && stopped_at - start_at <= 70);
    return result;
}

static void check_kerb(void)
{
    testing = TEST_KERB;
    assert(!selection(0, "KERB", 4) && !selection(0, "kerb\n", 5));
    assert(!selection(0, "KERB\nextra", 10) && selection(0, "KERB\n", 5) == TEST_KERB);
    uint8_t input[15] = {7, 0, 128};
    struct steering_check centre = {0};
    assert(steering_status(&centre, 0) == STEERING_MISSING);
    sample_steering(&centre, input, sizeof input, 100);
    sample_steering(&centre, input, sizeof input, 350);
    assert(steering_status(&centre, 350) == STEERING_SHORT);
    sample_steering(&centre, input, sizeof input, 600);
    assert(steering_ready(&centre, 600) && !steering_ready(&centre, 926));
    assert(steering_status(&centre, 926) == STEERING_STALE);
    struct steering_check changed = centre;
    sample_steering(&changed, input, sizeof input, 930);
    assert(steering_status(&changed, 930) == STEERING_GAP);
    changed = centre;
    sample_steering(&changed, input, 2, 601);
    assert(steering_status(&changed, 601) == STEERING_FORMAT);
    changed = centre;
    input[1] = 129;
    sample_steering(&changed, input, sizeof input, 601);
    assert(steering_status(&changed, 601) == STEERING_MOVED);
    input[1] = 0;
    sample_steering(&changed, input, sizeof input, 850);
    assert(steering_status(&changed, 850) == STEERING_MOVED); /* no automatic rearm */
    struct steering_check offset = {0};
    input[2] = 112;
    for (unsigned i = 0; i < 4; i++) sample_steering(&offset, input, sizeof input, i * 250u);
    assert(steering_status(&offset, 750) == STEERING_OFF_CENTRE);

    const enum tsxw_command sequence[] = {
        TSXW_SESSION_BEGIN, TSXW_SESSION_BOUNDARY, TSXW_STOP, TSXW_DEFINE,
        TSXW_UPDATE, TSXW_START, TSXW_STOP, TSXW_STOP, TSXW_SESSION_BOUNDARY, TSXW_SESSION_END
    };
    assert(attempt(0, UINT64_MAX, 8) == BENCH_COMPLETE && starts == 1 && calls == 10);
    assert(stopped_at - start_at == 70 && !memcmp(sent, sequence, sizeof sequence));
    /* Interrupt at each millisecond of the successful simulated sequence.
     * A pending write may finish. There must be no later start or retry. */
    const uint64_t begin = start_at, end = stopped_at;
    for (uint64_t t = 0; t <= end; ++t) {
        assert(attempt(0, t, 8) == BENCH_CANCELLED);
        if (!t) assert(!calls);
        if (t <= begin) assert(!starts);
        else {
            assert(starts == 1 && start_at == begin);
            assert(stopped_at == (t < begin + 8 ? begin + 8 : t));
        }
    }
    assert(attempt(0, UINT64_MAX, 30) == BENCH_CANCELLED && !starts);
    for (unsigned i = 1; i <= 10; ++i) {
        enum bench_result result = attempt(i, UINT64_MAX, 4);
        assert(result == (i <= 6 ? BENCH_FAILED : BENCH_STOP_FAILED));
        assert(starts == (unsigned)(i >= 6));
    }
    for (unsigned i = 0; i < 2; i++) {
        vibration = i ? 800 : 733;
        unsigned count = i ? 5 : 3, last = 5 + 2 * (count - 1);
        assert(attempt(0, UINT64_MAX, 1) == BENCH_COMPLETE && calls == 8 + 2 * count && starts == count);
        for (unsigned j = 5; j <= last; j += 2) {
            assert(sent[j] == TSXW_START && sent[j+1] == TSXW_STOP);
            assert(submitted[j+1] - submitted[j] == 70);
            if (j < last) assert(submitted[j+2] - submitted[j+1] == 9);
        }
        assert(attempt(0, 120, 1) == BENCH_CANCELLED && starts == 1);
        assert(attempt(7, UINT64_MAX, 1) == BENCH_FAILED && starts == 1);
        assert(attempt(last + 2, UINT64_MAX, 1) == BENCH_STOP_FAILED && starts == count);
    }
    vibration = 333;
}

static void check_paddles(void)
{
    assert(!selection(1, "KERB\n", 5) && !selection(0, "SPRING\n", 7));
    assert(!selection(1, "damper\n", 7) && !selection(1, "DAMPER\nextra", 12));
    assert(selection(1, "SPRING\n", 7) == TEST_SPRING);
    assert(selection(1, "DAMPER\n", 7) == TEST_DAMPER);
    for (unsigned button = 1; button <= 4096; button *= 2) {
        struct paddle_hold p = {0};
        /* A pre-held switch and a bump must never start the motor. */
        reading(&p, 32768, button, 100);
        reading(&p, 41900, button, 350);
        paddle_prepare(&p, 350);
        assert(p.phase == RELEASE_ALL && !p.fault);
        reading(&p, 34000, 0, 400);
        paddle_prepare(&p, 600);
        assert(p.phase == LEARN_PRESS);
        reading(&p, 37000, button, 650);
        assert(p.phase == LEARN_RELEASE && p.mask == button);
        reading(&p, 38000, 0, 750);
        paddle_prepare(&p, 950);
        assert(p.phase == WAIT_PRESS && !paddle_live(&p, 950));
        /* Off-centre hold must not start on returning to centre. */
        reading(&p, 38000, button, 990);
        reading(&p, 33000, button, 1190);
        paddle_prepare(&p, 1190);
        assert(p.phase == REST && !p.fault);
        reading(&p, 32768, 0, 1200);
        paddle_prepare(&p, 1400);
        reading(&p, 32200, button, 1430);
        paddle_prepare(&p, 1630);
        assert(p.phase == PRESSED && !paddle_live(&p, 1630));
        reading(&p, 33900, button, 1630);
        paddle_prepare(&p, 1630);
        assert(paddle_live(&p, 1630));
        /* A real spring ramp ended after 162 ms with an input timing
         * fault. A 250 ms stationary heartbeat is normal on B692. */
        reading(&p, 34000, button, 1880);
        assert(paddle_live(&p, 1880) && p.peak == 1232);
        assert(p.longest_gap == 250 && !p.silence);
        assert(!paddle_live(&p, 1879) && paddle_live(&p, 2205) && !paddle_live(&p, 2206));
        struct paddle_hold live = p;
        reading(&p, 32768, 0, 1890);
        reading(&p, 32768, button, 1890);
        paddle_prepare(&p, 2090);
        assert(p.fault == PADDLE_RELEASED && !paddle_live(&p, 2090));
        paddle_interrupted(&p, 2300);
        assert(p.fault == PADDLE_RELEASED && !p.silence);
        p = live;
        paddle_interrupted(&p, 2206);
        reading(&p, 32768, button, 2210);
        assert(p.fault == PADDLE_STALE && p.silence == 326 && p.longest_gap == 250);
        p = live;
        reading(&p, 32768, button, 1879);
        assert(p.fault == PADDLE_DELAYED && !p.silence);
        p = live;
        reading(&p, 32768, button, 2206);
        assert(p.fault == PADDLE_STALE && p.longest_gap == 326 && !p.silence && !paddle_live(&p, 2206));
        p = live;
        reading(&p, 32768, button == 1 ? 2u : 1u, 1890);
        assert(p.fault == PADDLE_UNEXPECTED);
        p = live;
        reading(&p, 38100, button, 1890);
        assert(p.fault == PADDLE_JUMP);
        p = live;
        reading(&p, 37500, button, 1890);
        reading(&p, 40960, button, 1920);
        assert(paddle_live(&p, 1920));
        reading(&p, 40961, button, 1930);
        assert(p.fault == PADDLE_TRAVEL);
        p = live;
        paddle_sample(&p, NULL, 15, 1890);
        assert(p.fault == PADDLE_FORMAT);
    }
    struct paddle_hold multi = {0};
    multi.phase = LEARN_PRESS;
    reading(&multi, 32768, 3, 100);
    assert(!multi.mask && multi.phase == RELEASE_ALL);
}

#ifndef _WIN32
static void check_panel_link(void)
{
    int fds[2];
    assert(pipe(fds) == 0 && nonblocking_fifo(fds[0]));
    struct panel_link link = {0};
    assert(panel_poll(&link, fds[0], 0) && !link.selected);
    assert(write(fds[1], "SS", 2) == 2 && panel_poll(&link, fds[0], 1));
    assert(link.selected == TEST_SPRING && panel_poll(&link, fds[0], 160));
    assert(write(fds[1], "S", 1) == 1 && !panel_poll(&link, fds[0], 161));
    assert(link.stopped == PANEL_EXPIRED);
    assert(!panel_poll(&link, fds[0], 162)); /* late heartbeat cannot restart */
    memset(&link, 0, sizeof link);
    assert(panel_poll(&link, fds[0], 163));
    assert(write(fds[1], "D", 1) == 1 && !panel_poll(&link, fds[0], 164));
    memset(&link, 0, sizeof link);
    assert(write(fds[1], "D", 1) == 1 && panel_poll(&link, fds[0], 0));
    assert(link.selected == TEST_DAMPER);
    assert(write(fds[1], "DXD", 3) == 3 && !panel_poll(&link, fds[0], 5));
    assert(link.stopped == PANEL_CLOSED);
    memset(&link, 0, sizeof link);
    assert(close(fds[1]) == 0 && !panel_poll(&link, fds[0], 6));
    assert(link.stopped == PANEL_CLOSED);
    assert(close(fds[0]) == 0);
}
#endif

static void check_hold(enum bench_effect kind)
{
    testing = kind;
    assert(attempt(0, UINT64_MAX, 4) == BENCH_COMPLETE);
    assert(starts && calls == 7 + ramp_count(testing) + starts);
    assert(sent[1] == TSXW_SESSION_BOUNDARY && sent[2] == TSXW_STOP && sent[3] == TSXW_DEFINE);
    assert(submitted[calls-4] == HOLD_MS && submitted[calls-5] + 90 <= HOLD_MS);
    unsigned total = calls;
    for (unsigned i = 1; i <= total; ++i) {
        enum bench_result result = attempt(i, UINT64_MAX, 4);
        assert(result == (i <= total - 4 ? BENCH_FAILED : BENCH_STOP_FAILED));
        assert(calls == (i <= total - 4 ? i + 4 : total));
    }
    for (unsigned delay = 0; delay <= 16; delay += 4) {
        for (uint64_t t = 0; t <= HOLD_MS; t++) {
            assert(attempt(0, t, delay) == BENCH_CANCELLED);
            if (!t) assert(!calls);
            else {
                assert(calls >= 5 && submitted[calls-4] >= t && submitted[calls-4] <= t + delay);
                assert(submitted[calls-5] < t);
            }
        }
    }
    assert(attempt(0, UINT64_MAX, 30) == BENCH_LATE && !highest);
}

static unsigned matched;

static void compare(enum tsxw_command command, const struct force_sample *s)
{
    struct tsxw_report actual;
    assert(tsxw_encode(&actual, command, s));
    char line[132];
    static const char hex[] = "0123456789abcdef";
    assert(fgets(line, sizeof line, stdin) && strcspn(line, "\r\n") == 128);
    for (unsigned i = 0; i < sizeof actual.bytes; ++i) {
        unsigned b = actual.bytes[i];
        if (line[2*i] != hex[b >> 4] || line[2*i+1] != hex[b & 15]) {
            fprintf(stderr, "Mismatch in report %u at byte %u\n", matched + 1, i);
            assert(0);
        }
    }
    matched++;
}

static void repeat(enum tsxw_command cmd, unsigned n)
{
    for (unsigned i = 0; i < n; i++) compare(cmd, NULL);
}

static void finish_effect(void)
{
    repeat(TSXW_STOP, 2);
    compare(TSXW_SESSION_BOUNDARY, NULL);
}

static void check_condition(const unsigned *levels, size_t n, int spring, unsigned starts)
{
    compare(TSXW_SESSION_BOUNDARY, NULL);
    for (size_t i = 0; i < n; ++i) {
        struct force_sample s = {0};
        if (spring) s.spring = levels[i];
        else s.damper = levels[i];
        if (i < ramp_count(spring ? TEST_SPRING : TEST_DAMPER)) {
            struct force_sample step = ramp_step(spring ? TEST_SPRING : TEST_DAMPER, (unsigned)i);
            assert(s.spring == step.spring && s.damper == step.damper && !step.period_ms && !step.bump);
        }
        compare(i ? TSXW_UPDATE : TSXW_DEFINE, &s);
    }
    repeat(TSXW_START, starts);
    finish_effect();
}

static void check_recording(void)
{
    /* Reconstructed input levels on the 800 ms ramp. The PC CSV contains
     * output only. These are inferred fixtures, not independent input logs. */
    const unsigned spring[] = {
        333,350,366,383,400,416,433,450,466,483,500,516,533,550,566,
        583,600,616,633,650,667,683,700,716,733,750,766,783,800
    };
    const unsigned damper[] = {
        79,83,87,92,96,100,104,108,113,117,121,125,129,133,137,
        142,146,150,154,158,162,167,171,175,179,183,188,192,196,200
    };
    const unsigned sine[] = {333,416,500,566,650,733,800};
    compare(TSXW_SESSION_BEGIN, NULL);
    repeat(TSXW_SESSION_BOUNDARY, 4);
    check_condition(spring, sizeof spring / sizeof *spring, 1, 70);
    check_condition(damper, sizeof damper / sizeof *damper, 0, 72);
    compare(TSXW_SESSION_BOUNDARY, NULL);
    struct force_sample wave = {0, 0, 33, 70};
    compare(TSXW_DEFINE, &wave);
    for (size_t i = 0; i < sizeof sine / sizeof *sine; ++i) {
        wave.bump = sine[i];
        compare(TSXW_UPDATE, &wave);
        compare(TSXW_START, NULL);
    }
    for (unsigned i = 0; i < 14; i++) {
        compare(TSXW_STOP, NULL);
        compare(TSXW_START, NULL);
    }
    finish_effect();
    compare(TSXW_SESSION_BOUNDARY, NULL);
    compare(TSXW_SESSION_END, NULL);
    assert(matched == 263 && fgetc(stdin) == EOF);
}

static unsigned value(const uint8_t *p)
{
    return p[0] + 256u * p[1];
}

static void check_ranges(void)
{
    struct tsxw_report r;
    struct force_sample bad[] = {
        {0,0,0,0}, {1,0,0,0}, {801,0,0,0}, {0,201,0,0}, {0,0,801,70},
        {0,0,100,69}, {0,0,100,0}, {0,0,0,70}, {400,120,0,0}, {400,0,400,70},
    };
    memset(&r, 0xaa, sizeof r);
    assert(!tsxw_encode(NULL, TSXW_STOP, NULL));
    assert(!tsxw_encode(&r, (enum tsxw_command)99, NULL));
    assert(!tsxw_encode(&r, TSXW_DEFINE, NULL));
    assert(!tsxw_encode(&r, TSXW_START, bad));
    for (size_t i = 0; i < sizeof bad / sizeof *bad; i++) {
        assert(!tsxw_encode(&r, TSXW_DEFINE, &bad[i]));
        assert(!tsxw_encode(&r, TSXW_UPDATE, &bad[i]));
    }
    for (size_t i = 0; i < sizeof r.bytes; i++) assert(r.bytes[i] == 0xaa);
    for (unsigned kind = 0; kind < 3; ++kind) {
        unsigned last = 0, saturation = 0;
        unsigned limit = kind == 1 ? DAMPER_LIMIT : SPRING_LIMIT;
        for (unsigned strength = kind ? 1u : 2u; strength <= limit; ++strength) {
            struct force_sample s = {0};
            if (!kind) s.spring = strength;
            else if (kind == 1) s.damper = strength;
            else { s.bump = strength; s.period_ms = 70; }
            assert(tsxw_encode(&r, TSXW_DEFINE, &s));
            unsigned current = value(r.bytes + 4);
            assert(current > last && current < 0x8000);
            last = current;
            if (kind != 2) {
                unsigned level = value(r.bytes + 12);
                assert(level && level >= saturation && level <= 2621);
                saturation = level;
            }
            assert(tsxw_encode(&r, TSXW_UPDATE, &s));
            assert(value(r.bytes + 5) == last);
            if (kind != 2) assert(value(r.bytes + 9) == saturation);
        }
    }
}

int main(void)
{
    check_ranges();
    check_recording();
    check_kerb();
    check_paddles();
#ifndef _WIN32
    check_panel_link();
#endif
    check_hold(TEST_SPRING);
    check_hold(TEST_DAMPER);
    assert(condition_once(TEST_NONE) == BENCH_CANCELLED);
    assert(condition_once(TEST_KERB) == BENCH_CANCELLED);
    printf("TS-XW offline model matched all %u isolated reports.\n", matched);
    return 0;
}
