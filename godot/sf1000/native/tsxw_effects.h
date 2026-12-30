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

static inline unsigned tsxw_rumble_cycles(unsigned level, int impact, int firm)
{
    if (!firm || !impact) return 3;
    return level == TSXW_HARD_HIT ? 5u : level == 733 ? 4u : 3u;
}

/* DEFINE and UPDATE take a single nonzero FFB2 effect. All other commands
 * require NULL. On error, return zero and leave the destination untouched. */
int tsxw_encode(struct tsxw_report *out, enum tsxw_command cmd,
                const struct force_sample *effect);

/* The optional racing profile changes only the spring coefficient. */
int tsxw_encode_profile(struct tsxw_report *out, enum tsxw_command cmd,
                        const struct force_sample *effect, int firm);

#endif
