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
static uint64_t first, last, previous_start;
static uint8_t message[128];
static size_t length;
static int quiet;

static int race_write(const uint8_t *b)
{
    assert(b[0] == 0x60);
    if (cleanup) {
        if (cleanup <= 2) assert(!memcmp(b, "\x60\0\1\x89\0", 5));
        if (cleanup == 3) assert(b[1] == 1 && b[2] == 5);
        if (cleanup == 4) assert(b[1] == 1 && b[2] == 0);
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
    assert(b[1] == 0 && b[2] == 1);
    if (b[3] == 0x89 && !b[4]) {
        stops++;
        previous_start = 0;
        return 1;
    }
    assert(!quiet && !cleanup && !length && state.moving == 2);
    assert(now - state.seen < IDLE_MS);
    if (!first) first = now;
    if (state.profile == RACE_KERB) {
        if (b[3] == 0xeb) {
            definitions++;
            assert(race_word(b + 4) == 108 && race_word(b + 10) == 70 && race_word(b + 24) == 70);
        } else if (b[3] == 0x8e) {
            assert(b[4] == 1 && race_word(b + 5) == 1091);
        } else {
            assert(b[3] == 0x89 && b[4] == 1);
            starts++;
        }
    } else {
        unsigned max = state.profile == RACE_SPRING ? 2182u : 655u;
        if (previous_start) assert(now - previous_start >= 20 && now - previous_start < IDLE_MS);
        previous_start = now;
        if (b[3] == 0xe4) {
            definitions++;
            assert(b[28] == (state.profile == RACE_SPRING ? 6 : 7));
            assert(race_word(b + 30) == 90 && race_word(b + 12) <= max);
        } else if (b[3] == 0x8e) {
            assert(b[4] == 0x73 && race_word(b + 9) <= max);
            assert(race_word(b + 9) == race_word(b + 11));
        } else {
            assert(b[3] == 0x89 && b[4] == 1);
            starts++;
        }
    }
    return 1;
}

static void reset(enum race_profile profile)
{
    now = first = last = previous_start = 0;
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
    memcpy(p, "RAC1", 4);
    for (unsigned i = 0; i < 4; i++) p[4 + i] = (uint8_t)(state.seq >> (8 * i));
    p[8] = (uint8_t)amount;
    p[9] = (uint8_t)(amount >> 8);
    p[10] = (uint8_t)state.profile;
    p[11] = (uint8_t)moving;
    uint8_t *d = p + 12;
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
    assert(cleanup == (motor ? 5u : 1u));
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
            if (now == 6000) assert(state.level && state.peak == limit);
            if (now == 8000) assert(!state.level && stops >= 3);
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
    assert(state.peak == 333 && !state.level);
    finish(1);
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
    for (int i = 0; i < 13; i++) {
        sample(p, 800, 1);
        switch (i) {
        case 0: p[0] = 'X'; break;
        case 1: p[4]++; break;
        case 2: p[10]++; break;
        case 3: p[11] = 0; break;
        case 4: p[12]++; break;
        case 5: p[12+4] = 'R'; break;
        case 6: p[12+6] = 2; break;
        case 7: p[12+9] = 0; break;
        case 8: p[12+61] = 1; break;
        case 9: p[12+61] = 2; break;
        case 10: p[8]++; break;
        case 11: p[9] = 0; break;
        case 12: p[12+60] = 6; break;
        }
        assert(!race_accept(&state, p, 1));
    }
    sample(p, 800, 1);
    assert(!race_accept(&state, p, 80));
    assert(race_accept(&state, p, 1) && !race_accept(&state, p, 2));
    assert(race_step(&state, 2) && !state.attempted);
    assert(race_ask(&state, 16));
    sample(p, 800, 1);
    p[12+78] = 2;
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
    failures();
    puts("Racing feedback and display passed with a simulated clock, wheel and USB failures.");
    return 0;
}
