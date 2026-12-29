#ifndef DRIVE_SF1000_TELEMETRY_H
#define DRIVE_SF1000_TELEMETRY_H

#include <stddef.h>
#include <stdint.h>

/* Offline subset of the display protocol. No hardware or Windows dependency. */
enum sf_format { SF_CLASSIC, SF_COMPACT };
enum sf_field {
    SF_GEAR = 1u << 0, SF_RPM = 1u << 1, SF_RPM_PERCENT = 1u << 2,
    SF_SPEED = 1u << 3, SF_BEST = 1u << 4, SF_ELAPSED = 1u << 5,
    SF_POSITION = 1u << 6, SF_DRIVERS = 1u << 7, SF_LAP = 1u << 8,
    SF_LAPS = 1u << 9, SF_BEST_DELTA = 1u << 10, SF_AHEAD = 1u << 11,
    SF_BEHIND = 1u << 12, SF_ALL = (1u << 13) - 1
};

/* Zero-initialise and set present only for fields available in this sample.
 * Gear is ASCII 'N', 'R' or '1'..'8'. RPM percent is not the shift light bar.
 * Lap numbers, position and counts are one-based. Times are milliseconds. */
struct sf_sample {
    uint32_t present;
    uint32_t gear, rpm, rpm_percent_x10, speed_kmh_x10;
    uint32_t best_ms, elapsed_ms, position, drivers, lap, laps;
    int32_t best_delta_ms;
    uint32_t ahead_ms, behind_ms;
};

enum { SF_FRAME_MAX = 128 };

/* Encode a single fresh snapshot. Returns bytes written, or zero on error
 * without changing dst. This inner message can exceed one USB report. */
#ifdef __cplusplus
extern "C" {
#endif
size_t sf_encode(uint8_t *dst, size_t capacity, enum sf_format format,
                 const struct sf_sample *sample);

enum { SF_REPORT_BYTES = 64, SF_FRAGMENT_BYTES = 32 };

/* Offline B696 framing for classic telemetry after session setup. Returns
 * bytes written (a multiple of SF_REPORT_BYTES), or zero without modifying
 * dst. The buffers must not overlap. Checks framing and the first field tag,
 * without interpreting the individual field values. */
size_t sf_pack_classic(uint8_t *dst, size_t capacity,
                       const uint8_t *frame, size_t length);
/* B696 display session. Generate a fresh session ID for each opening,
 * send the three hello reports twice, then activate. End on every exit. */
enum sf_command { SF_HELLO, SF_ACTIVATE, SF_END };
size_t sf_session_reports(uint8_t *dst, size_t capacity, enum sf_command command,
                          uint32_t session_id);

/* Encode a classic sample and a 15-bit shift light mask into USB reports. */
size_t sf_dashboard_reports(uint8_t *dst, size_t capacity,
                            const struct sf_sample *sample, uint16_t leds);
/* Fixed little-endian Drive record. No raw HID commands cross the pipe. */
enum { SF_DRIVE_BYTES = 80, SF_DISPLAY_BYTES = 4 * SF_REPORT_BYTES };
size_t sf_drive_reports(uint8_t *dst, size_t capacity,
                        const uint8_t input[SF_DRIVE_BYTES]);
#ifdef __cplusplus
}
#endif
#endif
