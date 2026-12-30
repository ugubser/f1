/* Local, single-effect TS-XW checks. The paused Drive panel can select
 * one condition. Only the wheel itself can start or sustain the hold. */
#import <AppKit/AppKit.h>
#include <IOKit/hid/IOHIDManager.h>
#include <mach/mach_time.h>
#include <poll.h>
#include <signal.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/stat.h>
#include <termios.h>
#include <time.h>
#include "macos_lock.h"
#include "tsxw_effects.h"

static volatile sig_atomic_t cancelled;
static IOHIDDeviceRef device;
static int confirmed, attempted, started;
static pid_t terminal;
static uint64_t clock_ms(void);
static void pump(void);
static int bench_ready(void);
static int bench_send(enum tsxw_command cmd, const struct force_sample *s);
static void bench_wait(uint64_t until, int interruptible);
#include "bench_test.h"
#include "condition_test.h"
#include "bench_pipe.h"

static struct steering_check steering, after_confirmation;
static int steering_test;
static int rumble_test;
static const struct { const char *name; unsigned slot, level; } bursts[] = {
    {"Kerb", 1, TSXW_FIRM_KERB}, {"Collision", 1, TSXW_HARD_HIT},
    {"Kerb", 3, TSXW_FIRM_KERB}, {"Collision", 3, TSXW_HARD_HIT},
    {"Original kerb check", 1, 333}
};
static unsigned burst;
static pid_t owner;
static struct panel_link panel;
static const char *outcome = "unavailable";
static enum bench_effect effect;
static struct paddle_hold paddle;
static uint64_t first_condition, first_stop, released;
static unsigned ramp_writes, refreshes;
static int rechecking;
static mach_timebase_info_data_t timebase;
static const char *sensor_error;
static NSMutableString *journal;
static unsigned at_start, observed, peak_motion, accepted, stops;
static int start_accepted;

/* Atomic nonblocking status lines to the UI. An unresponsive viewer must
 * never delay a stop. Times and levels are requests, not measurements. */
static void status_line(const char *state, int final)
{
    if (!owner) return;
    static uint64_t next;
    static const char *previous;
    uint64_t now = clock_ms();
    if (!final && state == previous && now < next) return;
    previous = state;
    next = now + 40;
    struct force_sample peak = ramp_step(effect, ramp_writes ? ramp_writes - 1 : 0);
    uint64_t ms = first_condition ? (first_stop ? first_stop : now) - first_condition : 0;
    char line[96];
    int n = snprintf(line, sizeof line, "%s %s %u %u %llu %u\n",
        final ? "end" : "test", state, paddle.reports ? paddle.latest : 32768,
        ramp_writes ? peak.spring + peak.damper : 0, (unsigned long long)ms, stops);
    if (n <= 0 || n >= (int)sizeof line || write(STDOUT_FILENO, line, (size_t)n) != n)
        cancelled = 1;
}

/* Only aggregate diagnostics, never HID packets, device identifiers or
 * terminal input. Print and save after the stop sequence, never during it. */
static void note(NSString *format, ...) NS_FORMAT_FUNCTION(1,2);
static void note(NSString *format, ...)
{
    va_list args;
    va_start(args, format);
    NSString *line = [[[NSString alloc] initWithFormat:format arguments:args] autorelease];
    va_end(args);
    if (!owner) puts(line.UTF8String);
    [journal appendFormat:@"%@\n", line];
}

static void save_summary(void)
{
    NSString *dir = NSBundle.mainBundle.executablePath.stringByDeletingLastPathComponent;
    NSString *name = rumble_test ? @"tsxw-rumble.log" : !steering_test ? @"tsxw-kerb.log" :
        effect == TEST_SPRING ? @"tsxw-spring.log" :
        effect == TEST_DAMPER ? @"tsxw-damper.log" : @"tsxw-steering.log";
    NSString *path = [dir stringByAppendingPathComponent:name];
    if (![journal writeToFile:path atomically:YES encoding:NSUTF8StringEncoding error:NULL])
        fputs("Could not save the local test summary.\n", stderr);
    else if (!owner && !rumble_test) printf("Saved the result in godot/build/%s.\n", name.UTF8String);
}

static void explain_steering(void)
{
    if (sensor_error) { note(@"%s", sensor_error); return; }
    if (cancelled) { note(@"Cancelled by operator."); return; }
    switch (paddle.fault) {
    case PADDLE_OK: break;
    case PADDLE_FORMAT: note(@"Invalid paddle input report."); return;
    case PADDLE_UNEXPECTED: note(@"Unexpected button change. Use only one digital gear paddle when prompted."); return;
    case PADDLE_RELEASED: note(@"Paddle released."); return;
    case PADDLE_STALE:
        if (paddle.silence)
            note(@"No new steering report for %llu ms at cancellation (limit %d ms).",
                 (unsigned long long)paddle.silence, INPUT_GAP_MS);
        else
            note(@"Steering report arrived after a %llu ms gap (limit %d ms).",
                 (unsigned long long)paddle.longest_gap, INPUT_GAP_MS);
        return;
    case PADDLE_DELAYED: note(@"Delayed or invalid HID timestamp."); return;
    case PADDLE_TRAVEL: note(@"Travel limit reached. Use a smaller turn."); return;
    case PADDLE_JUMP: note(@"Steering changed too quickly."); return;
    }
    if (steering_test) return;
    switch (steering_status(&steering, clock_ms())) {
    case STEERING_OK: return;
    case STEERING_MISSING: note(@"No steering reports arrived from the base."); break;
    case STEERING_SHORT: note(@"Too few fresh steering samples to verify rest."); break;
    case STEERING_STALE: note(@"Steering data was stale or its timestamp was invalid."); break;
    case STEERING_FORMAT: note(@"Unexpected steering report format."); break;
    case STEERING_GAP: note(@"Steering reports were out of order or more than 325 ms apart."); break;
    case STEERING_OFF_CENTRE:
        note(@"Rim off centre. Centre it before opening the test, then let go."); break;
    case STEERING_MOVED:
        note(@"Rim moved during the stationary check."); break;
    }
    if (steering.samples)
        note(@"%u samples, steering span %u counts (limit 128), centre offset %d counts (limit ±1638).",
            steering.samples, steering.high - steering.low, (int)steering.latest - 32768);
}

static void cancel(int sig)
{
    (void)sig;
    cancelled = 1;
}

static uint64_t clock_ms(void)
{
    return clock_gettime_nsec_np(CLOCK_MONOTONIC_RAW) / 1000000;
}

static int local_terminal(void)
{
    return isatty(STDIN_FILENO) && isatty(STDOUT_FILENO) &&
        tcgetpgrp(STDIN_FILENO) == getpgrp() &&
        !getenv("SSH_TTY") && !getenv("SSH_CONNECTION");
}

static int in_front(void)
{
    if (owner) {
        if (getppid() != owner || !panel_poll(&panel, STDIN_FILENO, clock_ms())) {
            if (panel.stopped == PANEL_EXPIRED) {
                outcome = "heartbeat";
                sensor_error = "Drive stopped responding during the test.";
            } else {
                outcome = "cancelled";
                sensor_error = "Drive stopped the test.";
            }
            return 0;
        }
        if (NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier == owner) return 1;
        outcome = "focus";
        sensor_error = "Drive lost focus.";
        return 0;
    }
    return local_terminal() && terminal > 0 &&
        NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier == terminal;
}

static int input_ready(void)
{
    if (steering_test || rumble_test)
        return paddle_recent(&paddle, clock_ms()) && paddle.reports >= 2;
    return steering_ready(&steering, clock_ms());
}

static int confirm(void)
{
    if (owner) {
        if (!in_front() || !panel.selected) return 0;
        effect = panel.selected;
        return 1;
    }
    NSRunningApplication *active = NSWorkspace.sharedWorkspace.frontmostApplication;
    if (![active.bundleIdentifier isEqualToString:@"com.apple.Terminal"] || !local_terminal()) {
        fputs("Open this shortcut locally in Apple Terminal.\n", stderr);
        return 0;
    }
    terminal = active.processIdentifier;
    if (tcflush(STDIN_FILENO, TCIFLUSH)) return 0;
    puts(steering_test ? "\nExperimental TS-XW test. One steering effect for up to 5 seconds."
                       : "\nExperimental TS-XW test. One 70 ms kerb vibration requested.");
    puts("The wheel may move unexpectedly. The physical force and duration are unverified.");
    puts("Close Drive and other wheel apps. Leave the rim fitted and secure the base.");
    puts("Wait for calibration to finish. Centre the rim and clear everyone from the rim and pedals.");
    puts("Keep the power plug accessible. Cut power if movement continues or is abnormal.");
    if (steering_test) {
        puts("Keep both hands on the grips during the test. Never reach through the rim.");
        puts("Release the paddle to stop. Stop at once for pulling away from centre or oscillation.");
        puts("Ready. Type SPRING for centring or DAMPER for drag and press Return within 60 seconds.");
        puts("Wait for the paddle instructions. No force during the first tap.");
    } else puts("Ready. Leave the rim untouched. Type KERB and press Return within 60 seconds to trigger once.");
    puts("Anything else cancels. Keep this Terminal in front.");
    fflush(stdout);
    struct pollfd input = {STDIN_FILENO, POLLIN, 0};
    uint64_t until = clock_ms() + 60000;
    for (;;) {
        pump();
        if (cancelled || paddle.fault || !in_front() || clock_ms() >= until ||
            !input_ready()) {
            explain_steering();
            return 0;
        }
        int ready = poll(&input, 1, 0);
        if (!ready) continue;
        if (ready < 0 || input.revents != POLLIN) return 0;
        break;
    }
    char line[32];
    ssize_t n = read(STDIN_FILENO, line, sizeof line);
    if (n <= 0 || !in_front() || cancelled) return 0;
    effect = selection(steering_test, line, (size_t)n);
    return effect != TEST_NONE;
}

#include "macos_base.h"

static void removed(void *ctx, IOReturn result, void *sender)
{
    (void)ctx; (void)result; (void)sender;
    sensor_error = "Wheel disconnected.";
    outcome = "disconnected";
    cancelled = 1;
}

static void motion(void *ctx, IOReturn result, void *sender, IOHIDReportType type,
                   uint32_t id, uint8_t *bytes, CFIndex length, uint64_t stamp)
{
    (void)ctx; (void)sender;
    if (result != kIOReturnSuccess) {
        sensor_error = "HID input failed.";
        outcome = "input";
        cancelled = 1;
        return;
    }
    if (type != kIOHIDReportTypeInput || id != 7) return;
    /* Freeze the release reason and motion counters when the first stop
     * is submitted. A later release during teardown did not trigger it. */
    if (steering_test && first_stop) return;
    uint64_t now = mach_absolute_time();
    uint64_t age_limit = paddle.phase == PLAYING ? 80000000 : 100000000;
    if (stamp > now || now - stamp > age_limit * timebase.denom / timebase.numer) {
        steering.invalid = STEERING_STALE;
        if ((steering_test || rumble_test) && !paddle.fault) paddle.fault = PADDLE_DELAYED;
        return;
    }
    uint64_t ms = clock_ms();
    if (steering_test || rumble_test) {
        paddle_sample(&paddle, bytes, (size_t)length, ms);
        if (paddle.fault == PADDLE_RELEASED && !released) released = ms;
        if (steering_test || paddle.fault) return;
    } else {
        sample_steering(&steering, bytes, (size_t)length, ms);
        if (rechecking) sample_steering(&after_confirmation, bytes, (size_t)length, ms);
    }
    if (started && length == 15 && bytes[0] == 7) {
        unsigned delta = distance_between(rumble_test ? paddle.latest : steering.latest, at_start);
        if (delta > peak_motion) peak_motion = delta;
        observed++;
    }
}

static int bench_ready(void)
{
    if (!confirmed || cancelled || sensor_error || first_stop) return 0;
    if (!in_front()) {
        if (!owner) sensor_error = "Terminal lost focus.";
        return 0;
    }
    if (!steering_test) return input_ready();
    uint64_t now = clock_ms();
    if (paddle_live(&paddle, now)) {
        status_line(ramp_writes ? "active" : "holding", 0);
        return !cancelled;
    }
    paddle_interrupted(&paddle, now);
    return 0;
}

static void pump(void)
{
    CFRunLoopRunInMode(kCFRunLoopDefaultMode, 0.002, true);
}

static void bench_wait(uint64_t until, int interruptible)
{
    while (clock_ms() < until && (!interruptible || bench_ready())) pump();
}

/* Completion contexts and their buffers outlive any late callback. A late
 * completion cannot be mistaken for the response to a subsequent stop. */
struct write_op {
    struct tsxw_report report;
    int done;
    IOReturn result;
};

static size_t write_count;
static IOReturn writes[MAX_WRITES];

static void complete(void *ctx, IOReturn result, void *sender, IOHIDReportType type,
                     uint32_t id, uint8_t *bytes, CFIndex length)
{
    (void)sender; (void)type; (void)id; (void)bytes; (void)length;
    struct write_op *op = ctx;
    op->result = result;
    op->done = 1;
}

static int bench_send(enum tsxw_command cmd, const struct force_sample *s)
{
    static struct write_op ops[MAX_WRITES];
    unsigned cycles = rumble_test ? bench_cycles(bursts[burst].level) : 1;
    if (!confirmed || write_count >= (steering_test ? MAX_WRITES : 8 + 2 * cycles)) return 0;
    int output = cmd == TSXW_DEFINE || cmd == TSXW_UPDATE || cmd == TSXW_START;
    if (output && !bench_ready()) return 0;
    if (steering_test) {
        if (effect != TEST_SPRING && effect != TEST_DAMPER) return 0;
        if (output && (first_stop || write_count >= MAX_WRITES - 4)) return 0;
        if (s) {
            const struct force_sample expect = ramp_step(effect, ramp_writes);
            if (ramp_writes >= ramp_count(effect) || cmd != (ramp_writes ? TSXW_UPDATE : TSXW_DEFINE) ||
                s->spring != expect.spring || s->damper != expect.damper || s->bump || s->period_ms) return 0;
        }
        if (cmd == TSXW_START && ramp_writes != ramp_count(effect)) return 0;
    } else if (rumble_test) {
        if (s && (s->spring || s->damper || s->period_ms != 70 ||
                  s->bump != (cmd == TSXW_DEFINE ? 33u : bursts[burst].level))) return 0;
        if (cmd == TSXW_START && refreshes >= cycles) return 0;
    } else if (effect != TEST_KERB || (s && (s->spring || s->damper || s->period_ms != 70 ||
        s->bump != (cmd == TSXW_DEFINE ? 33u : 333u)))) return 0;
    struct write_op *op = &ops[write_count];
    if (!tsxw_encode(&op->report, cmd, s)) return 0;
    op->done = 0;
    if (rumble_test && !op->report.bytes[1]) op->report.bytes[2] = (uint8_t)bursts[burst].slot;
    if (steering_test) {
        if (cmd == TSXW_DEFINE) first_condition = clock_ms();
        if (cmd == TSXW_STOP && first_condition && !first_stop) first_stop = clock_ms();
    } else if (cmd == TSXW_START) {
        if (started && !rumble_test) return 0;
        if (!started) at_start = rumble_test ? paddle.latest : steering.latest;
        started = 1;
    }
    attempted = 1;
    uint64_t deadline = clock_ms() + 40;
    IOReturn rc = IOHIDDeviceSetReportWithCallback(device, kIOHIDReportTypeOutput,
        0x60, op->report.bytes, sizeof op->report.bytes, 35, complete, op);
    if (rc == kIOReturnSuccess) {
        while (!op->done && clock_ms() < deadline) pump();
        rc = op->done ? op->result : kIOReturnTimeout;
    }
    writes[write_count++] = rc;
    if (rc != kIOReturnSuccess) return 0;
    accepted++;
    if (steering_test && s) ramp_writes++;
    if (cmd == TSXW_START) { start_accepted = 1; refreshes++; }
    if (cmd == TSXW_STOP && (started || first_condition)) stops++;
    return 1;
}

static int check_steering(void)
{
    uint64_t until = clock_ms() + 1600;
    while (!cancelled && !steering.invalid && !paddle.fault && clock_ms() < until) {
        if (owner && !in_front()) break;
        if (input_ready() && (!owner || panel.selected)) return 1;
        pump();
    }
    if ((steering_test || rumble_test) && !paddle.fault && !sensor_error) {
        outcome = "input";
        sensor_error = "No fresh steering or paddle reports.";
    }
    explain_steering();
    return 0;
}

static int same_base(void)
{
    IOHIDDeviceRef current = find_base();
    int same = current && IOObjectIsEqualTo(IOHIDDeviceGetService(device), IOHIDDeviceGetService(current));
    if (current) CFRelease(current);
    return same;
}

static const char *instruction(void)
{
    switch (paddle.phase) {
    case RELEASE_ALL: return "clear";
    case LEARN_PRESS: return "tap";
    case LEARN_RELEASE: return "release";
    case REST: return paddle.buttons ? "clear" : "rest";
    case WAIT_PRESS: return near_centre(&paddle) ? "hold" : "centre";
    case PRESSED: return "holding";
    case PLAYING: return "active";
    }
    return "clear";
}

static int prepare_condition(void)
{
    note(@"%s selected. Release the paddle to stop.", effect == TEST_SPRING ? "Spring" : "Damper");
    const char *previous = NULL;
    uint64_t until = clock_ms() + 45000;
    outcome = "cancelled";
    for (;;) {
        pump();
        if (cancelled || paddle.fault || !in_front()) return 0;
        uint64_t now = clock_ms();
        if (now >= until) {
            sensor_error = "Timed out waiting for paddle hold.";
            outcome = "timeout";
            return 0;
        }
        if (!paddle_recent(&paddle, now)) { paddle_interrupted(&paddle, now); return 0; }
        paddle_prepare(&paddle, now);
        const char *state = instruction();
        if (!owner && state != previous) {
            if (!strcmp(state, "tap")) puts("With both hands on the grips, tap and release one gear paddle.");
            if (!strcmp(state, "centre")) puts("Bring the wheel near centre before holding the paddle.");
            if (!strcmp(state, "clear")) puts("Release all buttons and paddles.");
            if (!strcmp(state, "hold")) puts("Hold the SAME paddle near centre. Wait for the starting prompt.");
            if (!strcmp(state, "active")) puts("Starting. Gently turn both ways. Release to stop, or wait up to five seconds.");
            fflush(stdout);
        }
        previous = state;
        if (paddle.phase == PLAYING) {
            if (!same_base()) { sensor_error = "Wheel connection changed."; outcome = "disconnected"; return 0; }
            return 1;
        }
        status_line(state, 0);
    }
}

static const char *paddle_outcome(void)
{
    switch (paddle.fault) {
    case PADDLE_RELEASED: return first_condition ? "released" : "cancelled";
    case PADDLE_UNEXPECTED: return "buttons";
    case PADDLE_FORMAT: return "input";
    case PADDLE_STALE: return "stale";
    case PADDLE_DELAYED: return "delayed";
    case PADDLE_TRAVEL: return "travel";
    case PADDLE_JUMP: return "jump";
    case PADDLE_OK: return outcome;
    }
    return "cancelled";
}

static int recheck_kerb(void)
{
    /* Only the hands-off vibration test requires a motionless rim. */
    uint64_t until = clock_ms() + 1600;
    rechecking = 1;
    puts("Rechecking steering. Keep clear.");
    while (!cancelled && !steering.invalid && in_front() &&
           clock_ms() < until && !steering_ready(&after_confirmation, clock_ms())) pump();
    rechecking = 0;
    return steering_ready(&after_confirmation, clock_ms()) && input_ready() && in_front() && !cancelled;
}

static int run_confirmed(void)
{
    if (!same_base() || !in_front() || cancelled || !input_ready()) {
        explain_steering();
        note(@"Device, input or foreground check failed. No commands sent.");
        return 0;
    }
    if (!(steering_test ? prepare_condition() : recheck_kerb())) {
        explain_steering();
        note(@"No commands sent.");
        outcome = paddle_outcome();
        return 0;
    }
    confirmed = 1;
    enum bench_result result = steering_test ? condition_once(effect) : kerb_once();
    confirmed = 0;
    if (result == BENCH_STOP_FAILED) outcome = "cut_power";
    else if (result == BENCH_FAILED) outcome = "write_failed";
    else if (result == BENCH_LATE) {
        sensor_error = "Missed the effect renewal deadline.";
        outcome = "late";
    }
    else if (result == BENCH_COMPLETE) outcome = "done";
    else outcome = paddle_outcome();
    if (result == BENCH_STOP_FAILED)
        note(@"Stop or cleanup failed. Keep clear and disconnect the base from power.");
    else if (steering_test && attempted)
        note(@"Release the paddle. Stop sequence accepted. Check that the force ended.");
    else if (result == BENCH_COMPLETE)
        note(@"One vibration requested. macOS accepted both stops. Check that the rim is still.");
    else if (attempted)
        note(@"Test interrupted. Stop commands sent. Keep clear until all motion stops.");
    else note(@"Cancelled. No commands sent.");
    if (result == BENCH_CANCELLED || (steering_test && result != BENCH_COMPLETE)) explain_steering();
    for (size_t i = 0; i < write_count; i++) {
        if (writes[i] != kIOReturnSuccess)
            note(@"TS-XW write %zu failed (0x%08X).", i + 1, (unsigned)writes[i]);
    }
    if (steering_test) {
        note(@"USB writes accepted %u/%zu. Ramp writes %u, refreshes %u, stops after definition %u.",
            accepted, write_count, ramp_writes, refreshes, stops);
        if (first_condition && first_stop)
            note(@"Definition to first stop request %llu ms. %u steering samples, peak offset from centre %u counts.",
                 (unsigned long long)(first_stop - first_condition), paddle.samples, paddle.peak);
        if (paddle.reports >= 2)
            note(@"Longest interval between received steering reports %llu ms, including preparation.",
                 (unsigned long long)paddle.longest_gap);
        if (released && first_stop && released <= first_stop)
            note(@"Paddle release to first stop request %llu ms.", (unsigned long long)(first_stop - released));
        if (!ramp_writes) note(@"No accepted condition definition.");
        return !sensor_error && !cancelled && ramp_writes && stops == 2 && (result == BENCH_COMPLETE ||
            (result == BENCH_CANCELLED && paddle.fault == PADDLE_RELEASED));
    }
    note(@"USB writes accepted %u/%zu. Start %s. Stops after start %u.",
        accepted, write_count, start_accepted ? "accepted" : started ? "failed" : "not sent", stops);
    if (start_accepted && result == BENCH_COMPLETE) bench_wait(clock_ms() + 520, 0);
    if (observed) note(@"After start, %u steering samples and peak change of %u counts.",
                       observed, peak_motion);
    else if (started) note(@"No fresh steering samples after start.");
    return result == BENCH_COMPLETE;
}

/* One explicit local line per burst. Discard buffered Returns while
 * playing. Only successful, fully completed writes can reuse the buffers. */
static int rumble_menu(void)
{
    NSRunningApplication *app = NSWorkspace.sharedWorkspace.frontmostApplication;
    if (![app.bundleIdentifier isEqualToString:@"com.apple.Terminal"] || !local_terminal()) {
        note(@"Open this shortcut in Apple Terminal.");
        return 0;
    }
    terminal = app.processIdentifier;
    puts("\nTS-XW rumble only   /   No steering or display output");
    puts("Secure the base and wait for calibration. Keep clear of the spokes.");
    puts("Cut base power for unexpected or continuing movement. Ctrl+C stops the test.\n");
    printf("Firm   /   Kerb %u x %u   /   Collision %u x %u   /   70 ms each\n",
           bursts[0].level, bench_cycles(bursts[0].level), bursts[1].level, bench_cycles(bursts[1].level));
    puts("                  Kerb      Collision");
    puts("Slot 1  Single      1           2");
    puts("Slot 3  All         3           4");
    puts("5 repeats the original single vibration. Q quits.");
    unsigned next = 0;
    while (!cancelled) {
        if (tcflush(STDIN_FILENO, TCIFLUSH)) return 0;
        printf("\nEnter for %u  %s on slot %u, or type a number and Enter > ",
               next + 1, bursts[next].name, bursts[next].slot);
        fflush(stdout);
        struct pollfd input = {STDIN_FILENO, POLLIN, 0};
        while (!cancelled && poll(&input, 1, 0) == 0) {
            CFRunLoopRunInMode(kCFRunLoopDefaultMode, .02, true);
            if (!input_ready()) { note(@"Wheel input interrupted. Reopen the test."); return 0; }
        }
        if (cancelled || input.revents != POLLIN) break;
        char line[32];
        ssize_t n = read(STDIN_FILENO, line, sizeof line);
        if (n <= 0 || (n == 2 && (*line == 'q' || *line == 'Q'))) break;
        if (n == 1 && *line == '\n') burst = next;
        else if (n == 2 && line[1] == '\n' && *line >= '1' && *line <= '5')
            burst = (unsigned)(*line - '1');
        else { puts("Choose 1 to 5, Enter or Q."); continue; }
        if (!same_base() || !in_front() || !input_ready() || cancelled) {
            note(@"Check wheel input and Terminal focus. No burst sent.");
            return 0;
        }
        write_count = accepted = refreshes = stops = observed = peak_motion = 0;
        started = 0;
        confirmed = 1;
        enum bench_result result = vibration_once(bursts[burst].level);
        confirmed = 0;
        started = 0;
        if (result == BENCH_STOP_FAILED)
            note(@"Stop unconfirmed. Disconnect base power now.");
        else if (result != BENCH_COMPLETE)
            note(@"Burst interrupted. %s", sensor_error ? sensor_error : "Check wheel input and USB.");
        note(@"%u  %s · slot %u · level %u · %u starts · %u/%zu USB writes · %u input samples · peak change %u counts",
             burst + 1, bursts[burst].name, bursts[burst].slot, bursts[burst].level, refreshes, accepted, write_count, observed, peak_motion);
        for (size_t i = 0; i < write_count; i++)
            if (writes[i] != kIOReturnSuccess) note(@"Write %zu failed (0x%08X).", i + 1, (unsigned)writes[i]);
        save_summary();
        if (result != BENCH_COMPLETE) return 0;
        next = burst == 4 ? 0 : (burst + 1) % 4;
    }
    if (sensor_error) { note(@"%s", sensor_error); return 0; }
    return 1;
}

static int check(int probe)
{
    device = find_base();
    if (!device) {
        note(@"Expected one USB TS-XW Racer in wheel mode (044F:B692). No commands sent.");
        return 1;
    }
    if (cancelled || IOHIDDeviceOpen(device, kIOHIDOptionsTypeNone) != kIOReturnSuccess) {
        note(@"Wheel unavailable. No commands sent.");
        return 1;
    }
    static uint8_t input[64];
    IOHIDDeviceRegisterRemovalCallback(device, removed, NULL);
    IOHIDDeviceRegisterInputReportWithTimeStampCallback(device, input, sizeof input, motion, NULL);
    IOHIDDeviceScheduleWithRunLoop(device, CFRunLoopGetCurrent(), kCFRunLoopDefaultMode);
    if (!owner) puts(rumble_test ? "Checking TS-XW input. No vibration until you press Enter."
                     : steering_test ? "Reading steering and paddle input. Release all buttons."
                                    : "Read-only check. Leave the rim centred and untouched.");
    int ok = check_steering();
    if (!ok) {
        if (steering_test) outcome = paddle_outcome();
        note(@"Steering check failed. No commands sent.");
    } else if (probe) {
        puts(steering_test || rumble_test ? "044F:B692, steering and buttons received. No commands sent."
                           : "044F:B692, stable centred steering. Read-only check passed. No commands sent.");
    } else if (rumble_test) {
        ok = rumble_menu();
    } else if (!confirm()) {
        note(@"Cancelled. No commands sent.");
        ok = 0;
    } else {
        ok = run_confirmed();
    }
    IOHIDDeviceUnscheduleFromRunLoop(device, CFRunLoopGetCurrent(), kCFRunLoopDefaultMode);
    IOHIDDeviceClose(device, kIOHIDOptionsTypeNone);
    return ok ? 0 : 1;
}

int main(int argc, char **argv)
{
    steering_test = argc >= 2 && !strcmp(argv[1], "--steering");
    rumble_test = argc >= 2 && !strcmp(argv[1], "--rumble");
    int offset = steering_test || rumble_test;
    int probe = argc == 2 + offset && !strcmp(argv[1 + offset], "--probe");
    if (argc == 3 && !strcmp(argv[1], "--drive")) {
        char *end;
        long pid = strtol(argv[2], &end, 10);
        if (*end || pid <= 1 || pid != getppid() || !nonblocking_fifo(STDIN_FILENO) ||
            !nonblocking_fifo(STDOUT_FILENO) || getenv("SSH_CONNECTION") || getenv("SSH_TTY")) return 2;
        owner = (pid_t)pid;
        steering_test = 1;
    } else if (!probe && (argc != 1 + offset || !local_terminal())) {
        fputs("For a read-only check use --probe. Motor tests require a local Terminal.\n", stderr);
        return 2;
    }
    signal(SIGINT, cancel);
    signal(SIGTERM, cancel);
    signal(SIGHUP, cancel);
    signal(SIGQUIT, cancel);
    signal(SIGTSTP, cancel);
    signal(SIGPIPE, SIG_IGN);
    @autoreleasepool {
        if (owner) {
            NSRunningApplication *parent = [NSRunningApplication runningApplicationWithProcessIdentifier:owner];
            if (![parent.bundleIdentifier isEqualToString:@"org.godotengine.godot"] || !in_front()) {
                status_line("focus", 1);
                return 2;
            }
        }
        int display = lock_helper(0), force = lock_helper(1);
        if (display < 0 || force < 0 || mach_timebase_info(&timebase) != KERN_SUCCESS) {
            status_line("busy", 1);
            fputs("Cannot run the test. Close Drive and other wheel tools.\n", stderr);
            return 1;
        }
        if (!probe) {
            umask(077);
            journal = [NSMutableString stringWithFormat:@"TS-XW %s check %@\n",
                       rumble_test ? "rumble" : steering_test ? "steering" : "kerb", [NSDate date]];
        }
        int result = check(probe);
        status_line(outcome, 1);
        if (device) CFRelease(device);
        if (journal) save_summary();
        close(force);
        close(display);
        return result;
    }
}
