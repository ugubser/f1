#ifndef DRIVE_SF1000_FORCE_H
#define DRIVE_SF1000_FORCE_H

#include <stdint.h>
#include <string.h>

/* Platform adapters only receive bounded effect parameters. */
enum { SPRING_LIMIT = 800, DAMPER_LIMIT = 200, EFFECT_US = 90000, IDLE_MS = 80 };

/* Scale only validated requests. A firm session never changes the driver
 * gain, the damper or the wire limits. */
static inline unsigned spring_limit(unsigned request, int firm)
{
    return request > SPRING_LIMIT ? 0u : request * (firm ? 2u : 1u);
}

/* A spring coefficient is the slope across half the entire axis travel.
 * Reach the requested saturation at 20% deflection on supporting drivers. */
static inline unsigned spring_slope(unsigned limit, int saturation_supported)
{
    return saturation_supported ? 5u * limit : limit;
}

enum { FORCE_BYTES = 12, MIN_PERIOD_MS = 50, MAX_PERIOD_MS = 80 };
struct force_sample {
    unsigned spring, damper, bump, period_ms;
};

static inline int valid_force(const struct force_sample *s)
{
    if (s->spring > SPRING_LIMIT || s->damper > DAMPER_LIMIT ||
        s->bump > SPRING_LIMIT) return 0;
    if (!s->bump) return !s->period_ms;
    return s->period_ms >= MIN_PERIOD_MS && s->period_ms <= MAX_PERIOD_MS;
}

static inline int decode_force(const uint8_t packet[FORCE_BYTES], struct force_sample *out)
{
    if (memcmp(packet, "FFB2", 4)) return 0;
    out->spring = packet[4] + 256u * packet[5];
    out->damper = packet[6] + 256u * packet[7];
    out->bump = packet[8] + 256u * packet[9];
    out->period_ms = packet[10] + 256u * packet[11];
    return valid_force(out);
}

#endif
