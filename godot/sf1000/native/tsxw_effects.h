#ifndef DRIVE_TSXW_EFFECTS_H
#define DRIVE_TSXW_EFFECTS_H

#include "force.h"

/* Model of the isolated B696 capture. This module has no transport, timer
 * or hardware handles. The display-only helper does not link it. */
struct tsxw_report { uint8_t bytes[64]; };
enum tsxw_command {
    TSXW_SESSION_BEGIN, TSXW_SESSION_BOUNDARY, TSXW_SESSION_END,
    TSXW_DEFINE, TSXW_UPDATE, TSXW_START, TSXW_STOP
};

/* The same captured amplitude can mean a kerb or a medium impact.
 * Only Firm impacts add repetitions of the fixed 70 ms waveform. */
enum { TSXW_FIRM_KERB = 733, TSXW_HARD_HIT = 800 };

/* The race panel selects 1x, 1.5x or 2x. Only the sine magnitude
 * update is scaled. Keep the base level for collision classification. */
static inline unsigned tsxw_rumble_level(unsigned base, unsigned strength)
{
    if (strength > 2 || base > TSXW_HARD_HIT) return 0;
    return (base * (2 + strength) + 1) / 2;
}

static inline unsigned tsxw_rumble_cycles(unsigned level, int impact, int firm)
{
    if (!firm || !impact) return 3;
    return level == TSXW_HARD_HIT ? 5u : level == 733 ? 4u : 3u;
}

/* DEFINE and UPDATE take a single nonzero FFB2 effect. All other commands
 * require NULL. On error, return zero and leave the destination untouched. */
int tsxw_encode(struct tsxw_report *out, enum tsxw_command cmd,
                const struct force_sample *effect);

/* A nonzero strength is only valid on a Firm racing sine UPDATE. */
int tsxw_encode_profile(struct tsxw_report *out, enum tsxw_command cmd,
                        const struct force_sample *effect, int firm, unsigned strength);

#endif
