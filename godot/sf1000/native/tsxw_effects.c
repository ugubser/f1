/* Predictions for the isolated TS-XW recording, not a driver for the motor.
 * See reference/README.md for the assumptions behind these conversions. */
#include "tsxw_effects.h"

static void word(uint8_t *p, unsigned value)
{
    p[0] = (uint8_t)value;
    p[1] = (uint8_t)(value >> 8);
}

static void pair(uint8_t *p, unsigned value)
{
    word(p, value);
    word(p + 2, value);
}

static void condition(uint8_t *r, int define, const struct force_sample *s, int firm)
{
    /* The measured spring used a slope five times the requested saturation.
     * These integer conversions fit the ramps, including rounding. They do
     * not measure torque or establish a general DirectInput conversion. */
    int spring = s->spring != 0;
    /* The calibrated racing range may use only a fraction of the base's
     * travel. Firm reaches the same saturation with half the deflection. */
    unsigned slope = spring ? (spring_slope(s->spring, 1) * (firm ? 198u : 99u) + 50u) / 100u
                            : s->damper;
    unsigned level = spring ? s->spring * 5u / 6u : s->damper;
    unsigned coefficient = (slope + 10000u) * 65535u / 20001u - 32767u;
    unsigned saturation = level * 32768u / 10001u;
    if (define) {
        r[3] = 0xe4;
        pair(r + 4, coefficient);
        pair(r + 8, 0xfffe);
        pair(r + 12, saturation);
        pair(r + 16, 0xfffe);
        pair(r + 20, 0xfffe);
        pair(r + 24, spring ? 0x6aa6 : 0x7ffc);
        r[28] = spring ? 6 : 7;
        r[29] = 0x4f;
        word(r + 30, EFFECT_US / 1000u);
        r[39] = 1;
    } else {
        r[3] = 0x8e;
        r[4] = 0x73;
        pair(r + 5, coefficient);
        pair(r + 9, saturation);
        r[13] = 1;
    }
}

static void sine(uint8_t *r, int define, const struct force_sample *s, unsigned strength)
{
    unsigned magnitude = tsxw_rumble_level(s->bump, strength) * 32767u / 10000u;
    if (define) {
        r[3] = 0xeb;
        word(r + 4, magnitude);
        word(r + 6, 0xfffe);
        word(r + 10, s->period_ms);
        word(r + 12, 0x8000);
        word(r + 16, magnitude);
        word(r + 20, magnitude);
        r[22] = 3;
        r[23] = 0x4f;
        word(r + 24, s->period_ms);
        r[33] = 1;
    } else {
        r[3] = 0x8e;
        r[4] = 1;
        word(r + 5, magnitude);
    }
}

int tsxw_encode_profile(struct tsxw_report *out, enum tsxw_command cmd,
                        const struct force_sample *s, int firm, unsigned strength)
{
    if (!out || (s != NULL) != (cmd == TSXW_DEFINE || cmd == TSXW_UPDATE)) return 0;
    if (strength && (!firm || strength > 2 || cmd != TSXW_UPDATE ||
                     (s->bump != 650 && s->bump != 733 && s->bump != 800))) return 0;
    struct tsxw_report report = {{0x60, 0, 1}}; /* one observed effect slot */
    uint8_t *r = report.bytes;
    switch (cmd) {
    case TSXW_SESSION_BEGIN:
    case TSXW_SESSION_BOUNDARY:
    case TSXW_SESSION_END:
        r[1] = 1;
        r[2] = cmd == TSXW_SESSION_BEGIN ? 4 : cmd == TSXW_SESSION_BOUNDARY ? 5 : 0;
        break;
    case TSXW_START:
    case TSXW_STOP:
        r[3] = 0x89;
        r[4] = cmd == TSXW_START ? 1 : 0;
        break;
    case TSXW_DEFINE:
    case TSXW_UPDATE:
        if (!valid_force(s) || !!s->spring + !!s->damper + !!s->bump != 1) return 0;
        if (s->spring == 1) return 0; /* would round to zero saturation */
        if (s->bump) {
            /* Duration and period were both 70 ms in the sole recording. */
            if (s->period_ms != 70) return 0;
            sine(r, cmd == TSXW_DEFINE, s, strength);
        } else {
            condition(r, cmd == TSXW_DEFINE, s, firm);
        }
        break;
    default:
        return 0;
    }
    *out = report;
    return 1;
}

int tsxw_encode(struct tsxw_report *out, enum tsxw_command cmd,
                const struct force_sample *s)
{
    return tsxw_encode_profile(out, cmd, s, 0, 0);
}
