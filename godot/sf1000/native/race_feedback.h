/* One USB writer for both the SF1000 display and TS-XW effects.
 * The platform supplies race_write(), a bounded write of ONE 64-byte report.
 * The same scheduler runs with a fake transport and clock in the tests. */
#include "tsxw_effects.h"
#include "telemetry.h"
#include "condition_levels.h"

enum race_profile { RACE_SPRING = 1, RACE_DAMPER, RACE_KERB, RACE_ALL, RACE_COLLISION };
enum { RACE_MOVING = 1, RACE_IMPACT = 2, RACE_CRASH = 4, RACE_FIRM = 8 };
enum { RACE_IDLE, RACE_STEERING, RACE_ON_KERB, RACE_HIT, RACE_RECOVERING };
enum { SYNCED, AWAIT_FRESH, DISCARD_OUTSTANDING, AWAIT_INPUT };
enum { ALIGN, DRAG, PULSE, CHANNELS };
enum { RACE_BYTES = SF_DRIVE_BYTES + 16, RACE_HID_MS = 325, RACE_GAP_MS = 8 };

struct race_channel {
    unsigned target, level, stops;
    uint64_t changed, played;
};

struct race_input {
    uint64_t last;
    unsigned samples, delayed, gaps;
    int interrupted;
};

struct race_state {
    enum race_profile profile;
    struct race_input hid;
    struct race_channel channel[CHANNELS];
    uint32_t seq;
    uint64_t asked, seen, next_write, next_frame, pulse_until, cooldown;
    unsigned moving, setup, peak, effects, frames, starts[4];
    unsigned cycles, wave_starts, game_gaps, renewal_gaps, sync;
    unsigned kerb_strength, hit_strength;
    uint64_t recover_until;
    int waiting, started, attempted, contact, firm, impact, terminal;
    uint8_t pending[SF_DISPLAY_BYTES], sending[SF_DISPLAY_BYTES];
    int pending_reading, sending_reading, life_bp, temp_milli;
    size_t bytes, left, at;
    uint16_t generation;
};

static unsigned race_word(const uint8_t *b)
{
    return b[0] + 256u * b[1];
}

static unsigned race_slots(const struct race_state *s)
{
    return s->profile == RACE_ALL ? CHANNELS : 1;
}

/* A delayed callback may be followed by a whole batch of good ones in
 * the same run-loop pass. Latch the interruption until all slots stop.
 * Only timely samples on this same open device can rearm the helper. */
static int race_input_late(const struct race_state *s, uint64_t now)
{
    const struct race_input *h = &s->hid;
    return h->interrupted || (h->samples && (now < h->last || now - h->last > RACE_HID_MS));
}

static void race_input_report(struct race_state *s, uint64_t now, int timely)
{
    struct race_input *h = &s->hid;
    if (!timely || race_input_late(s, now)) {
        if (!timely) h->delayed++;
        h->samples = 0;
        if (s->started && s->sync != AWAIT_INPUT) h->interrupted = 1;
        if (!timely) return;
    }
    h->last = now;
    if (h->samples < 2) h->samples++;
}

static int race_input_ready(const struct race_state *s, uint64_t now)
{
    return s->hid.samples >= 2 && !race_input_late(s, now);
}

/* No system-clock or IPC timestamp assumptions. There is one outstanding
 * question. A previously buffered reply cannot renew the motor after a stall. */
static int race_game_late(const struct race_state *s, uint64_t now)
{
    return (s->waiting && (now < s->asked || now - s->asked >= IDLE_MS)) ||
           (s->started && (now < s->seen || now - s->seen >= IDLE_MS));
}

static int race_fresh(const struct race_state *s, uint64_t now)
{
    /* While stopped we can wait longer for the pipe, never for output. */
    if (s->sync) return now < s->recover_until;
    if (race_input_late(s, now) || race_game_late(s, now)) return 0;
    for (unsigned i = 0; i < PULSE; i++) {
        const struct race_channel *c = &s->channel[i];
        uint64_t active = c->played ? c->played : c->changed;
        if (c->level && (now < active || now - active >= IDLE_MS)) return 0;
    }
    return 1;
}

static int race_ask(struct race_state *s, uint64_t now)
{
    if (s->waiting || (s->seq && now - s->asked < 16)) return 0;
    s->waiting = 1;
    s->asked = now;
    s->seq++;
    return 1;
}

static int race_accept(struct race_state *s, const uint8_t b[RACE_BYTES], uint64_t now)
{
    uint32_t seq = race_word(b + 4) | ((uint32_t)race_word(b + 6) << 16);
    unsigned spring = race_word(b + 8), damper = race_word(b + 10), bump = race_word(b + 12);
    int moving = b[15] & RACE_MOVING, impact = b[15] & RACE_IMPACT;
    int terminal = b[15] & RACE_CRASH, firm = !!(b[15] & RACE_FIRM);
    unsigned kerb_strength = (b[15] >> 4) & 3u, hit_strength = b[15] >> 6;
    if (!s->waiting || !race_fresh(s, now) || seq != s->seq || memcmp(b, "RAC4", 4) ||
        b[14] != s->profile || s->profile < RACE_SPRING || s->profile > RACE_COLLISION ||
        kerb_strength > 2 || hit_strength > 2 ||
        (kerb_strength && (!firm || (s->profile != RACE_KERB && s->profile != RACE_ALL))) ||
        (hit_strength && (!firm || (s->profile != RACE_COLLISION && s->profile != RACE_ALL))) ||
        (s->started && (s->firm != firm || s->kerb_strength != kerb_strength ||
                        s->hit_strength != hit_strength)) || (s->terminal && (moving || impact)))
        return 0;
    if (spring && (spring < springs[0] || spring > SPRING_LIMIT ||
                   (s->profile != RACE_ALL && s->profile != RACE_SPRING))) return 0;
    if (damper && (damper < dampers[0] || damper > DAMPER_LIMIT ||
                   (s->profile != RACE_ALL && s->profile != RACE_DAMPER))) return 0;
    if (terminal && (!impact || moving || bump != 800)) return 0;
    if (impact) {
        if (!s->started || (s->profile != RACE_ALL && s->profile != RACE_COLLISION) ||
            (bump != (firm ? 733u : 500u) && bump != 650 && bump != TSXW_HARD_HIT)) return 0;
    } else if (bump && (bump != (firm ? TSXW_FIRM_KERB : 333u) ||
                        (s->profile != RACE_ALL && s->profile != RACE_KERB))) {
        return 0;
    }
    if (!moving && (spring || damper || (!impact && bump))) return 0;

    uint8_t frame[SF_DRIVE_BYTES];
    memcpy(frame, b + 16, sizeof frame);
    if (memcmp(frame, "DRV2", 4) || frame[7] > 3) return 0;
    uint16_t generation = (uint16_t)race_word(frame + 78);
    if (s->started && s->generation != generation) return 0;
    int off_track = (frame[61] & 3u) || frame[6] == 2;
    if ((moving || impact) && off_track) return 0;
    if (moving && (race_word(frame + 8) < 288 || frame[4] < '1' || frame[4] > '8')) return 0;
    /* A new game sample can arrive while the previous display packet is
     * in flight. Advance the group only after the last fragment goes out. */
    frame[7] = (uint8_t)((s->frames + (s->left != 0)) % 4u);
    s->bytes = sf_drive_reports(s->pending, sizeof s->pending, frame);
    if (!s->bytes) return 0;
    /* Follow the actual LCD group through both buffers. A newer sample
     * must not be reported as sent while the previous one is in flight. */
    s->pending_reading = -1;
    if (frame[60] && frame[7] == 1) s->pending_reading = 10000 - (int)race_word(frame + 62);
    if (frame[60] && frame[7] == 2)
        s->pending_reading = (int32_t)(race_word(frame + 64) | (uint32_t)race_word(frame + 66) << 16);
    s->generation = generation;
    s->waiting = 0;
    s->started = 1;
    s->firm = firm;
    s->kerb_strength = kerb_strength;
    s->hit_strength = hit_strength;
    s->seen = now;
    if (s->sync) {
        /* Validate but discard an old answer, even if its sequence matches.
         * Only a timely response to a NEW question can begin the usual
         * two-sample steering gate. Never replay a hit across the gap. */
        s->bytes = 0;
        if (terminal) {
            s->terminal = 1;
            s->sync = SYNCED;
        } else if (s->sync == AWAIT_INPUT) {
            /* Even the reply that sees input return predates recovery. */
            if (race_input_ready(s, now)) s->sync = AWAIT_FRESH;
        } else if (s->sync == DISCARD_OUTSTANDING || now - s->asked >= IDLE_MS) {
            s->sync = AWAIT_FRESH;
        } else {
            s->sync = SYNCED;
            s->moving = !!moving;
            s->contact = !!bump;
        }
        return 1;
    }
    if (!moving) s->moving = 0;
    else if (s->moving < 2) s->moving++;
    s->channel[ALIGN].target = spring;
    s->channel[DRAG].target = damper;
    /* Car and barrier contacts are edges, unlike sustained kerb samples.
     * They share the sine slot. Let one final hit finish on fresh idle
     * replies even if the collision stopped the car immediately. */
    struct race_channel *pulse = &s->channel[PULSE];
    if (impact) {
        if (pulse->level) {
            pulse->stops = 2;
            pulse->level = 0;
        } else if (s->firm && s->setup && !pulse->stops) {
            pulse->stops = 1;
        }
        s->pulse_until = 0;
        s->cycles = 0;
        pulse->target = bump;
        s->impact = 1;
        s->terminal = terminal;
    } else if (off_track || (!moving && !s->impact)) {
        pulse->target = 0;
        s->pulse_until = 0;
        s->impact = 0;
    } else if (!s->impact && bump && !s->contact && !pulse->level) {
        if (now >= s->cooldown) {
            if (s->firm && s->setup && !pulse->stops) pulse->stops = 1;
            s->cycles = 0;
            pulse->target = bump;
        } else if (s->firm) {
            /* Recheck a distinct entry only while the game still reports
             * it (up to 70 ms). Never queue a kerb for later playback. */
            return 1;
        }
    }
    s->contact = bump && !impact;
    return 1;
}

static int race_command(struct race_state *s, unsigned channel, enum tsxw_command cmd,
                        const struct force_sample *value)
{
    struct tsxw_report report;
    unsigned strength = channel == PULSE && cmd == TSXW_UPDATE ?
                        (s->impact ? s->hit_strength : s->kerb_strength) : 0;
    if (channel >= CHANNELS || !tsxw_encode_profile(&report, cmd, value, s->firm, strength)) return 0;
    /* The two bytes after report ID are 00, effect ID for all effect
     * operations. Session controls use 01, opcode and must stay unchanged.
     * Single profiles retain the original capture's slot 1. */
    if (s->profile == RACE_ALL && report.bytes[1] == 0)
        report.bytes[2] = (uint8_t)(channel + 1);
    s->attempted = 1; /* Even a timed-out write may have reached the base. */
    return race_write(report.bytes);
}

static int race_fragment(struct race_state *s)
{
    if (!race_write(s->sending + s->at)) return 0;
    s->at += SF_REPORT_BYTES;
    s->left -= SF_REPORT_BYTES;
    if (!s->left) {
        if (s->frames % 4 == 1) s->life_bp = s->sending_reading;
        if (s->frames % 4 == 2) s->temp_milli = s->sending_reading;
        s->frames++;
    }
    return 1;
}

/* Standard mixes the conditions and sine within the shared budget.
 * In Firm, give the sine the same uninterrupted output as the standalone
 * check. Stop both conditions first, then ramp back from the latest
 * steering targets after the last STOP. Never change device gain. */
static unsigned race_cap(const struct race_state *s, unsigned i)
{
    if (s->profile != RACE_ALL) return i == ALIGN ? SPRING_LIMIT : DAMPER_LIMIT;
    const struct race_channel *pulse = &s->channel[PULSE];
    if (pulse->target || pulse->stops) {
        if (s->firm) return 0;
        if (i == ALIGN) return pulse->target >= 500 ? 0 : 333u;
        return pulse->target == 800 ? 0 : 133u;
    }
    if (i == DRAG) return DAMPER_LIMIT;
    return s->firm ? SPRING_LIMIT : 600u;
}

/* Limit the ramp by elapsed time, independently of how many LCD reports
 * were sent between changes. Always start at the first measured point. */
static unsigned race_next(const struct race_state *s, unsigned i, uint64_t now)
{
    const struct race_channel *c = &s->channel[i];
    const unsigned *levels = i == ALIGN ? springs : dampers;
    unsigned n = i == ALIGN ? sizeof springs / sizeof *springs : sizeof dampers / sizeof *dampers;
    unsigned next = c->level;
    uint64_t elapsed = now - c->changed;
    unsigned steps = elapsed >= 120 ? 6u : (unsigned)elapsed / 20u;
    if (!next) steps = 1;
    while (steps--) {
        if (next && levels[next - 1] > c->target) next--;
        else if (next < n && levels[next] <= c->target) next++;
        else break;
    }
    while (next && levels[next - 1] > race_cap(s, i)) next--;
    return next;
}

static int race_condition(struct race_state *s, unsigned i, uint64_t now)
{
    struct race_channel *c = &s->channel[i];
    unsigned next = race_next(s, i, now);
    if (!next) return 0;
    unsigned amount = (i == ALIGN ? springs : dampers)[next - 1];
    struct force_sample value = {i == ALIGN ? amount : 0, i == DRAG ? amount : 0, 0, 0};
    if (!race_command(s, i, c->level ? TSXW_UPDATE : TSXW_DEFINE, &value)) return 0;
    c->level = next;
    c->changed = now;
    if (amount > s->peak) s->peak = amount;
    s->effects++;
    return 1;
}

/* A parameter update is not a play command. Renew the finite condition
 * by its last explicit START even if grip is changing every frame. */
static int race_play(struct race_state *s, unsigned i, uint64_t now)
{
    if (!race_command(s, i, TSXW_START, NULL)) return 0;
    s->channel[i].played = now;
    s->starts[i]++;
    s->effects++;
    return 1;
}

static int race_pulse(struct race_state *s, uint64_t now)
{
    struct race_channel *c = &s->channel[PULSE];
    struct force_sample wave = {0, 0, c->level ? c->target : 33u, 70};
    enum tsxw_command cmd = !c->level ? TSXW_DEFINE : c->level == 1 ? TSXW_UPDATE : TSXW_START;
    if (!race_command(s, PULSE, cmd, cmd == TSXW_START ? NULL : &wave)) return 0;
    c->level++;
    if (cmd == TSXW_START) {
        s->pulse_until = now + 70;
        if (!s->cycles) {
            /* A Firm kerb finishes in about 230 ms. Leave a short gap
             * for the LCD and steering before a separate kerb entry. */
            s->cooldown = now + (s->firm && !s->impact ? 320 : 400);
            s->starts[s->impact ? 3 : 2]++;
        }
        s->cycles++;
        s->wave_starts++;
        unsigned level = tsxw_rumble_level(c->target, s->impact ? s->hit_strength : s->kerb_strength);
        if (s->peak < level) s->peak = level;
    }
    s->effects++;
    return 1;
}

static int race_complete(const struct race_state *s)
{
    const struct race_channel *pulse = &s->channel[PULSE];
    return s->terminal && !pulse->target && !pulse->level && !pulse->stops && !s->left;
}

/* The HUD reports completed START writes, never just the requested level. */
static unsigned race_activity(const struct race_state *s, uint64_t now)
{
    if (s->sync) return RACE_RECOVERING;
    if (now < s->pulse_until) return s->impact ? RACE_HIT : RACE_ON_KERB;
    if (s->channel[ALIGN].played || s->channel[DRAG].played) return RACE_STEERING;
    return RACE_IDLE;
}

/* A single HID write at most per tick. No catch-up bursts. Display
 * fragments share ID 42 and are always ordered, even across a stop. */
static int race_step(struct race_state *s, uint64_t now)
{
    if (!race_fresh(s, now)) return 0;
    if (s->sync || !s->started || now < s->next_write) return 1;
    struct race_channel *pulse = &s->channel[PULSE];
    if (s->pulse_until && now >= s->pulse_until) {
        s->pulse_until = 0;
        /* Repeat the captured fixed-length sine with a STOP and a
         * separate START. Never extend the duration on the device. */
        if (pulse->target && s->cycles < tsxw_rumble_cycles(pulse->target, s->impact, s->firm)) {
            pulse->stops = 1;
            pulse->level = 2;
        } else {
            pulse->target = 0;
            s->impact = 0;
        }
    }
    unsigned stop = CHANNELS, wanted = 0;
    for (unsigned i = 0; i < CHANNELS; i++) {
        struct race_channel *c = &s->channel[i];
        int active = i == PULSE ? s->moving == 2 || s->impact : s->moving == 2 && race_cap(s, i);
        if (active && c->target) wanted++;
        else if (c->level) {
            c->level = 0;
            c->played = 0;
            if (i == PULSE) s->pulse_until = 0;
            c->stops = 2;
        }
        /* Stop every active slot before repeating any of the stops. */
        if (c->stops && (stop == CHANNELS || c->stops > s->channel[stop].stops)) stop = i;
    }
    s->next_write = now + RACE_GAP_MS;
    /* A grip change can drop the spring while damping continues. Service
     * the oldest surviving condition before processing slot changes.
     * Keep an LCD packet together unless a delayed USB write leaves less
     * than two slow ticks before a condition expires. */
    unsigned urgent = CHANNELS;
    uint64_t oldest_active = now;
    const unsigned renew = 52;
    for (unsigned i = 0; i < PULSE; i++) {
        const struct race_channel *c = &s->channel[i];
        if (!c->level || (c->played && now - c->played < renew)) continue;
        /* A just-defined spring can wait one tick for a running damper
         * near its deadline. A zero play time is not an ancient START. */
        uint64_t active = c->played ? c->played : c->changed;
        if (urgent == CHANNELS || active < oldest_active) {
            oldest_active = active;
            urgent = i;
        }
    }
    if (urgent != CHANNELS) return race_play(s, urgent, now);
    if (wanted && s->left) return race_fragment(s);
    if (stop != CHANNELS) {
        s->channel[stop].stops--;
        return race_command(s, stop, TSXW_STOP, NULL);
    }
    if (s->left) return race_fragment(s);
    if (wanted && s->setup < 2 + race_slots(s)) {
        unsigned step = s->setup;
        int ok = step < 2 ?
            race_command(s, 0, step ? TSXW_SESSION_BOUNDARY : TSXW_SESSION_BEGIN, NULL) :
            race_command(s, step - 2, TSXW_STOP, NULL);
        if (ok) s->setup++;
        return ok;
    }

    /* Finish any packet already in flight above. While the Firm burst
     * owns the output, keep replacing pending with the newest LCD frame. */
    int display = !s->terminal && s->bytes && now >= s->next_frame && !(s->firm && pulse->target);
    /* A sine ends on the device at 70 ms. Leave three write intervals
     * to finish the LCD before its explicit stop. Use one update per
     * condition per LCD cycle so continuously changing grip cannot
     * starve the SF1000, or vice versa. */
    if (s->pulse_until && now + 3 * RACE_GAP_MS >= s->pulse_until) display = 0;
    if (wanted) {
        int triggering = pulse->target && !s->pulse_until;
        unsigned oldest = CHANNELS, change = CHANNELS;
        for (unsigned i = 0; i < PULSE; i++) {
            const struct race_channel *c = &s->channel[i];
            if (s->moving != 2 || !c->target || !race_cap(s, i)) continue;
            if (!c->level) {
                /* After a Firm hit, send the latest LCD packet before
                 * rebuilding steering. Active conditions still renew. */
                if (!triggering && !(s->firm && display)) return race_condition(s, i, now);
                continue;
            }
            unsigned level = (i == ALIGN ? springs : dampers)[c->level - 1];
            if (level > race_cap(s, i)) return race_condition(s, i, now);
            if (now - c->changed >= 60 && (!display || c->changed + 80 < s->next_frame) &&
                race_next(s, i, now) != c->level &&
                (change == CHANNELS || c->changed < s->channel[change].changed)) change = i;
            if (display && now - c->played >= renew - RACE_GAP_MS &&
                (oldest == CHANNELS || c->played < s->channel[oldest].played)) oldest = i;
        }
        if (triggering) return race_pulse(s, now);
        if (change != CHANNELS) return race_condition(s, change, now);
        if (oldest != CHANNELS) return race_play(s, oldest, now);
    }
    if (display) {
        memcpy(s->sending, s->pending, s->bytes);
        s->sending_reading = s->pending_reading;
        s->at = 0;
        s->left = s->bytes;
        s->bytes = 0;
        s->next_frame = now + 50;
        return race_fragment(s);
    }
    s->next_write = now; /* No report was submitted. */
    return 1;
}

/* Attempt every cleanup write even on failure. Keep both locks until
 * the display handoff is complete. */
static int race_stop_slots(struct race_state *s)
{
    if (!s->attempted) return 1;
    int ok = 1;
    for (unsigned pass = 0; pass < 2; pass++) {
        for (unsigned i = 0; i < race_slots(s); i++) {
            if (!race_command(s, i, TSXW_STOP, NULL)) ok = 0;
            delay_ms(RACE_GAP_MS);
        }
    }
    return ok;
}

/* Stop all slots before waiting for fresh data. After a HID gap allow
 * two reports even on a quiet B692 (250 ms apart) and a new game reply.
 * Never reopen a device or extend the window on another timeout. */
static int race_resync(struct race_state *s, uint64_t now)
{
    if (s->terminal || s->sync || race_fresh(s, now)) return 0;
    int input = race_input_late(s, now);
    if (input) s->hid.gaps++;
    else if (race_game_late(s, now)) s->game_gaps++;
    else s->renewal_gaps++;
    /* An input interruption can occur immediately after a successful
     * report. Keep the first stop on the same USB pacing as the rest. */
    if (s->next_write > now && s->next_write - now <= RACE_GAP_MS)
        delay_ms((unsigned)(s->next_write - now));
    if (!race_stop_slots(s)) return 0;
    memset(s->channel, 0, sizeof s->channel);
    s->pulse_until = s->cooldown = 0;
    s->contact = s->impact = 0;
    s->moving = s->cycles = 0;
    s->bytes = 0;
    if (input) {
        s->hid.interrupted = 0;
        s->hid.samples = 0;
        s->sync = AWAIT_INPUT;
    } else {
        s->sync = s->waiting ? DISCARD_OUTSTANDING : AWAIT_FRESH;
    }
    s->recover_until = now + (input ? 750 : 450);
    return 1;
}

static int race_finish(struct race_state *s)
{
    if (!s->attempted) return 1;
    int ok = race_stop_slots(s);
    if (!race_command(s, 0, TSXW_SESSION_BOUNDARY, NULL)) ok = 0;
    delay_ms(RACE_GAP_MS);
    if (!race_command(s, 0, TSXW_SESSION_END, NULL)) ok = 0;
    delay_ms(RACE_GAP_MS);
    return ok;
}
