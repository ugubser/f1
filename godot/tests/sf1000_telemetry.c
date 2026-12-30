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

/* Exercise the real session loops with a scripted clock and fake endpoints. */
#include "../sf1000/native/force.h"
typedef int DisplayDevice;
static int stopping, scenario, step, has_focus, opened, updates, closed, display_count;
static uint64_t now;
static unsigned kinds[14];
static unsigned demo_frames, demo_ended, demo_levels;

static uint64_t clock_ms(void) { return now; }
static void delay_ms(unsigned ms) { now += ms; }
static int session_id(uint32_t *id) { *id = 1; return 1; }
static int pipe_ready(void) { return 1; }
static int foreground(void) { return has_focus; }
static int open_wheel(void) { opened++; return 1; }
static void release(void) { closed++; }
static unsigned bumps, stops, muted;
static int quiet(void) { muted++; return 1; }
static int play_bump(unsigned strength, unsigned period)
{
    assert(has_focus && strength == 600 && period == 70);
    bumps++;
    return 1;
}

static int stop_bump(void)
{
    stops++;
    return 1;
}

static int apply(unsigned axis, unsigned value)
{
    unsigned spring = scenario == 3 && step < 6 ? 200 : SPRING_LIMIT;
    assert(has_focus && axis < 2 && value == (axis ? (unsigned)DAMPER_LIMIT : spring));
    updates++;
    return 1;
}

static int transmit(DisplayDevice dev, const uint8_t *r, size_t bytes)
{
    assert(dev && bytes && bytes % SF_REPORT_BYTES == 0);
    for (size_t i = 0; i < bytes; i += SF_REPORT_BYTES)
        assert(!memcmp(r + i, "\x60\x00\x42", 3) && r[i+3] && r[i+3] <= SF_FRAGMENT_BYTES);
    if (dev == 2) {
        if (r[10] == 0x11) demo_ended++;
        else if (r[10] == 0x43) {
            assert(bytes == 128 && r[3] == 32 && r[67] == 3);
            assert(r[32] == 75 && r[34] == 15);
            unsigned mask = r[35] + 256u * r[68];
            assert(mask && mask <= 0x7fff && !(mask & (mask + 1u)));
            if (mask == 1) demo_levels |= 1;
            if (mask == 0x7fff) demo_levels |= 2;
            int high = (int)((demo_frames * 80u / 3000u) % 2u);
            assert(r[12] == (high ? '5' : '3'));
            assert(r[23] + 256 * r[24] == (high ? 2050 : 1230));
            demo_frames++;
            if (scenario == 5) return 0; /* failed write */
            if (scenario == 6) stopping = 1;
        } else assert(r[10] == 0x1f || r[10] == 0x21);
        return 1;
    }
    assert(display_count < 14);
    kinds[display_count++] = r[10];
    return 1;
}

static int read_latest(uint8_t *data, size_t size)
{
    memset(data, 0, size);
    step++;
    if (scenario == 7) {
        /* If a busy host always delivers the same group number, the HID
         * writer must still send wear and temperature once per four writes. */
        if (step > 9) return -1;
        assert(size == SF_DRIVE_BYTES);
        memcpy(data, "DRV24", 5);
        data[60] = 2;
        data[62] = 112;
    } else if (scenario == 0) {
        assert(size == SF_DRIVE_BYTES);
        if (step == 5) { now += 501; return 0; }
        if (step == 7) return -1;
        memcpy(data, "DRV2N", 5);
        data[78] = (uint8_t)(step >= 3);
    } else {
        assert(size == FORCE_BYTES);
        if (scenario == 4) {
            has_focus = 1;
            if (step == 3) { now += 90; return 0; }
            if (step == 4) assert(muted == 1 && closed == 0);
            if (step == 5) assert(updates == 2);
            if (step == 6) { memcpy(data, "FFB2", 4); return 1; } /* explicit zero, stop immediately */
            if (step == 7) { assert(muted == 2); now += 501; return 0; }
            if (step == 8) { assert(closed == 1); return -1; }
            memcpy(data, "FFB2\x20\x03\xc8\x00", 8);
            return 1;
        }
        if (scenario == 3) {
            /* Start on step 2, sustain through 3-4, renew at 5, road at 6. */
            if (step == 7) return -1;
            has_focus = 1;
            now += 25;
            memcpy(data, "FFB2\x20\x03\xc8\x00", 8);
            if (step < 6) {
                data[8] = 88;
                data[9] = 2;
                data[10] = 70;
            }
            return 1;
        }
        if (step == 7) {
            if (scenario == 1) assert(closed == 1 && muted == 1);
            return -1;
        }
        has_focus = step != 3;
        if (step == 6) { now += 80; return 0; }
        memcpy(data, "FFB2\x20\x03\xc8\x00", 8);
        if (scenario == 2 && step == 2) data[6]++;
    }
    return 1;
}

#include "../sf1000/native/live.h"
#include "../sf1000/native/display_test.h"
#include "../sf1000/native/feedback.h"

static void demo(void)
{
    struct sf_sample sample = {0};
    assert(!display_test(2, 0, sample, 16) && !demo_ended);
    assert(display_test(2, 1, sample, 0));
    assert(demo_frames == 188 && demo_levels == 3 && demo_ended == 1);
    scenario = 5;
    demo_frames = 0;
    assert(!display_test(2, 1, sample, 0) && demo_frames == 1 && demo_ended == 2);
    scenario = 6;
    demo_frames = 0;
    sample.gear = '3';
    sample.speed_kmh_x10 = 1230;
    assert(display_test(2, 0, sample, 7) && demo_frames == 1 && demo_ended == 3);
    assert(!opened && !updates);
    scenario = stopping = 0;
}

static void sessions(void)
{
    const unsigned expected[] = {31,31,33,67,17,31,31,33,67,17,31,31};
    unsigned counts[4] = {0};
    assert(live(1, counts) && counts[0] == 2);
    assert(display_count == 14);
    assert(!memcmp(kinds, expected, sizeof expected));
    assert(kinds[12] == 33 && kinds[13] == 17);
    scenario = 7;
    step = display_count = 0;
    memset(counts, 0, sizeof counts);
    assert(live(1, counts));
    for (unsigned i = 0; i < 4; i++) assert(counts[i] == 2);
    scenario = 1;
    step = 0;
    assert(spring_slope(800, 1) == 4000 && spring_slope(800, 0) == 800);
    assert(!spring_slope(0, 1));
    assert(spring_limit(420, 0) == 420 && spring_limit(420, 1) == 840);
    assert(spring_limit(800, 1) == 1600 && spring_slope(spring_limit(800, 1), 1) == 8000);
    assert(!spring_limit(0, 1) && !spring_limit(801, 1));
    assert(feedback());
    assert(opened == 2 && updates == 4 && closed >= 2);
    scenario = 2;
    step = updates = 0;
    assert(!feedback() && !updates);
    scenario = 3;
    step = updates = 0;
    assert(feedback() && bumps == 2 && stops == 2 && updates == 10);
    scenario = 4;
    step = updates = closed = opened = 0;
    muted = 0;
    assert(feedback() && opened == 1 && updates == 4 && muted == 2);
    struct force_sample request;
    uint8_t packet[FORCE_BYTES] = {'F','F','B','2',0x21,3,0,0};
    assert(!decode_force(packet, &request));
    packet[4] = 0;
    packet[0] = 'X';
    assert(!decode_force(packet, &request));
}

static void extended(void)
{
    uint8_t p[SF_DRIVE_BYTES] = {'D','R','V','2','5',12,1,0};
    uint8_t r[SF_DISPLAY_BYTES], m[SF_FRAME_MAX];
    p[14] = 2;
    p[16] = 4;
    p[18] = 20;
    p[24] = 1;
    p[28] = 10;
    p[40] = 1;
    p[56] = 0x10;
    p[57] = 0x27;
    p[60] = 4;
    p[61] = 7;
    p[62] = 0xc4;
    p[63] = 9; /* 25% */
    p[64] = 0x90;
    p[65] = 0x5f;
    p[66] = 1; /* 90000 */
    p[68] = 3;
    p[69] = 2;
    p[72] = 0xfe;
    p[73] = 0xff;
    for (p[7] = 0; p[7] < 4; p[7]++) {
        size_t n = sf_drive_reports(r, sizeof r, p);
        assert(n == 256 && !sf_drive_reports(r, n - 1, p));
        size_t len = 0;
        for (size_t i = 0; i < n; i += 64) {
            assert(r[i + 3] <= 32);
            memcpy(m + len, r + i + 4, r[i + 3]);
            len += r[i + 3];
        }
        assert(len == m[2] && m[8] == '5' && m[len - 7] == 75);
        const uint8_t *a = m + 41;
        switch (p[7]) {
        case 0:
            assert(!memcmp(a, "\x54\x1b\x10\x27", 4));
            assert(!memcmp(m + len - 32, "\x43\x1d\x01\x43\x40\x01\x43\x49\x01", 9));
            break;
        case 1:
            assert(!memcmp(a, "\x50\x13\x00\x20\x00\x23\x00" "INTERMEDIATE", 19));
            assert(a[26] == 36 && a[43] == 77);
            for (size_t i = 0; i < 4; i++) {
                assert(!memcmp(a + 28 + 2 * i, "\x98\x3a", 2));
                assert(!memcmp(a + 45 + 2 * i, "\x98\x3a", 2));
            }
            break;
        case 2:
            assert(a[19] == 37 && a[44] == 38);
            assert(!memcmp(a + 21, "\x90\x5f\x01\x00", 4));
            break;
        case 3:
            assert(a[2] == 3 && a[10] == 57 && a[12] == 2 && a[23] == 58);
            assert(!memcmp(a + 25, "\xfe\xff\xff\xff", 4));
            break;
        }
    }
    assert(!sf_drive_reports(r, sizeof r, p));
    p[7] = 1;
    /* Both sides of 50%, including 20% worn -> 80% left and
     * 70% worn -> 30% left, must decrease as the tyre wears. */
    for (unsigned basis_points = 0; basis_points <= 10000; basis_points++) {
        p[62] = (uint8_t)basis_points;
        p[63] = (uint8_t)(basis_points >> 8);
        assert(sf_drive_reports(r, sizeof r, p) == 256);
        for (size_t j = 0; j < 4; j++) memcpy(m + j * 32, r + j * 64 + 4, 32);
        for (size_t j = 0; j < 4; j++) {
            const uint8_t *first = m + 41 + 28 + j * 2;
            const uint8_t *second = m + 41 + 45 + j * 2;
            assert(first[0] + 256u * first[1] == (10000 - basis_points) * 2);
            assert(!memcmp(first, second, 2));
        }
    }
    p[60] = 6;
    assert(!sf_drive_reports(r, sizeof r, p));
    p[60] = 1;
    p[63] = 40;
    assert(!sf_drive_reports(r, sizeof r, p));
}

int main(void)
{
    examples();
    fragments();
    session();
    drive();
    extended();
    demo();
    sessions();
    all_subsets(SF_CLASSIC, 0x817d3513);
    all_subsets(SF_COMPACT, 0x7f43365e);
    invalid();
    puts("SF1000 display encoders passed reference, field subset and validation tests.");
    return 0;
}
