/* One B692 slot, one profile and one writer, for one unpaused drive.
 * The platform supplies race_write(), a bounded write of ONE 64-byte report.
 * This state machine is also run with a fake transport and clock. */
#include "tsxw_effects.h"
#include "telemetry.h"
#include "condition_levels.h"

enum race_profile { RACE_SPRING = 1, RACE_DAMPER, RACE_KERB };
enum { RACE_BYTES = SF_DRIVE_BYTES + 12, RACE_HID_MS = 325, RACE_GAP_MS = 8 };

struct race_state {
    enum race_profile profile;
    uint32_t seq;
    uint64_t asked, seen, next_write, next_frame, changed, pulse_until, cooldown;
    unsigned moving, target, setup, level, pulse, stops, peak, effects, frames;
    int waiting, started, attempted, contact;
    uint8_t pending[SF_DISPLAY_BYTES], sending[SF_DISPLAY_BYTES];
    size_t bytes, left, at;
    uint16_t generation;
};

static unsigned race_word(const uint8_t *b)
{
    return b[0] + 256u * b[1];
}

/* No system-clock or IPC timestamp assumptions. There is one outstanding
 * question. A previously buffered reply cannot renew the motor after a stall. */
static int race_fresh(const struct race_state *s, uint64_t now)
{
    if (s->waiting && (now < s->asked || now - s->asked >= IDLE_MS)) return 0;
    if (s->started && (now < s->seen || now - s->seen >= IDLE_MS)) return 0;
    if (s->level && s->profile != RACE_KERB &&
        (now < s->changed || now - s->changed >= IDLE_MS)) return 0;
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
    unsigned target = race_word(b + 8);
    if (!s->waiting || !race_fresh(s, now) || seq != s->seq || memcmp(b, "RAC1", 4) ||
        b[10] != s->profile || b[11] > 1) return 0;
    if (s->profile == RACE_SPRING) {
        if (target > SPRING_LIMIT || (target && target < springs[0])) return 0;
    } else if (s->profile == RACE_DAMPER) {
        if (target > DAMPER_LIMIT || (target && target < dampers[0])) return 0;
    } else if (s->profile != RACE_KERB || (target && target != 333)) return 0;

    uint8_t frame[SF_DRIVE_BYTES];
    memcpy(frame, b + 12, sizeof frame);
    if (memcmp(frame, "DRV2", 4) || frame[7] > 3) return 0;
    uint16_t generation = (uint16_t)race_word(frame + 78);
    if (s->started && s->generation != generation) return 0;
    /* A new game sample can arrive while the previous display packet is
     * in flight. Advance the group only after the last fragment goes out. */
    frame[7] = (uint8_t)((s->frames + (s->left != 0)) % 4u);
    s->bytes = sf_drive_reports(s->pending, sizeof s->pending, frame);
    if (!s->bytes) return 0;
    if (b[11] && (race_word(frame + 8) < 288 || frame[4] < '1' || frame[4] > '8' ||
                  (frame[61] & 3u) || frame[6] == 2)) return 0;
    if (target && !b[11]) return 0;
    s->generation = generation;
    s->waiting = 0;
    s->started = 1;
    s->seen = now;
    if (!b[11]) s->moving = 0;
    else if (s->moving < 2) s->moving++;
    if (s->profile == RACE_KERB) {
        /* A short contact may end before setup does. Keep its leading edge
         * only while the car is still driving and the game is responding. */
        if (!b[11]) s->pulse = 0;
        else if (target && !s->contact && now >= s->cooldown && !s->level) s->pulse = 1;
        s->contact = !!target;
    }
    s->target = target;
    return 1;
}

static int race_command(struct race_state *s, enum tsxw_command cmd,
                        const struct force_sample *value)
{
    struct tsxw_report report;
    if (!tsxw_encode(&report, cmd, value)) return 0;
    s->attempted = 1; /* Even a timed-out write may have reached the base. */
    return race_write(report.bytes);
}

static int race_fragment(struct race_state *s)
{
    if (!race_write(s->sending + s->at)) return 0;
    s->at += SF_REPORT_BYTES;
    s->left -= SF_REPORT_BYTES;
    if (!s->left) s->frames++;
    return 1;
}

/* A single HID write at most per tick. No catch-up bursts. Prefer a
 * cancellation to a complete display packet, otherwise keep it contiguous. */
static int race_step(struct race_state *s, uint64_t now)
{
    if (!race_fresh(s, now)) return 0;
    if (!s->started || now < s->next_write) return 1;
    int kerb = s->profile == RACE_KERB;
    int wanted = s->moving == 2 && (kerb ? s->pulse != 0 : s->target != 0);
    if (kerb && s->pulse_until && now >= s->pulse_until) {
        wanted = 0;
        s->pulse = 0;
    }
    if (!wanted && s->level) {
        s->level = 0;
        s->pulse_until = 0;
        s->stops = 2;
    }
    if (s->stops) {
        s->stops--;
        s->next_write = now + RACE_GAP_MS;
        return race_command(s, TSXW_STOP, NULL);
    }
    if (s->left) {
        s->next_write = now + RACE_GAP_MS;
        return race_fragment(s);
    }
    if (wanted && s->setup < 3) {
        static const enum tsxw_command init[] = {
            TSXW_SESSION_BEGIN, TSXW_SESSION_BOUNDARY, TSXW_STOP
        };
        s->next_write = now + RACE_GAP_MS;
        return race_command(s, init[s->setup++], NULL);
    }
    if (wanted && kerb && !s->pulse_until) {
        /* Exactly the tested definition, magnitude and single cycle. */
        struct force_sample wave = {0, 0, s->level ? 333u : 33u, 70};
        enum tsxw_command cmd = !s->level ? TSXW_DEFINE : s->level == 1 ? TSXW_UPDATE : TSXW_START;
        s->next_write = now + RACE_GAP_MS;
        if (!race_command(s, cmd, cmd == TSXW_START ? NULL : &wave)) return 0;
        s->level++;
        if (cmd == TSXW_START) {
            s->pulse_until = now + 70;
            s->cooldown = now + 400;
            s->peak = 333;
            s->effects++;
        }
        return 1;
    }
    if (wanted && !kerb) {
        /* Only send measured ramp steps. Move at most one step per update
         * in either direction and renew a steady 90 ms request. */
        int spring = s->profile == RACE_SPRING;
        const unsigned *levels = spring ? springs : dampers;
        unsigned n = spring ? sizeof springs / sizeof *springs : sizeof dampers / sizeof *dampers;
        unsigned next = s->level;
        if (next && levels[next - 1] > s->target) next--;
        else if (next < n && levels[next] <= s->target) next++;
        int change = next != s->level;
        if (!s->level || now - s->changed >= (change ? 20u : 32u)) {
            unsigned amount = levels[next - 1];
            struct force_sample value = {spring ? amount : 0, spring ? 0 : amount, 0, 0};
            enum tsxw_command cmd = !s->level ? TSXW_DEFINE : change ? TSXW_UPDATE : TSXW_START;
            s->next_write = now + RACE_GAP_MS;
            if (!race_command(s, cmd, change ? &value : NULL)) return 0;
            s->level = next;
            s->changed = now;
            if (amount > s->peak) s->peak = amount;
            s->effects++;
            return 1;
        }
    }
    if (s->bytes && now >= s->next_frame) {
        /* Leave room for all four fragments before the next renewal.
         * Never put a fresh display burst across the end of a sine cycle. */
        if (s->pulse_until && now + 4 * RACE_GAP_MS >= s->pulse_until) return 1;
        if (s->level && !kerb && now - s->changed > 24) return 1;
        memcpy(s->sending, s->pending, s->bytes);
        s->at = 0;
        s->left = s->bytes;
        s->bytes = 0;
        s->next_frame = now + 50;
        s->next_write = now + RACE_GAP_MS;
        return race_fragment(s);
    }
    return 1;
}

/* Attempt every cleanup write on every path, regardless of the original
 * failure. The device lock is held until the display handoff is complete. */
static int race_finish(struct race_state *s)
{
    if (!s->attempted) return 1;
    static const enum tsxw_command off[] = {
        TSXW_STOP, TSXW_STOP, TSXW_SESSION_BOUNDARY, TSXW_SESSION_END
    };
    int ok = 1;
    for (size_t i = 0; i < sizeof off / sizeof *off; i++) {
        if (!race_command(s, off[i], NULL)) ok = 0;
        delay_ms(RACE_GAP_MS);
    }
    return ok;
}
