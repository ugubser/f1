#include "telemetry.h"

#include <float.h>
#include <string.h>

#if FLT_RADIX != 2 || FLT_MANT_DIG != 24 || FLT_MAX_EXP != 128
#error The compact speed field requires an IEEE 754 binary32 float
#endif

struct field {
    uint8_t id, width;
    uint32_t value;
};

static int valid(const struct sf_sample *s)
{
    const uint32_t mask = s->present;
    if (mask & ~(uint32_t)SF_ALL) return 0;
    if ((mask & SF_GEAR) && s->gear != 'R' && s->gear != 'N' &&
        (s->gear < '1' || s->gear > '8')) return 0;
    if ((mask & SF_RPM) && s->rpm > 65535) return 0;
    if ((mask & SF_RPM_PERCENT) && s->rpm_percent_x10 > 1000) return 0;
    if ((mask & SF_SPEED) && s->speed_kmh_x10 > 9990) return 0;
    if ((mask & SF_BEST) && (!s->best_ms || s->best_ms > INT32_MAX)) return 0;
    if ((mask & SF_ELAPSED) && s->elapsed_ms > INT32_MAX) return 0;
    if ((mask & SF_POSITION) && (!s->position || s->position > 9999)) return 0;
    if ((mask & SF_DRIVERS) && (!s->drivers || s->drivers > 9999)) return 0;
    if ((mask & SF_LAP) && (!s->lap || s->lap > 9999)) return 0;
    if ((mask & SF_LAPS) && (!s->laps || s->laps > 9999)) return 0;
    if ((mask & SF_BEST_DELTA) && s->best_delta_ms == INT32_MIN) return 0;
    if ((mask & SF_AHEAD) && s->ahead_ms > INT32_MAX) return 0;
    if ((mask & SF_BEHIND) && s->behind_ms > INT32_MAX) return 0;
    if ((mask & SF_POSITION) && (mask & SF_DRIVERS) && s->position > s->drivers) return 0;
    if ((mask & SF_LAP) && (mask & SF_LAPS) && s->lap > s->laps) return 0;
    return 1;
}

static void little_endian(uint8_t *p, uint32_t value, unsigned bytes)
{
    for (unsigned i = 0; i < bytes; i++, value >>= 8) p[i] = (uint8_t)value;
}

/* Ordinary display error check. The checksum slot itself is skipped. */
static uint16_t checksum(const uint8_t *p, size_t length)
{
    uint16_t crc = 0;
    for (size_t i = 0; i < length; i++) {
        if (i == 4 || i == 5) continue;
        crc ^= p[i];
        for (unsigned bit = 0; bit < 8; bit++)
            crc = (uint16_t)((crc >> 1) ^ ((crc & 1) ? 0x8005 : 0));
    }
    return crc;
}

static size_t classic(uint8_t *p, const struct field *fields, size_t n)
{
    size_t at = 6;
    for (size_t i = 0; i < n; i++) {
        const struct field f = fields[i];
        p[at++] = f.width == 1 ? 0x43 : f.width == 2 ? 0x54 : 0x46;
        p[at++] = f.id;
        little_endian(p + at, f.value, f.width);
        at += f.width;
    }
    return at;
}

/* Compact groups store the offset within a range. Full words are literal.
 * Unlike the classic fixed-point speed, compact speed is in km/h as a float. */
static void classify(struct field *f)
{
    if (f->id == 9) {
        float kmh = (float)f->value / 10.0f;
        memcpy(&f->value, &kmh, sizeof f->value);
    }
    static const uint32_t bounds[] = {0, 2, 18, 274, 65810, 16843026};
    f->width = 7;
    for (unsigned i = 1; i < sizeof bounds / sizeof bounds[0]; i++) {
        if (f->value < bounds[i]) {
            f->value -= bounds[i - 1];
            f->width = (uint8_t)(i + 1);
            break;
        }
    }
}

/* Pack low bits first into a zeroed buffer. Values are 1 or 4 bits wide. */
static void small(uint8_t *p, unsigned *bit, unsigned value, unsigned width)
{
    p[*bit / 8] |= (uint8_t)(value << (*bit % 8));
    *bit += width;
}

static size_t compact(uint8_t *p, struct field *fields, size_t n)
{
    p[6] = 0x13;
    p[7] = (uint8_t)n;
    if (!n) return 9;
    p[9] = 0x60;
    size_t at = 12;
    for (size_t i = 0; i < n; i++) classify(&fields[i]);
    /* Records are grouped first by encoded width, then by ascending ID. */
    for (unsigned tag = 2; tag <= 7; tag++) {
        size_t count = 0;
        for (size_t i = 0; i < n; i++) count += fields[i].width == tag;
        if (!count) continue;
        p[at++] = (uint8_t)(tag | (count > 1 ? 0x80 : 0));
        size_t header = at;
        if (count > 1) at++;
        unsigned bits = 0, prev = 0;
        for (size_t i = 0; i < n; i++) {
            if (fields[i].width != tag) continue;
            unsigned id = fields[i].id;
            if (!prev) {
                p[at++] = (uint8_t)id;
            } else {
                unsigned gap = id - prev;
                if (gap < 12) {
                    small(p + at, &bits, gap, 4);
                } else {
                    small(p + at, &bits, 12, 4);
                    small(p + at, &bits, (gap - 12) >> 4, 4);
                    small(p + at, &bits, (gap - 12) & 15, 4);
                }
            }
            prev = id;
        }
        at += (bits + 7) / 8;
        if (count > 1) p[header] = (uint8_t)(at - header);
        bits = 0;
        for (size_t i = 0; i < n; i++) {
            if (fields[i].width != tag) continue;
            if (tag <= 3) {
                small(p + at, &bits, fields[i].value, tag == 2 ? 1 : 4);
            } else {
                little_endian(p + at, fields[i].value, tag - 3);
                at += tag - 3;
            }
        }
        at += (bits + 7) / 8;
    }
    p[at++] = 0;
    little_endian(p + 10, (uint32_t)(at - 9), 2);
    return at;
}

size_t sf_encode(uint8_t *dst, size_t capacity, enum sf_format format,
                 const struct sf_sample *s)
{
    if (!dst || !s || !valid(s) || sizeof(float) != 4) return 0;
    if (format != SF_CLASSIC && format != SF_COMPACT) return 0;
    /* In presence-bit order. Only this fixed list of numeric fields is accepted. */
    struct field fields[] = {
        {6, 1, s->gear}, {7, 2, s->rpm}, {8, 2, s->rpm_percent_x10},
        {9, 2, s->speed_kmh_x10}, {10, 4, s->best_ms}, {11, 4, s->elapsed_ms},
        {49, 2, s->position}, {50, 2, s->drivers}, {51, 2, s->lap}, {52, 2, s->laps},
        {59, 4, (uint32_t)s->best_delta_ms}, {60, 4, s->ahead_ms}, {61, 4, s->behind_ms}
    };
    enum { FIELD_COUNT = sizeof fields / sizeof fields[0] };
    size_t n = 0;
    for (unsigned i = 0; i < FIELD_COUNT; i++)
        if (s->present & (1u << i)) fields[n++] = fields[i];

    /* At most two tag bytes, two ID bytes and four value bytes per field. */
    uint8_t p[13 + FIELD_COUNT * 8] = {0xd0, 0x63};
    size_t size = format == SF_CLASSIC ? classic(p, fields, n) : compact(p, fields, n);
    if (size > capacity || size > SF_FRAME_MAX) return 0;
    little_endian(p + 2, (uint32_t)size, 2);
    little_endian(p + 4, checksum(p, size), 2);
    memcpy(dst, p, size);
    return size;
}

size_t sf_pack_classic(uint8_t *dst, size_t capacity,
                       const uint8_t *frame, size_t length)
{
    if (!dst || !frame || length < 9 || length > UINT16_MAX) return 0;
    if (frame[0] != 0xd0 || frame[1] != 0x63 ||
        length != (size_t)frame[2] + 256u * frame[3]) return 0;
    if (frame[6] != 0x43 && frame[6] != 0x54 && frame[6] != 0x46) return 0;
    if (checksum(frame, length) != frame[4] + 256u * frame[5]) return 0;

    size_t count = (length + SF_FRAGMENT_BYTES - 1) / SF_FRAGMENT_BYTES;
    if (count > capacity / SF_REPORT_BYTES) return 0;
    for (size_t i = 0; i < count; i++) {
        size_t n = length < SF_FRAGMENT_BYTES ? length : SF_FRAGMENT_BYTES;
        memset(dst, 0, SF_REPORT_BYTES);
        dst[0] = 0x60;
        dst[2] = 0x42;
        dst[3] = (uint8_t)n;
        memcpy(dst + 4, frame, n);
        dst += SF_REPORT_BYTES;
        frame += n;
        length -= n;
    }
    return count * SF_REPORT_BYTES;
}
