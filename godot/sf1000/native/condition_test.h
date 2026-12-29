/* One spring OR damper per explicit request, with physical hold-to-run.
 * Include after bench_test.h. No transport, file input or game settings. */
enum paddle_phase {
    RELEASE_ALL, LEARN_PRESS, LEARN_RELEASE, REST, WAIT_PRESS, PRESSED, PLAYING
};

enum paddle_fault {
    PADDLE_OK, PADDLE_FORMAT, PADDLE_UNEXPECTED, PADDLE_RELEASED, PADDLE_STALE,
    PADDLE_TRAVEL, PADDLE_JUMP, PADDLE_DELAYED
};

/* A quiet B692 can go 250 ms between reports. The independent 80 ms
 * effect renewal watchdog still applies even with fresh HID input. */
enum {
    INPUT_GAP_MS = 325, CENTRE_BAND = 3276, TRAVEL_LIMIT = 8192, MAX_STEP = 4096,
    HOLD_MS = 5000, RAMP_INTERVAL = 20, REFRESH_INTERVAL = 32,
    MAX_WRITES = 3 + HOLD_MS / RAMP_INTERVAL + 4
};

struct paddle_hold {
    enum paddle_phase phase;
    enum paddle_fault fault;
    unsigned mask, buttons, latest, peak, samples, reports;
    uint64_t last, changed, longest_gap, silence;
};

static unsigned distance_between(unsigned a, unsigned b)
{
    return a > b ? a - b : b - a;
}

static int near_centre(const struct paddle_hold *p)
{
    return distance_between(p->latest, 32768) <= CENTRE_BAND;
}

/* On B692 report 7 the 13 button bits follow five 16-bit fields. A tap
 * identifies one digital switch. Off-centre presses before playback
 * require a release and fresh press. No accumulated stillness test.
 * During playback latch every release or fault, even across queued input. */
static void paddle_sample(struct paddle_hold *p, const uint8_t *b, size_t length, uint64_t ms)
{
    if (p->fault) return;
    if (!b || length != 15 || b[0] != 7) {
        p->fault = PADDLE_FORMAT;
        return;
    }
    if (p->reports) {
        if (ms < p->last) { p->fault = PADDLE_DELAYED; return; }
        uint64_t gap = ms - p->last;
        if (gap > p->longest_gap) p->longest_gap = gap;
        if (gap > INPUT_GAP_MS) { p->fault = PADDLE_STALE; return; }
    }
    unsigned buttons = b[11] + 256u * (b[12] & 31u);
    unsigned x = b[1] + 256u * b[2];
    unsigned step = distance_between(x, p->latest);
    unsigned offset = distance_between(x, 32768);
    if (!p->reports || buttons != p->buttons) p->changed = ms;
    p->reports++;
    p->buttons = buttons;
    p->latest = x;
    p->last = ms;
    switch (p->phase) {
    case RELEASE_ALL:
    case REST:
        break;
    case LEARN_PRESS:
        if (!buttons) break;
        if (buttons & (buttons - 1u)) { p->phase = RELEASE_ALL; break; }
        p->mask = buttons;
        p->phase = LEARN_RELEASE;
        break;
    case LEARN_RELEASE:
        if (!buttons) p->phase = REST;
        else if (buttons != p->mask) p->phase = RELEASE_ALL;
        break;
    case WAIT_PRESS:
    case PRESSED:
        if (!buttons) p->phase = WAIT_PRESS;
        else if (buttons == p->mask && near_centre(p)) p->phase = PRESSED;
        else p->phase = REST;
        break;
    case PLAYING:
        if (!buttons) { p->fault = PADDLE_RELEASED; break; }
        if (buttons != p->mask) { p->fault = PADDLE_UNEXPECTED; break; }
        if (offset > TRAVEL_LIMIT) { p->fault = PADDLE_TRAVEL; break; }
        if (step > MAX_STEP) { p->fault = PADDLE_JUMP; break; }
        if (offset > p->peak) p->peak = offset;
        p->samples++;
        break;
    }
}

static int paddle_recent(const struct paddle_hold *p, uint64_t now)
{
    return !p->fault && p->reports && now >= p->last && now - p->last <= INPUT_GAP_MS;
}

/* Latch silence at the moment of cancellation. Later reports and cleanup
 * must not lengthen it or turn a physical release into a timing error. */
static void paddle_interrupted(struct paddle_hold *p, uint64_t now)
{
    if (p->fault) return;
    if (now < p->last) { p->fault = PADDLE_DELAYED; return; }
    if (!p->reports || now - p->last <= INPUT_GAP_MS) { p->fault = PADDLE_FORMAT; return; }
    p->silence = now - p->last;
    p->fault = PADDLE_STALE;
}

/* Called only while the operator is preparing a new, single test. */
static void paddle_prepare(struct paddle_hold *p, uint64_t now)
{
    if (!paddle_recent(p, now) || p->reports < 2) return;
    if (!p->buttons && now - p->changed >= 200) {
        if (p->phase == RELEASE_ALL) p->phase = LEARN_PRESS;
        else if (p->phase == REST) p->phase = WAIT_PRESS;
    }
    /* Require a second held report. A lone down edge followed by a lost
     * USB connection must never be enough to start an effect. */
    if (p->phase == PRESSED && p->buttons && p->buttons == p->mask &&
        near_centre(p) && p->last - p->changed >= 180) {
        p->phase = PLAYING;
        p->peak = distance_between(p->latest, 32768);
    }
}

static int paddle_live(const struct paddle_hold *p, uint64_t now)
{
    return p->phase == PLAYING && p->mask && p->buttons == p->mask && paddle_recent(p, now);
}

/* Complete isolated Windows ramps. Do not exceed the recorded plateaus
 * or change the device gain. Each definition requests 90 ms. */
static const unsigned springs[] = {
    333,350,366,383,400,416,433,450,466,483,500,516,533,550,566,
    583,600,616,633,650,667,683,700,716,733,750,766,783,800
};
static const unsigned dampers[] = {
    79,83,87,92,96,100,104,108,113,117,121,125,129,133,137,
    142,146,150,154,158,162,167,171,175,179,183,188,192,196,200
};

static unsigned ramp_count(enum bench_effect effect)
{
    if (effect == TEST_SPRING) return sizeof springs / sizeof *springs;
    if (effect == TEST_DAMPER) return sizeof dampers / sizeof *dampers;
    return 0;
}

static struct force_sample ramp_step(enum bench_effect effect, unsigned step)
{
    struct force_sample s = {0};
    if (step < ramp_count(effect)) {
        if (effect == TEST_SPRING) s.spring = springs[step];
        else s.damper = dampers[step];
    }
    return s;
}

static enum bench_result condition_once(enum bench_effect effect)
{
    const enum tsxw_command setup[] = {TSXW_SESSION_BEGIN, TSXW_SESSION_BOUNDARY, TSXW_STOP};
    unsigned steps = ramp_count(effect);
    if (!steps || !bench_ready()) return BENCH_CANCELLED;
    uint64_t begin = clock_ms();
    for (size_t i = 0; i < sizeof setup / sizeof *setup; i++) {
        if (!bench_send(setup[i], NULL)) return finish_test(BENCH_FAILED);
        bench_wait(clock_ms() + 8, 1);
        if (!bench_ready()) return finish_test(BENCH_CANCELLED);
        if (clock_ms() - begin >= IDLE_MS) return finish_test(BENCH_LATE);
    }
    uint64_t previous = begin;
    for (unsigned i = 0; i < MAX_WRITES - 7; i++) {
        if (!bench_ready()) return finish_test(BENCH_CANCELLED);
        uint64_t now = clock_ms();
        if (now - previous >= IDLE_MS) return finish_test(BENCH_LATE);
        if (now - begin + EFFECT_US / 1000u > HOLD_MS) break;
        const struct force_sample s = ramp_step(effect, i);
        enum tsxw_command cmd = i == 0 ? TSXW_DEFINE : i < steps ? TSXW_UPDATE : TSXW_START;
        if (!bench_send(cmd, cmd == TSXW_START ? NULL : &s)) return finish_test(BENCH_FAILED);
        previous = now;
        /* Never catch up on late writes with a burst. */
        bench_wait(now + (i < steps ? RAMP_INTERVAL : REFRESH_INTERVAL), 1);
    }
    bench_wait(begin + HOLD_MS, 1);
    return finish_test(bench_ready() ? BENCH_COMPLETE : BENCH_CANCELLED);
}
