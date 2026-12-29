/* Offline reference vectors for the two display formats. See NATIVE_SDK.md. */
#ifdef NDEBUG
#undef NDEBUG
#endif
#include <assert.h>
#include <stdio.h>
#include <string.h>

#include "../sf1000/native/telemetry.h"

static const uint32_t TIMING = SF_BEST_DELTA | SF_AHEAD | SF_BEHIND;
static const uint32_t DASH = SF_ALL ^ (SF_BEST_DELTA | SF_AHEAD | SF_BEHIND);
static const struct sf_sample race = {
    SF_ALL, '4', 7723, 801, 1279, 98765, 263666, 3, 20, 2, 12, -325, 824, 1600
};

static void expect(const struct sf_sample *s, enum sf_format format, const char *hex)
{
    uint8_t data[SF_FRAME_MAX + 1];
    memset(data, 0xaa, sizeof data);
    size_t n = strlen(hex) / 2;
    assert(n <= SF_FRAME_MAX);
    assert(sf_encode(data, n - 1, format, s) == 0);
    for (size_t i = 0; i < sizeof data; i++) assert(data[i] == 0xaa);
    assert(sf_encode(data, n, format, s) == n);
    assert(data[n] == 0xaa);
    char actual[SF_FRAME_MAX * 2 + 1];
    for (size_t i = 0; i < n; i++) snprintf(actual + 2 * i, 3, "%02x", (unsigned)data[i]);
    assert(strcmp(actual, hex) == 0);
}

static void examples(void)
{
    struct sf_sample s = {0};
    expect(&s, SF_CLASSIC, "d0630600e6b8");
    expect(&s, SF_COMPACT, "d0630900abc1130000");

    /* Also present in the independent T248 hold-display capture. */
    s = race;
    s.present = SF_RPM | SF_RPM_PERCENT | SF_SPEED | SF_ELAPSED;
    expect(&s, SF_CLASSIC, "d0631800ea5054072b1e540821035409ff04460bf2050400");
    expect(&s, SF_COMPACT, "d06320007f1c13040060170085030701191d0f02060be004030709cdccff4200");

    s.present = DASH;
    expect(&s, SF_CLASSIC, "d0633100137e43063454072b1e540821035409ff04460acd810100460bf2050400"
                           "54310300543214005433020054340c00");
    expect(&s, SF_COMPACT, "d0633200bf9b130a0060290083033112010a8404062c00220285030701191d0f02"
                           "86030a01bb8000e004030709cdccff4200");
    s.present = TIMING;
    expect(&s, SF_CLASSIC, "d06318009d6c463bbbfeffff463c38030000463d40060000");
    expect(&s, SF_COMPACT, "d0631b00b9f013030060120085033c0126022e05073bbbfeffff00");

    s = (struct sf_sample){.present = SF_GEAR | SF_RPM | SF_RPM_PERCENT | SF_SPEED | SF_ELAPSED,
                           .gear = 'N'};
    expect(&s, SF_CLASSIC, "d0631b00248343064e540700005408000054090000460b00000000");
    expect(&s, SF_COMPACT, "d06316006ff3130500600d0082040711020004063c00");

    /* One-bit values spanning two bytes, and every compact width boundary. */
    s = (struct sf_sample){DASH, '1', 1, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0};
    expect(&s, SF_COMPACT, "d0631a009738130a0060110082070711111c1a11f90104061f00");
    s = (struct sf_sample){DASH, 'R', 65535, 1000, 9990, 16843025, 16843026, 273, 274, 17, 18, 0, 0, 0};
    expect(&s, SF_COMPACT, "d06334001bf6130a00602b0003330f8404061c3f40ff00850407c1e1edfed60200"
                           "00060affffff8703090200c079441201010100");
    s = (struct sf_sample){DASH ^ (SF_GEAR | SF_SPEED), 0, 274, 273, 0, 65809, 65810, 1, 2, 3, 4, 0, 0, 0};
    expect(&s, SF_COMPACT, "d0632600951b130800601d000231018303321110020408ff850307030000ffff060b00000000");
}

/* Adler-32 of concatenated fresh SDK 2.66 messages in ascending mask order.
 * This keeps 16,384 reference cases reproducible without the Windows DLL. */
static void all_subsets(enum sf_format format, uint32_t expected)
{
    uint32_t a = 1, b = 0;
    struct sf_sample s = race;
    for (s.present = 0; s.present <= SF_ALL; s.present++) {
        uint8_t frame[SF_FRAME_MAX];
        size_t n = sf_encode(frame, sizeof frame, format, &s);
        assert(n >= 6 && n <= sizeof frame);
        assert(frame[2] == n && frame[3] == 0);
        for (size_t i = 0; i < n; i++) {
            a = (a + frame[i]) % 65521;
            b = (b + a) % 65521;
        }
    }
    assert(((b << 16) | a) == expected);
}

static void invalid(void)
{
    uint8_t frame[SF_FRAME_MAX] = {0};
    struct sf_sample bad[] = {
        {.present = SF_ALL + 1}, {.present = SF_GEAR, .gear = 4},
        {.present = SF_RPM, .rpm = 65536}, {.present = SF_RPM_PERCENT, .rpm_percent_x10 = 1001},
        {.present = SF_SPEED, .speed_kmh_x10 = 9991}, {.present = SF_BEST, .best_ms = 0},
        {.present = SF_ELAPSED, .elapsed_ms = UINT32_MAX}, {.present = SF_POSITION},
        {.present = SF_LAP, .lap = 10000}, {.present = SF_LAPS}, {.present = SF_DRIVERS},
        {.present = SF_BEST_DELTA, .best_delta_ms = INT32_MIN},
        {.present = SF_AHEAD, .ahead_ms = UINT32_MAX}, {.present = SF_BEHIND, .behind_ms = UINT32_MAX},
        {.present = SF_LAPS | SF_LAP, .laps = 5, .lap = 6},
        {.present = SF_POSITION | SF_DRIVERS, .position = 21, .drivers = 20}
    };
    assert(!sf_encode(NULL, sizeof frame, SF_CLASSIC, &race));
    assert(!sf_encode(frame, sizeof frame, SF_CLASSIC, NULL));
    assert(!sf_encode(frame, sizeof frame, (enum sf_format)99, &race));
    for (size_t i = 0; i < sizeof bad / sizeof bad[0]; i++) {
        assert(!sf_encode(frame, sizeof frame, SF_CLASSIC, &bad[i]));
        assert(!sf_encode(frame, sizeof frame, SF_COMPACT, &bad[i]));
    }
    for (size_t i = 0; i < sizeof frame; i++) assert(!frame[i]);
}

static void fragments(void)
{
    uint8_t frame[SF_FRAME_MAX], reports[3 * SF_REPORT_BYTES];
    memset(reports, 0xaa, sizeof reports);
    size_t n = sf_encode(frame, sizeof frame, SF_COMPACT, &race);
    assert(!sf_pack_classic(reports, sizeof reports, frame, n));
    n = sf_encode(frame, sizeof frame, SF_CLASSIC, &race);
    assert(n == 67);
    assert(!sf_pack_classic(reports, sizeof reports - 1, frame, n));
    assert(!sf_pack_classic(reports, sizeof reports, frame, n - 1));
    frame[8] ^= 1;
    assert(!sf_pack_classic(reports, sizeof reports, frame, n));
    frame[8] ^= 1;
    for (size_t i = 0; i < sizeof reports; i++) assert(reports[i] == 0xaa);

    assert(sf_pack_classic(reports, sizeof reports, frame, n) == sizeof reports);
    for (size_t i = 0; i < 3; i++) {
        const uint8_t *r = reports + 64 * i;
        assert(r[0] == 0x60 && r[1] == 0 && r[2] == 0x42);
        assert(r[3] == (i == 2 ? 3 : 32));
        assert(!memcmp(r + 4, frame + 32 * i, r[3]));
        for (size_t j = 4u + r[3]; j < 64; j++) assert(!r[j]);
    }
}

static void session(void)
{
    uint8_t reports[3 * SF_REPORT_BYTES];
    const uint32_t id = 0x04030201;
    memset(reports, 0xaa, sizeof reports);
    assert(!sf_session_reports(reports, sizeof reports - 1, SF_HELLO, id));
    assert(!sf_session_reports(reports, sizeof reports, (enum sf_command)99, id));
    assert(!sf_session_reports(NULL, sizeof reports, SF_ACTIVATE, id));
    for (size_t i = 0; i < sizeof reports; i++) assert(reports[i] == 0xaa);
    assert(sf_session_reports(reports, sizeof reports, SF_HELLO, id) == 192);
    assert(!memcmp(reports, "\x60\x00\x42\x08\xd0\x63\x15\x00\x20\xc2\x1f\x01", 12));
    assert(!memcmp(reports + 64, "\x60\x00\x42\x08\xf4\x65\x00\x0a\x71\x02\x71\x02", 12));
    assert(!memcmp(reports + 128, "\x60\x00\x42\x05\x01\x02\x03\x04\x03", 9));
    assert(sf_session_reports(reports, 64, SF_ACTIVATE, id) == 64);
    assert(!memcmp(reports, "\x60\x00\x42\x07\xd0\x63\x07\x00\x71\x55\x21", 11));
    assert(sf_session_reports(reports, 64, SF_END, id) == 64);
    assert(!memcmp(reports, "\x60\x00\x42\x07\xd0\x63\x07\x00\x74\xc5\x11", 11));

    const struct sf_sample s = {.present = SF_GEAR | SF_RPM | SF_RPM_PERCENT | SF_SPEED,
        .gear = '3', .rpm = 7800, .rpm_percent_x10 = 520, .speed_kmh_x10 = 1230};
    assert(!sf_dashboard_reports(reports, 127, &s, 1));
    assert(!sf_dashboard_reports(reports, sizeof reports, &s, 0x8000));
    assert(!sf_dashboard_reports(reports, sizeof reports, NULL, 0));
    assert(sf_dashboard_reports(reports, sizeof reports, &s, 0x7fff) == 128);
    assert(!memcmp(reports, "\x60\x00\x42\x20\xd0\x63\x23\x00\x75\x42\x43\x06\x33"
                   "\x54\x07\x78\x1e\x54\x08\x08\x02\x54\x09\xce\x04\x40\x0e\x00"
                   "\x05\x00\x00\x00\x4b\x00\x0f\xff", 36));
    assert(!memcmp(reports + 64, "\x60\x00\x42\x03\x7f\x00\x00", 7));
    assert(sf_dashboard_reports(reports, sizeof reports, &s, 0) == 128);
    assert(!reports[35] && !reports[68]);
    assert(sf_dashboard_reports(reports, sizeof reports, &race, 1) == 192);
}

static void drive(void)
{
    uint8_t packet[SF_DRIVE_BYTES] = {'D', 'R', 'V', '1', '3', 15, 0, 0,
        0xce, 4, 0x78, 0x1e, 8, 2};
    uint8_t r[3 * SF_REPORT_BYTES], m[96];
    for (uint8_t flag = 0; flag <= 3; flag++) {
        packet[6] = flag;
        assert(sf_drive_reports(r, sizeof r, packet) == 128);
        memcpy(m, r + 4, 32);
        memcpy(m + 32, r + 68, 18);
        assert(m[2] == 50 && m[8] == '3' && m[19] == 0xce && m[20] == 4);
        for (int i = 0; i < 3; i++) {
            assert(m[27 + i * 3] == 0x43 && m[28 + i * 3] == 70 + i);
            assert(m[29 + i * 3] == (flag == i + 1));
        }
        assert(m[46] == 0xff && m[47] == 0x7f);
    }
    packet[14] = 2;
    packet[16] = 4;
    packet[24] = 1;
    assert(sf_drive_reports(r, sizeof r, packet) == 128);
    assert(r[67] == 32);
    packet[6] = 4;
    assert(!sf_drive_reports(r, sizeof r, packet));
    packet[6] = 0;
    packet[5] = 16;
    assert(!sf_drive_reports(r, sizeof r, packet));
    packet[5] = 0;
    packet[0] = 0;
    assert(!sf_drive_reports(r, sizeof r, packet));
}

int main(void)
{
    examples();
    fragments();
    session();
    drive();
    all_subsets(SF_CLASSIC, 0x817d3513);
    all_subsets(SF_COMPACT, 0x7f43365e);
    invalid();
    puts("SF1000 display encoders passed reference, field subset and validation tests.");
    return 0;
}
