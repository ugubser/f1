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

static size_t fragments(uint8_t *dst, size_t capacity, const uint8_t *frame,
                        size_t length, size_t width)
{
    size_t count = (length + width - 1) / width;
    if (count > capacity / SF_REPORT_BYTES) return 0;
    for (size_t i = 0; i < count; i++) {
        size_t n = length < width ? length : width;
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

size_t sf_pack_classic(uint8_t *dst, size_t capacity,
                       const uint8_t *frame, size_t length)
{
    if (!dst || !frame || length < 9 || length > UINT16_MAX) return 0;
    if (frame[0] != 0xd0 || frame[1] != 0x63 ||
        length != (size_t)frame[2] + 256u * frame[3]) return 0;
    if (frame[6] != 0x43 && frame[6] != 0x54 && frame[6] != 0x46) return 0;
    if (checksum(frame, length) != frame[4] + 256u * frame[5]) return 0;

    return fragments(dst, capacity, frame, length, SF_FRAGMENT_BYTES);
}

size_t sf_session_reports(uint8_t *dst, size_t capacity, enum sf_command command,
                          uint32_t session_id)
{
    /* Observed 2.71 display profile. No base configuration or clock writes. */
    uint8_t msg[] = {0xd0, 0x63, 0, 0, 0, 0, 0x1f, 1, 0xf4, 0x65, 0, 0x0a,
                     0x71, 2, 0x71, 2, 0, 0, 0, 0, 3};
    if (!dst) return 0;
    switch (command) {
    case SF_HELLO:
        msg[2] = sizeof msg;
        little_endian(msg + 16, session_id, 4);
        break;
    case SF_ACTIVATE:
    case SF_END:
        msg[2] = 7;
        msg[6] = command == SF_ACTIVATE ? 0x21 : 0x11;
        break;
    default:
        return 0;
    }
    little_endian(msg + 4, checksum(msg, msg[2]), 2);
    return fragments(dst, capacity, msg, msg[2], 8);
}

static uint32_t read16(const uint8_t *p)
{
    return p[0] | ((uint32_t)p[1] << 8);
}

static uint32_t read32(const uint8_t *p)
{
    return read16(p) | (read16(p + 2) << 16);
}

/* DRV2 always carries the complete snapshot. Rotate slower fields so the
 * largest dashboard still fits four 32-byte fragments. */
static size_t scalar(uint8_t *p, uint8_t id, unsigned width, uint32_t value)
{
    p[0] = width == 1 ? 0x43 : width == 2 ? 0x54 : 0x46;
    p[1] = id;
    little_endian(p + 2, value, width);
    return 2 + width;
}

static size_t array4(uint8_t *p, uint8_t id, unsigned width, uint32_t value)
{
    unsigned bytes = 4 * width;
    p[0] = 0x40;
    little_endian(p + 1, bytes + 9, 2);
    little_endian(p + 3, bytes, 4);
    little_endian(p + 7, id, 2);
    for (unsigned i = 0; i < 4; i++) little_endian(p + 9 + width * i, value, width);
    return 9 + bytes;
}

static size_t extras(uint8_t *p, const uint8_t *in)
{
    uint8_t *start = p;
    switch (in[7]) {
    case 0:
        p += scalar(p, 27, 2, read16(in + 56));
        p += scalar(p, 31, 2, read16(in + 58));
        p += scalar(p, 48, 2, read16(in + 30));
        if (read16(in + 18)) p += scalar(p, 50, 2, read16(in + 18));
        if (read16(in + 28)) p += scalar(p, 52, 2, read16(in + 28));
        if (read32(in + 40)) p += scalar(p, 54, 4, read32(in + 40));
        p += scalar(p, 62, 4, read32(in + 32));
        p += scalar(p, 63, 4, read32(in + 36));
        p += scalar(p, 29, 1, (in[61] >> 2) & 1u);
        p += scalar(p, 64, 1, (in[61] >> 1) & 1u);
        p += scalar(p, 73, 1, in[61] & 1u);
        break;
    case 1:
        if (in[60]) {
            static const char *const compounds[] = {"", "SOFT", "MEDIUM", "HARD", "INTERMEDIATE", "WET"};
            const char *name = compounds[in[60]];
            unsigned len = (unsigned)strlen(name);
            p[0] = 0x50;
            little_endian(p + 1, 7 + len, 2);
            little_endian(p + 3, 32, 2);
            little_endian(p + 5, 35, 2);
            memcpy(p + 7, name, len);
            p += 7 + len;
            /* The SF1000 page follows the lower of these two values in
             * the calibration runs. Drive models one remaining life for
             * the set, so give both fields that value at 200 units/%. */
            uint32_t life = 20000u - 2u * read16(in + 62);
            p += array4(p, 36, 2, life);
            p += array4(p, 77, 2, life);
        }
        break;
    case 2:
        /* The game ID is a text field with space for 64 bytes. */
        memcpy(p, "\x50\x0c\x00\x40\x00\x44\x00" "Drive", 12);
        p += 12;
        if (in[60]) {
            /* Drive has one thermal estimate for the set. */
            p += array4(p, 37, 4, read32(in + 64));
            p += array4(p, 38, 4, read32(in + 64));
        }
        break;
    case 3:
        p += scalar(p, 56, 1, in[68]);
        if (in[69] || in[70] || in[71]) {
            p += array4(p, 57, 1, 0);
            memcpy(p - 4, in + 69, 3);
            p += array4(p, 58, 4, 0);
            for (unsigned i = 0; i < 3; i++) {
                int32_t ms = (int16_t)read16(in + 72 + 2 * i);
                little_endian(p - 16 + 4 * i, (uint32_t)ms, 4);
            }
        }
        if (read32(in + 52) != 0x80000000u) p += scalar(p, 59, 4, read32(in + 52));
        if (read32(in + 44) < INT32_MAX) p += scalar(p, 60, 4, read32(in + 44));
        if (read32(in + 48) < INT32_MAX) p += scalar(p, 61, 4, read32(in + 48));
        break;
    }
    return (size_t)(p - start);
}

static size_t dashboard(uint8_t *dst, size_t capacity, const struct sf_sample *sample,
                        uint16_t leds, int flag, const uint8_t *in)
{
    /* Classic property 75 carries the length and bit mask of the LED row. */
    static const uint8_t bar[] = {0x40, 14, 0, 5, 0, 0, 0, 75, 0, 15};
    uint8_t msg[SF_FRAME_MAX];
    if (!sample || !sample->present || leds > 0x7fff) return 0;
    size_t n = sf_encode(msg, sizeof msg - sizeof bar - 4 - 9, SF_CLASSIC, sample);
    if (!n) return 0;
    if (in) {
        uint8_t extra[64];
        size_t add = extras(extra, in);
        if (n + add + 9 + sizeof bar + 4 > sizeof msg) return 0;
        memcpy(msg + n, extra, add);
        n += add;
    }
    /* Send explicit off values so a previous marshal flag cannot stick. */
    if (flag >= 0) {
        for (uint8_t i = 1; i <= 3; i++) {
            msg[n++] = 0x43;
            msg[n++] = (uint8_t)(69 + i);
            msg[n++] = (uint8_t)(flag == i);
        }
    }
    memcpy(msg + n, bar, sizeof bar);
    little_endian(msg + n + sizeof bar, leds, 4);
    n += sizeof bar + 4;
    little_endian(msg + 2, (uint32_t)n, 2);
    little_endian(msg + 4, checksum(msg, n), 2);
    return sf_pack_classic(dst, capacity, msg, n);
}

size_t sf_dashboard_reports(uint8_t *dst, size_t capacity,
                            const struct sf_sample *sample, uint16_t leds)
{
    return dashboard(dst, capacity, sample, leds, -1, NULL);
}

size_t sf_drive_reports(uint8_t *dst, size_t capacity,
                        const uint8_t input[SF_DRIVE_BYTES])
{
    if (!input || input[5] > 15 || input[6] > 3) return 0;
    int live = !memcmp(input, "DRV2", 4);
    if (!live && (memcmp(input, "DRV1", 4) || input[7] || read16(input + 18))) return 0;
    if (live && (input[7] > 3 || input[60] > 5 || input[61] > 7 ||
                 read16(input + 56) > 10000 || read16(input + 58) > 10000 ||
                 read16(input + 62) > 10000 || input[68] > 4 ||
                 input[69] > 2 || input[70] > 2 || input[71] > 2)) return 0;
    struct sf_sample s = {0};
    s.present = SF_GEAR | SF_SPEED | SF_RPM | SF_RPM_PERCENT | SF_ELAPSED;
    s.gear = input[4];
    s.speed_kmh_x10 = read16(input + 8);
    s.rpm = read16(input + 10);
    s.rpm_percent_x10 = read16(input + 12);
    s.lap = read16(input + 14);
    s.position = read16(input + 16);
    s.elapsed_ms = read32(input + 20);
    s.best_ms = read32(input + 24);
    if (s.lap) s.present |= SF_LAP;
    if (s.position) s.present |= SF_POSITION;
    if (s.best_ms) s.present |= SF_BEST;
    return dashboard(dst, capacity, &s, (uint16_t)((1u << input[5]) - 1), input[6], live ? input : NULL);
}
