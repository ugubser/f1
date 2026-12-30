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
static uint64_t first, last, previous_start[CHANNELS], defined[CHANNELS];
static unsigned last_pulse, last_magnitude, played[4], firm, strengths;
static unsigned levels[CHANNELS], pulses, concurrent, combined_damper, combined_bump;
static uint8_t message[128];
static size_t length;
static int quiet;
static struct tsxw_report trace[40];
static uint64_t sent_at[40];
static unsigned tracing, traced;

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
    if (tracing && traced < sizeof trace / sizeof *trace) {
        memcpy(trace[traced].bytes, b, SF_REPORT_BYTES);
        sent_at[traced++] = now;
    }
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
                for (unsigned tyre = 0; tyre < 4; tyre++) {
                    assert(race_word(message + 57 + 2 * tyre) == 19776);
                    assert(race_word(message + 74 + 2 * tyre) == 19776);
                }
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
    unsigned i = state.profile == RACE_ALL ? b[2] - 1u :
                 state.profile == RACE_COLLISION ? PULSE : (unsigned)state.profile - 1u;
    if (b[3] == 0x89 && !b[4]) {
        stops++;
        previous_start[i] = defined[i] = 0;
        levels[i] = 0;
        return 1;
    }
    assert(!cleanup && ((!quiet && state.moving == 2) || (i == PULSE && state.impact)));
    if (length) assert(i != PULSE && previous_start[i] && now - previous_start[i] >= 50);
    assert(now - state.seen < IDLE_MS);
    if (!first) first = now;
    if (i == PULSE) {
        if (b[3] == 0xeb) {
            definitions++;
            assert(race_word(b + 4) == 108 && race_word(b + 10) == 70 && race_word(b + 24) == 70);
        } else if (b[3] == 0x8e) {
            last_pulse = state.channel[PULSE].target;
            assert(last_pulse == 333 || (firm && last_pulse == 733) ||
                   last_pulse == 500 || last_pulse == 650 || last_pulse == 800);
            unsigned setting = (strengths >> (state.impact ? 6 : 4)) & 3;
            unsigned percent = 100 + 50 * setting;
            last_magnitude = (last_pulse * percent + 50) / 100;
            assert(b[4] == 1 && race_word(b + 5) == last_magnitude * 32767 / 10000);
        } else {
            assert(b[3] == 0x89 && b[4] == 1);
            starts++;
            pulses++;
            levels[i] = last_pulse;
            assert(last_magnitude <= 1600);
            if (last_magnitude > 800) assert(firm && !levels[ALIGN] && !levels[DRAG]);
            if (!state.cycles) played[state.impact ? 3 : 2]++;
            assert(state.impact ? last_pulse >= 500 : last_pulse == 333 || last_pulse == 733);
            unsigned cycles = firm && state.impact && last_pulse == 800 ? 5u :
                              firm && state.impact && last_pulse == 733 ? 4u : 3u;
            assert(state.cycles < cycles);
            if (levels[ALIGN] && levels[DRAG]) concurrent++;
        }
    } else {
        unsigned max = i == ALIGN ? 2182u : 655u;
        if (b[3] == 0xe4) {
            assert(!defined[i]);
            defined[i] = now;
            definitions++;
            assert(b[28] == (i == ALIGN ? 6 : 7));
            assert(race_word(b + 30) == 90 && race_word(b + 12) <= max);
        } else if (b[3] == 0x8e) {
            assert(previous_start[i] && b[4] == 0x73 && race_word(b + 9) <= max);
            assert(race_word(b + 9) == race_word(b + 11));
        } else {
            assert(b[3] == 0x89 && b[4] == 1);
            starts++;
            played[i]++;
            assert(levels[i] && defined[i]);
            uint64_t age = now - (previous_start[i] ? previous_start[i] : defined[i]);
            assert(age >= RACE_GAP_MS && age < IDLE_MS);
            previous_start[i] = now;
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
            unsigned slope = i == ALIGN ? (match * 5 * (firm ? 198u : 99u) + 50u) / 100u : match;
            unsigned coefficient = race_word(b + (b[3] == 0xe4 ? 4 : 5));
            assert(coefficient == (slope + 10000) * 65535 / 20001 - 32767 && coefficient < 32768);
        }
    }
    assert(levels[ALIGN] + levels[PULSE] <= 800 && levels[DRAG] <= 200);
    if (!firm) assert(levels[ALIGN] + levels[DRAG] + levels[PULSE] <= 800);
    return 1;
}

static void reset(enum race_profile profile)
{
    now = first = last = 0;
    memset(previous_start, 0, sizeof previous_start);
    memset(defined, 0, sizeof defined);
    memset(played, 0, sizeof played);
    last_pulse = last_magnitude = firm = strengths = 0;
    memset(levels, 0, sizeof levels);
    combined_damper = combined_bump = pulses = concurrent = 0;
    writes = fail_at = starts = stops = definitions = cleanup = 0;
    length = 0;
    quiet = 0;
    tracing = traced = 0;
    memset(&state, 0, sizeof state);
    state.profile = profile;
    memset(groups, 0, sizeof groups);
}

static void sample(uint8_t *p, unsigned amount, unsigned moving)
{
    memset(p, 0, RACE_BYTES);
    memcpy(p, "RAC4", 4);
    for (unsigned i = 0; i < 4; i++) p[4 + i] = (uint8_t)(state.seq >> (8 * i));
    unsigned at = state.profile == RACE_ALL ? 8u : state.profile == RACE_COLLISION ? 12u :
                  8u + 2 * ((unsigned)state.profile - 1);
    p[at] = (uint8_t)amount;
    p[at+1] = (uint8_t)(amount >> 8);
    if (state.profile == RACE_ALL) {
        p[10] = (uint8_t)combined_damper;
        p[12] = (uint8_t)combined_bump;
        p[13] = (uint8_t)(combined_bump >> 8);
    }
    p[14] = (uint8_t)state.profile;
    p[15] = (uint8_t)(moving | (firm ? RACE_FIRM : 0) | strengths);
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
    if ((moving & RACE_IMPACT) && !(moving & RACE_MOVING)) {
        d[4] = 'N';
        d[8] = d[9] = 0;
    }
}

static int tick(unsigned amount, unsigned moving, unsigned response)
{
    if (!race_fresh(&state, now)) return 0;
    if (state.waiting && now - state.asked >= response) {
        uint8_t p[RACE_BYTES];
        sample(p, amount, moving);
        if (!race_accept(&state, p, now)) return 0;
        quiet = !(moving & RACE_MOVING);
    }
    race_ask(&state, now);
    if (!race_step(&state, now)) return 0;
    unsigned activity = race_activity(&state, now);
    if (activity == RACE_ON_KERB) assert((levels[PULSE] == 333 || levels[PULSE] == 733) && played[2]);
    else if (activity == RACE_HIT) assert(levels[PULSE] >= 500 && played[3]);
    else if (activity == RACE_STEERING) assert(previous_start[ALIGN] || previous_start[DRAG]);
    else if (activity == RACE_RECOVERING) assert(!levels[ALIGN] && !levels[DRAG] && !levels[PULSE]);
    else assert(activity == RACE_IDLE);
    return 1;
}

static void finish(int ok)
{
    int motor = state.attempted;
    assert(!memcmp(played, state.starts, sizeof played));
    assert(pulses == state.wave_starts);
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
    assert(played[2] == 3 && starts == 9 && definitions == 3 && stops == 13 && state.frames > 65);
    assert(state.peak == 333 && !state.channel[PULSE].level);
    finish(1);

    reset(RACE_KERB);
    firm = 1;
    for (; now < 900; now++) assert(tick(now < 80 ? 733 : 0, 1, 8));
    assert(played[2] == 1 && pulses == 3 && state.peak == 733);
    /* Losing forward motion midway through the next burst cancels
     * both remaining cycles, even when the car starts again. */
    for (; pulses == 3; now++) assert(now < 1100 && tick(733, 1, 8));
    for (; now < 1600; now++) assert(tick(0, now >= 1300, 8));
    assert(played[2] == 2 && pulses == 4 && !levels[PULSE]);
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
        assert(concurrent == 42 && pulses == 42 && played[2] == 14 && state.peak == 600);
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

/* Inject exactly one edge into the stream, including while stopped. A
 * subsequent idle reply must neither erase the event nor repeat it. */
static void hit(unsigned amount, unsigned flags)
{
    unsigned driving = flags & RACE_MOVING;
    unsigned before = pulses;
    unsigned cycles = firm && amount == 800 ? 5u : firm && amount == 733 ? 4u : 3u;
    for (unsigned i = 0; i < 600; i++, now++) {
        unsigned send = !i ? 1 : 0;
        if (send) assert(state.waiting && now - state.asked >= 1);
        unsigned bump = send ? amount : 0;
        combined_damper = driving && state.profile == RACE_ALL ? 200 : 0;
        combined_bump = bump;
        unsigned level = state.profile == RACE_COLLISION ? bump : driving ? 800 : 0;
        assert(tick(level, send ? flags | RACE_IMPACT : driving, 1));
        if (race_complete(&state)) {
            assert((flags & RACE_CRASH) && i < 550 && pulses == before + cycles);
            return;
        }
    }
    assert(!(flags & RACE_CRASH) && pulses == before + cycles);
}

static void impacts(void)
{
    for (unsigned profile = RACE_ALL; profile <= RACE_COLLISION; profile++) {
        for (unsigned power = 0; power <= 1; power++) {
            reset((enum race_profile)profile);
            firm = power;
            unsigned level = profile == RACE_ALL ? 800 : 0;
            combined_damper = level ? 200 : 0;
            for (; now <= 1600; now++) assert(tick(level, 1, 1));
            if (level) {
                assert(levels[ALIGN] == (firm ? 800u : 600u) && levels[DRAG] == 200);
                assert(race_activity(&state, now) == RACE_STEERING);
                assert(played[0] >= 24 && played[1] >= 24);
                /* Interrupt a playing kerb, ignoring its normal cooldown. */
                combined_bump = firm ? 733 : 333;
                while (!played[2] || !state.waiting) {
                    assert(now < 1800 && tick(level, 1, 1));
                    now++;
                }
            } else {
                assert(!state.attempted && !starts && state.frames && race_activity(&state, now) == RACE_IDLE);
            }
            unsigned light = firm ? 650 : 500, medium = firm ? 733 : 650;
            hit(light, RACE_MOVING);
            assert(played[3] == 1 && last_pulse == light && !levels[PULSE]);
            combined_bump = combined_damper = 0;
            while (!state.waiting) { assert(tick(0, 0, 1)); now++; }
            hit(medium, 0);
            assert(played[3] == 2 && last_pulse == medium && !levels[PULSE]);
            for (unsigned i = 0; i < 500 || !state.waiting; i++, now++) {
                combined_damper = level ? 200 : 0;
                assert(tick(level, 1, 1));
            }
            hit(800, RACE_CRASH);
            assert(state.peak == 800 && played[3] == 3 && last_pulse == 800);
            assert(!levels[ALIGN] && !levels[DRAG] && !levels[PULSE]);
            assert(played[2] == (level ? 1u : 0u));
            if (!state.waiting) assert(race_ask(&state, now + 16));
            uint8_t p[RACE_BYTES];
            sample(p, 0, RACE_MOVING);
            assert(!race_accept(&state, p, now + 17));
            finish(1);
        }
    }
    reset(RACE_COLLISION);
    uint8_t p[RACE_BYTES];
    assert(race_ask(&state, 0));
    sample(p, 500, RACE_IMPACT);
    assert(!race_accept(&state, p, 1)); /* no hit on a new connection */
    sample(p, 0, 0);
    assert(race_accept(&state, p, 1) && race_ask(&state, 16));
    for (unsigned i = 0; i < 9; i++) {
        sample(p, 500, RACE_IMPACT);
        switch (i) {
        case 0: p[15] |= 16; break;
        case 1: p[15] |= RACE_FIRM; break;
        case 2: p[15] |= RACE_CRASH; break;
        case 3: p[15] = 0; break;
        case 4: p[12]++; break;
        case 5: p[16+61] = 1; break;
        case 6: p[16+61] = 2; break;
        case 7: p[16+6] = 2; break;
        case 8: sample(p, 800, RACE_IMPACT | RACE_MOVING | RACE_CRASH); break;
        }
        assert(!race_accept(&state, p, 17));
    }
    sample(p, 500, RACE_IMPACT);
    assert(!race_accept(&state, p, 97) && !state.attempted);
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

/* In these four traces the spring drops out, then needs a new START
 * just before damping expires. Include slow ticks, impacts and LCD
 * fragments. No valid force or contact should be lost in the handoff. */
static void reloading(void)
{
    const unsigned trials[] = {403, 525, 629, 1000};
    for (unsigned t = 0; t < sizeof trials / sizeof *trials; t++) {
        reset(RACE_ALL);
        firm = trials[t] % 2;
        const unsigned hits[] = {firm ? 650u : 500u, firm ? 733u : 650u, 800};
        uint32_t seed = 30287 * trials[t];
        unsigned spring = 0, flags = 0, requested = 0;
        uint64_t contact = 0;
        for (; now < 20000; now += 1u + jitter(&seed) % 9u) {
            if (state.waiting && now - state.asked >= 8) {
                flags = jitter(&seed) % 200 >= 10 || now < 500 ? RACE_MOVING : 0;
                if (now < 19700 && now - contact > 380 && jitter(&seed) % 25 == 0) {
                    flags |= RACE_IMPACT;
                    combined_bump = hits[jitter(&seed) % 3];
                    contact = now;
                    requested++;
                } else {
                    combined_bump = flags && jitter(&seed) % 30 < 5 ? (firm ? 733u : 333u) : 0;
                }
                spring = (flags & RACE_MOVING) && jitter(&seed) % 100 >= 12 ? 333 + jitter(&seed) % 468 : 0;
                combined_damper = (flags & RACE_MOVING) ? 79 + jitter(&seed) % 122 : 0;
            }
            unsigned previous = played[3];
            assert(tick(spring, flags, 8));
            if (previous != played[3]) assert(now - contact < 160);
        }
        assert(requested > 10 && requested == played[3] && state.frames > 100);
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

static void missed_frames(void)
{
    uint8_t p[RACE_BYTES];
    /* Drop a reply with a moving car and an isolated Firm rumble.
     * No pre-stall impact can start on recovery. */
    reset(RACE_ALL);
    firm = 1;
    combined_damper = 200;
    for (; now < 800; now++) assert(tick(800, RACE_MOVING, 1));
    assert(state.life_bp == 9888 && state.temp_milli == 80000);
    combined_bump = 733;
    while (!pulses || !state.waiting) {
        assert(now < 1200 && tick(800, RACE_MOVING, 1));
        now++;
    }
    assert(pulses == 1 && levels[PULSE] == 733 && !levels[ALIGN] && !levels[DRAG] && !length);
    unsigned before = writes, played_before = starts;
    combined_bump = 800;
    sample(p, 800, RACE_MOVING | RACE_IMPACT);
    now += 125;
    assert(!race_step(&state, now) && !race_accept(&state, p, now));
    assert(race_resync(&state, now) && state.game_gaps == 1 && !state.renewal_gaps);
    assert(writes == before + 6 && !levels[ALIGN] && !levels[DRAG] && !levels[PULSE]);
    assert(state.sync == DISCARD_OUTSTANDING && race_activity(&state, now) == RACE_RECOVERING);
    p[16+78] ^= 1;
    assert(!race_accept(&state, p, now)); /* Even an old reply must match the session. */
    p[16+78] ^= 1;
    assert(race_accept(&state, p, now) && state.sync == AWAIT_FRESH && !state.impact);
    assert(race_step(&state, now) && writes == before + 6);
    assert(race_ask(&state, now));
    /* A second slow answer still cannot rearm a slot. */
    now += 85;
    sample(p, 800, RACE_MOVING | RACE_IMPACT);
    assert(race_accept(&state, p, now) && state.sync && !state.impact);
    assert(race_ask(&state, now));
    combined_bump = 0;
    sample(p, 800, RACE_MOVING);
    now++;
    assert(race_accept(&state, p, now) && !state.sync && state.moving == 1);
    assert(race_step(&state, now) && starts == played_before && !state.channel[ALIGN].level);
    for (unsigned i = 0; i < 500; i++, now++) assert(tick(800, RACE_MOVING, 1));
    assert(levels[ALIGN] && levels[DRAG] && starts > played_before && pulses == 1);
    assert(!played[3] && played[2] == 1);
    /* A missed condition deadline with fresh game data is distinct. */
    while (state.waiting) { assert(tick(800, RACE_MOVING, 1)); now++; }
    now = state.channel[DRAG].played + IDLE_MS;
    assert(!race_game_late(&state, now) && race_resync(&state, now));
    assert(state.sync == AWAIT_FRESH && state.renewal_gaps == 1);
    before = writes;
    now = state.recover_until;
    assert(!race_step(&state, now) && !race_resync(&state, now) && writes == before);
    finish(1);

    /* A stalled crash is terminal. It must never silently rearm. */
    reset(RACE_COLLISION);
    for (; now < 300 || !state.waiting; now++) assert(tick(0, RACE_MOVING, 1));
    assert(tick(800, RACE_CRASH | RACE_IMPACT, 1));
    assert(state.terminal);
    now += 100;
    assert(!race_resync(&state, now) && !race_step(&state, now));
    finish(1);

    for (unsigned stop = 1; stop <= 6; stop++) {
        reset(RACE_ALL);
        combined_damper = 200;
        for (; now < 500; now++) assert(tick(800, RACE_MOVING, 1));
        fail_at = writes + stop;
        now += 100;
        assert(!race_resync(&state, now) && writes == fail_at - stop + 6);
        assert(!state.sync && !race_step(&state, now));
        finish(1);
    }
}

/* Compare the actual mixed-mode wire traffic with standalone tests 3
 * and 4, including every byte between the first STOP and final stops. */
static void expect_report(unsigned at, enum tsxw_command cmd, unsigned level)
{
    struct tsxw_report expected;
    struct force_sample wave = {0, 0, level, 70};
    assert(tsxw_encode(&expected, cmd, level ? &wave : NULL));
    expected.bytes[2] = 3;
    assert(at < traced && !memcmp(trace[at].bytes, expected.bytes, SF_REPORT_BYTES));
}

static void isolated_rumble(void)
{
    for (unsigned impact = 0; impact <= 1; impact++) {
        reset(RACE_ALL);
        firm = 1;
        combined_damper = 200;
        for (; now < 1300 || !state.waiting || !length; now++) {
            assert(now < 1500 && tick(800, RACE_MOVING, 1));
        }
        assert(levels[ALIGN] && levels[DRAG]);
        tracing = 1;
        combined_bump = impact ? 800 : 733;
        assert(tick(800, RACE_MOVING | (impact ? RACE_IMPACT : 0), 1));
        combined_bump = 0;
        unsigned frames = state.frames;
        for (unsigned i = 0; i < 750; i++) {
            now++;
            assert(tick(800, RACE_MOVING, 1));
        }
        tracing = 0;
        assert(levels[ALIGN] && levels[DRAG] && state.frames > frames + 2);
        unsigned at = 0;
        while (at < traced && !(trace[at].bytes[2] == 3 && trace[at].bytes[3] == 0xeb)) at++;
        assert(at && at < traced);
        expect_report(at - 1, TSXW_STOP, 0);
        expect_report(at++, TSXW_DEFINE, 33);
        expect_report(at++, TSXW_UPDATE, impact ? 800 : 733);
        assert(pulses == (impact ? 5u : 3u) && played[impact ? 3 : 2] == 1);
        for (unsigned n = 0; n < pulses; n++) {
            expect_report(at, TSXW_START, 0);
            expect_report(at + 1, TSXW_STOP, 0);
            assert(sent_at[at + 1] - sent_at[at] == 70);
            assert(sent_at[at] - sent_at[at - 1] == RACE_GAP_MS);
            at += 2;
        }
        expect_report(at, TSXW_STOP, 0);
        finish(1);
    }
}

static void rumble_strengths(void)
{
    uint8_t p[RACE_BYTES];
    reset(RACE_ALL);
    firm = 1;
    assert(race_ask(&state, 0));
    sample(p, 0, RACE_MOVING);
    for (unsigned mask = 0x30; mask <= 0xc0; mask *= 4) {
        p[15] = (uint8_t)(RACE_MOVING | RACE_FIRM | mask);
        assert(!race_accept(&state, p, 1));
    }
    p[15] = RACE_MOVING | 0x10;
    assert(!race_accept(&state, p, 1)); /* Standard never scales. */
    p[15] = RACE_MOVING | RACE_FIRM | 0x10;
    assert(race_accept(&state, p, 1) && race_ask(&state, 16));
    sample(p, 0, RACE_MOVING);
    assert(!race_accept(&state, p, 17)); /* No strength change mid-run. */

    for (unsigned k = 1; k <= 2; k++) {
        reset(RACE_ALL);
        firm = 1;
        strengths = (k << 4) | ((3 - k) << 6);
        combined_damper = 200;
        /* Two separate entries 340 ms apart. Do not repeat a held kerb. */
        for (; now < 1650 || !state.waiting; now++) {
            combined_bump = (now >= 600 && now < 670) || (now >= 940 && now < 1400) ? 733 : 0;
            assert(tick(800, RACE_MOVING, 1));
        }
        assert(played[2] == 2 && pulses == 6);
        assert(state.peak == (k == 1 ? 1100u : 1466u));
        assert(levels[ALIGN] && levels[DRAG]);
        hit(650, RACE_MOVING);
        assert(last_magnitude == (k == 1 ? 1300u : 975u));
        while (!state.waiting) { assert(tick(800, RACE_MOVING, 1)); now++; }
        hit(733, RACE_MOVING);
        assert(last_magnitude == (k == 1 ? 1466u : 1100u));
        while (!state.waiting) { assert(tick(800, RACE_MOVING, 1)); now++; }
        hit(800, RACE_CRASH);
        assert(last_magnitude == (k == 1 ? 1600u : 1200u));
        assert(played[3] == 3 && pulses == 18);
        finish(1);
    }
}

static void interrupted_input(void)
{
    for (int delayed = 0; delayed <= 1; delayed++) {
        reset(RACE_ALL);
        firm = 1;
        combined_damper = 200;
        for (; now < 800; now++) {
            if (now % 250 == 0) race_input_report(&state, now, 1);
            assert(tick(800, RACE_MOVING, 1));
        }
        assert(levels[ALIGN] && levels[DRAG] && race_input_ready(&state, now));
        if (delayed) {
            race_input_report(&state, now, 0);
            /* Queued callbacks cannot hide a gap before cleanup. */
            race_input_report(&state, now, 1);
            race_input_report(&state, now, 1);
        } else {
            for (; now <= state.hid.last + RACE_HID_MS; now++) assert(tick(800, RACE_MOVING, 1));
        }
        unsigned before = starts;
        assert(!race_fresh(&state, now) && race_resync(&state, now));
        assert(state.sync == AWAIT_INPUT && state.hid.gaps == 1 && state.hid.delayed == (unsigned)delayed);
        assert(!levels[ALIGN] && !levels[DRAG] && !levels[PULSE]);
        uint64_t resumed = now;
        combined_bump = 800;
        for (; now < resumed + 500; now++) {
            if (now == resumed + 250) race_input_report(&state, now, 1);
            assert(tick(800, RACE_MOVING | RACE_IMPACT, 1) && starts == before);
        }
        assert(!race_input_ready(&state, now) && state.sync == AWAIT_INPUT);
        race_input_report(&state, now, 1);
        combined_bump = 0;
        for (; now < resumed + 800; now++) assert(tick(800, RACE_MOVING, 1));
        assert(!state.sync && levels[ALIGN] && levels[DRAG] && !pulses);
        /* A real contact after recovery must still play in full. */
        for (unsigned i = 0; i < 600; i++, now++) {
            if (i % 250 == 0) race_input_report(&state, now, 1);
            combined_bump = i < 70 ? 733 : 0;
            assert(tick(800, RACE_MOVING, 1));
        }
        assert(played[2] == 1 && !played[3] && pulses == 3);
        /* A persistent loss never re-arms without new reports. */
        while (now <= state.hid.last + RACE_HID_MS) {
            assert(tick(800, RACE_MOVING, 1));
            now++;
        }
        assert(race_resync(&state, now));
        now = state.recover_until;
        assert(!race_step(&state, now) && !race_resync(&state, now));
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
    assert(!race_step(&state, 81) && !race_complete(&state));
    reset(RACE_KERB);
    assert(race_ask(&state, 0));
    sample(p, 334, 1);
    assert(!race_accept(&state, p, 1));
    sample(p, 733, 1);
    assert(!race_accept(&state, p, 1)); /* Firm only */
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
    impacts();
    isolated_rumble();
    rumble_strengths();
    interrupted_input();
    changing_grip();
    reloading();
    missed_frames();
    failures();
    puts("Racing feedback and display passed with a simulated clock, wheel and USB failures.");
    return 0;
}
