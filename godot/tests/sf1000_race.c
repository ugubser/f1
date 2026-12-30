/* The real race scheduler, encoder and simulated USB endpoint. No device
 * APIs, sockets, recordings or clocks from the system are linked here. */
#ifdef NDEBUG
#undef NDEBUG
#endif
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static uint64_t now;
static int race_write(const uint8_t *bytes);
static void delay_ms(unsigned ms) { now += ms; }
#include "../sf1000/native/race_feedback.h"

static struct race_state state;
static unsigned writes, fail_at, starts, stops, definitions, groups[4], cleanup;
static uint64_t first, last, previous_start[CHANNELS];
static unsigned levels[CHANNELS], pulses, concurrent, combined_damper, combined_bump;
static uint8_t message[128];
static size_t length;
static int quiet;

static int race_write(const uint8_t *b)
{
    assert(b[0] == 0x60);
    if (cleanup) {
        unsigned n = race_slots(&state);
        if (cleanup <= 2 * n) {
            assert(!b[1] && b[2] == 1 + (cleanup - 1) % n && b[3] == 0x89 && !b[4]);
        }
        if (cleanup == 2 * n + 1) assert(b[1] == 1 && b[2] == 5);
        if (cleanup == 2 * n + 2) assert(b[1] == 1 && !b[2]);
        cleanup++;
    } else {
        if (writes) assert(now >= last + RACE_GAP_MS);
        last = now;
    }
    if (++writes == fail_at) return 0;
    if (b[2] == 0x42) {
        if (!length) assert(b[4] == 0xd0 && b[5] == 0x63);
        assert(b[3] && b[3] <= 32 && length + b[3] <= sizeof message);
        memcpy(message + length, b + 4, b[3]);
        length += b[3];
        if (length == race_word(message + 2)) {
            static const uint8_t initial[] = {0x54,0x50,0x50,0x43};
            unsigned group = state.frames % 4;
            assert(message[35] == initial[group]);
            if (group == 1) {
                assert(!memcmp(message + 42, "MEDIUM", 6));
                assert(race_word(message + 55) == 36 && race_word(message + 72) == 77);
                assert(race_word(message + 57) + race_word(message + 74) == 20000);
            }
            if (group == 2) assert(race_word(message + 54) == 37);
            uint8_t expected[SF_DISPLAY_BYTES];
            assert(sf_pack_classic(expected, sizeof expected, message, length));
            groups[group]++;
            length = 0;
        }
        return 1;
    }
    if (b[1] == 1) {
        assert(b[2] == 4 || b[2] == 5 || !b[2]);
        return 1;
    }
    assert(b[1] == 0 && b[2] >= 1 && b[2] <= race_slots(&state));
    unsigned i = state.profile == RACE_ALL ? b[2] - 1u : (unsigned)state.profile - 1u;
    if (b[3] == 0x89 && !b[4]) {
        stops++;
        previous_start[i] = 0;
        levels[i] = 0;
        return 1;
    }
    assert(!quiet && !cleanup && state.moving == 2);
    if (length) assert(i != PULSE && previous_start[i] && now - previous_start[i] >= 50);
    assert(now - state.seen < IDLE_MS);
    if (!first) first = now;
    if (i == PULSE) {
        if (b[3] == 0xeb) {
            definitions++;
            assert(race_word(b + 4) == 108 && race_word(b + 10) == 70 && race_word(b + 24) == 70);
        } else if (b[3] == 0x8e) {
            assert(b[4] == 1 && race_word(b + 5) == 1091);
        } else {
            assert(b[3] == 0x89 && b[4] == 1);
            starts++;
            pulses++;
            levels[i] = 333;
            if (levels[ALIGN] && levels[DRAG]) concurrent++;
        }
    } else {
        unsigned max = i == ALIGN ? 2182u : 655u;
        if (previous_start[i]) assert(now - previous_start[i] >= 20 && now - previous_start[i] < IDLE_MS);
        previous_start[i] = now;
        if (b[3] == 0xe4) {
            definitions++;
            assert(b[28] == (i == ALIGN ? 6 : 7));
            assert(race_word(b + 30) == 90 && race_word(b + 12) <= max);
        } else if (b[3] == 0x8e) {
            assert(b[4] == 0x73 && race_word(b + 9) <= max);
            assert(race_word(b + 9) == race_word(b + 11));
        } else {
            assert(b[3] == 0x89 && b[4] == 1);
            starts++;
            assert(levels[i]);
        }
        if (b[3] != 0x89) {
            /* Decode the saturation on the wire, independent of scheduler state. */
            unsigned sat = race_word(b + (b[3] == 0xe4 ? 12 : 9));
            const unsigned *ramp = i == ALIGN ? springs : dampers;
            size_t n = i == ALIGN ? sizeof springs / sizeof *springs : sizeof dampers / sizeof *dampers;
            unsigned match = 0;
            for (size_t j = 0; j < n; j++) {
                unsigned request = i == ALIGN ? ramp[j] * 5 / 6 : ramp[j];
                if (request * 32768 / 10001 == sat) match = ramp[j];
            }
            assert(match);
            levels[i] = match;
        }
    }
    assert(levels[ALIGN] + levels[DRAG] + levels[PULSE] <= 800);
    return 1;
}

static void reset(enum race_profile profile)
{
    now = first = last = 0;
    memset(previous_start, 0, sizeof previous_start);
    memset(levels, 0, sizeof levels);
    combined_damper = combined_bump = pulses = concurrent = 0;
    writes = fail_at = starts = stops = definitions = cleanup = 0;
    length = 0;
    quiet = 0;
    memset(&state, 0, sizeof state);
    state.profile = profile;
    memset(groups, 0, sizeof groups);
}

static void sample(uint8_t *p, unsigned amount, unsigned moving)
{
    memset(p, 0, RACE_BYTES);
    memcpy(p, "RAC2", 4);
    for (unsigned i = 0; i < 4; i++) p[4 + i] = (uint8_t)(state.seq >> (8 * i));
    unsigned at = state.profile == RACE_ALL ? 8u : 8u + 2 * ((unsigned)state.profile - 1);
    p[at] = (uint8_t)amount;
    p[at+1] = (uint8_t)(amount >> 8);
    if (state.profile == RACE_ALL) {
        p[10] = (uint8_t)combined_damper;
        p[12] = (uint8_t)combined_bump;
        p[13] = (uint8_t)(combined_bump >> 8);
    }
    p[14] = (uint8_t)state.profile;
    p[15] = (uint8_t)moving;
    uint8_t *d = p + 16;
    memcpy(d, "DRV24", 5);
    d[8] = 200;
    d[9] = 5;
    d[14] = 1;
    d[16] = 3;
    d[18] = 20;
    d[60] = 2;
    d[62] = 112; /* 1.12% wear */
    d[64] = 0x80;
    d[65] = 0x38;
    d[66] = 1;
}

static int tick(unsigned amount, unsigned moving, unsigned response)
{
    if (!race_fresh(&state, now)) return 0;
    if (state.waiting && now - state.asked >= response) {
        uint8_t p[RACE_BYTES];
        sample(p, amount, moving);
        if (!race_accept(&state, p, now)) return 0;
        quiet = !moving;
    }
    race_ask(&state, now);
    return race_step(&state, now);
}

static void finish(int ok)
{
    int motor = state.attempted;
    cleanup = 1;
    assert(race_finish(&state) == ok);
    assert(cleanup == (motor ? 2 * race_slots(&state) + 3 : 1u));
}

static void conditions(enum race_profile profile)
{
    unsigned limit = profile == RACE_SPRING ? 800u : 200u;
    for (unsigned lag = 1; lag <= 61; lag += 10) {
        reset(profile);
        for (; now < 15000; now++) {
            unsigned rolling = (now >= 500 && now < 7000) || now >= 9000;
            unsigned amount = rolling ? (now >= 5000 && now < 7000 ? limit / 2 : limit) : 0;
            assert(tick(amount, rolling, lag));
            if (now == 495) assert(!state.attempted && !first);
            if (now == 6000) assert(state.channel[profile - 1].level && state.peak == limit);
            if (now == 8000) assert(!state.channel[profile - 1].level && stops >= 3);
        }
        assert(first >= 500 && definitions == 2 && starts > 120);
        assert(state.frames >= 200 && state.frames <= 300);
        for (size_t i = 0; i < 4; i++) assert(groups[i] >= 50);
        finish(1);
    }
}

static void kerbs(void)
{
    reset(RACE_KERB);
    for (; now < 4000; now++) {
        int touch = (now >= 200 && now < 1000) || (now >= 1100 && now < 1140) ||
                    (now >= 1300 && now < 1350) || (now >= 2500 && now < 2570);
        assert(tick(touch ? 333u : 0u, 1, 8));
    }
    assert(starts == 3 && definitions == 3 && stops == 7 && state.frames > 65);
    assert(state.peak == 333 && !state.channel[PULSE].level);
    finish(1);
}

static void combined(void)
{
    for (unsigned step = 1; step <= 5; step++) {
        reset(RACE_ALL);
        for (; now < 15000; now += step) {
            unsigned rolling = now < 7000 || now >= 8000;
            combined_damper = rolling ? 200 : 0;
            combined_bump = rolling && now % 1000 >= 500 && now % 1000 < 600 ? 333 : 0;
            assert(tick(rolling ? 800u : 0, rolling, 8));
            if (now >= 3400 && now < 3400+step) {
                assert(levels[ALIGN] >= 550 && levels[DRAG] >= 188);
            }
            if (now >= 7200 && now < 8000) assert(!levels[ALIGN] && !levels[DRAG] && !levels[PULSE]);
        }
        assert(concurrent == 14 && pulses == 14 && state.peak == 600);
        assert(definitions == 18 && state.frames >= 200 && state.frames <= 300);
        for (size_t i = 0; i < 4; i++) assert(groups[i] >= 50);
        finish(1);
    }
    for (unsigned fail = 1; fail <= 150; fail++) {
        reset(RACE_ALL);
        fail_at = fail;
        combined_damper = 120;
        for (; now < 3500; now++) {
            combined_bump = now % 500 < 70 ? 333 : 0;
            if (!tick(750, 1, 1)) break;
        }
        assert(writes == fail && now < 3500);
        finish(1);
    }
    for (unsigned fail = 1; fail <= 8; fail++) {
        reset(RACE_ALL);
        combined_damper = 200;
        for (; now < 600; now++) assert(tick(800, 1, 1));
        assert(!race_step(&state, now + 80));
        fail_at = writes + fail;
        finish(0);
    }
}

/* Exercise the precise case where an unloading spring, a new kerb
 * pulse and an LCD burst compete with the continuous damper. */
static uint32_t jitter(uint32_t *seed)
{
    *seed = *seed * 1664525u + 1013904223u;
    return *seed >> 8;
}

static void changing_grip(void)
{
    for (unsigned step = 1; step <= 9; step++) {
        reset(RACE_ALL);
        uint32_t seed = 1032;
        unsigned spring = 0;
        for (; now < 60000; now += 1u + jitter(&seed) % step) {
            if (state.waiting && now - state.asked >= 8) {
                spring = jitter(&seed) % 100u >= 17u ? 333 + jitter(&seed) % 468u : 0;
                combined_damper = 79 + jitter(&seed) % 122u;
                combined_bump = jitter(&seed) % 30u < 5 ? 333 : 0;
            }
            assert(tick(spring, 1, 8));
        }
        assert(state.frames > 360 && concurrent > 20 && levels[DRAG]);
        finish(1);
    }
}

static void failures(void)
{
    for (unsigned failed = 1; failed <= 150; failed++) {
        reset(RACE_SPRING);
        fail_at = failed;
        for (; now < 3500; now++) if (!tick(800, 1, 8)) break;
        assert(writes == failed && now < 3500);
        finish(1);
    }
    for (unsigned failed = 1; failed <= 4; failed++) {
        reset(RACE_DAMPER);
        for (; now < 600; now++) assert(tick(200, 1, 1));
        fail_at = writes + failed;
        finish(0);
    }
    for (unsigned t = 0; t < 900; t++) {
        reset(RACE_SPRING);
        for (; now < t; now++) assert(tick(780, 1, 8));
        finish(1);
    }
}

static void validation(void)
{
    uint8_t p[RACE_BYTES];
    reset(RACE_SPRING);
    assert(race_ask(&state, now) && !race_ask(&state, now));
    for (int i = 0; i < 16; i++) {
        sample(p, 800, 1);
        switch (i) {
        case 0: p[0] = 'X'; break;
        case 1: p[4]++; break;
        case 2: p[14]++; break;
        case 3: p[15] = 0; break;
        case 4: p[16]++; break;
        case 5: p[16+4] = 'R'; break;
        case 6: p[16+6] = 2; break;
        case 7: p[16+9] = 0; break;
        case 8: p[16+61] = 1; break;
        case 9: p[16+61] = 2; break;
        case 10: p[8]++; break;
        case 11: p[9] = 0; break;
        case 12: p[16+60] = 6; break;
        case 13: p[10] = 79; break;
        case 14: p[12] = 77; p[13] = 1; break;
        case 15: p[15] = 2; break;
        }
        assert(!race_accept(&state, p, 1));
    }
    sample(p, 800, 1);
    assert(!race_accept(&state, p, 80));
    assert(race_accept(&state, p, 1) && !race_accept(&state, p, 2));
    assert(race_step(&state, 2) && !state.attempted);
    assert(race_ask(&state, 16));
    sample(p, 800, 1);
    p[16+78] = 2;
    assert(!race_accept(&state, p, 17));
    assert(!race_step(&state, 81));
    reset(RACE_KERB);
    assert(race_ask(&state, 0));
    sample(p, 334, 1);
    assert(!race_accept(&state, p, 1));
    reset(RACE_DAMPER);
    assert(race_ask(&state, 0));
    sample(p, 201, 1);
    assert(!race_accept(&state, p, 1));
    reset(RACE_SPRING);
    for (; now < 1000; now++) assert(tick(800, 1, 4));
    assert(state.effects && !race_step(&state, now + 80));
    finish(1);
}

int main(void)
{
    validation();
    conditions(RACE_SPRING);
    conditions(RACE_DAMPER);
    kerbs();
    combined();
    changing_grip();
    failures();
    puts("Racing feedback and display passed with a simulated clock, wheel and USB failures.");
    return 0;
}
