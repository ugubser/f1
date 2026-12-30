/* Mac feedback for one unpaused run. This executable has no standalone motor
 * mode. It owns both locks and never opens a second HID connection. */
#import <AppKit/AppKit.h>
#include <IOKit/hid/IOHIDManager.h>
#include <mach/mach_time.h>
#include <errno.h>
#include <poll.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "macos_lock.h"
#include "macos_base.h"
#include "macos_pipe.h"
#include "telemetry.h"

typedef IOHIDDeviceRef DisplayDevice;
static volatile sig_atomic_t stopping;
static DisplayDevice device;
static pid_t parent;
static mach_timebase_info_data_t timebase;
static uint64_t input_after;
static const char *reason;
static int cleaning;
static int detached;

static void cancel(int sig)
{
    (void)sig;
    stopping = 1;
}

static uint64_t clock_ms(void)
{
    return clock_gettime_nsec_np(CLOCK_MONOTONIC) / 1000000;
}

static void pump(void)
{
    CFRunLoopRunInMode(kCFRunLoopDefaultMode, .001, true);
}

static void delay_ms(unsigned duration)
{
    uint64_t until = clock_ms() + duration;
    while ((cleaning || !stopping) && clock_ms() < until) pump();
}

static int race_write(const uint8_t *bytes);
#include "race_feedback.h"
static struct race_state state;

static int session_id(uint32_t *id)
{
    *id = arc4random();
    return 1;
}

static void removed(void *context, IOReturn result, void *sender)
{
    (void)context; (void)result; (void)sender;
    detached = 1;
    reason = "disconnected";
    stopping = 1;
}

static void motion(void *ctx, IOReturn result, void *sender, IOHIDReportType type,
                   uint32_t id, uint8_t *bytes, CFIndex length, uint64_t stamp)
{
    (void)ctx; (void)sender;
    if (stopping || cleaning) return;
    if (result == kIOReturnSuccess && (type != kIOHIDReportTypeInput || id != 7)) return;
    uint64_t now = clock_ms(), mach = mach_absolute_time();
    if (result != kIOReturnSuccess || length != 15 || !bytes || bytes[0] != 7) {
        reason = result != kIOReturnSuccess ? "input-io" : "input-format";
        stopping = 1;
        return;
    }
    /* A callback queued before the stop cannot prove the wheel has
     * recovered. Only count distinct, current steering reports. */
    if (stamp && stamp <= input_after) return;
    int timely = stamp && stamp <= mach &&
                 mach - stamp <= 80000000ull * timebase.denom / timebase.numer;
    if (timely) input_after = stamp;
    race_input_report(&state, now, timely);
}

static int in_front(void)
{
    @autoreleasepool {
        return getppid() == parent &&
            NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier == parent;
    }
}

static int ready(void)
{
    if (stopping) return 0;
    if (!in_front()) reason = "focus";
    /* During a run race_fresh checks input before every write and can
     * stop the effects while still servicing the game pipe. */
    else if (!state.started && !race_input_ready(&state, clock_ms())) reason = "input";
    else return 1;
    stopping = 1;
    return 0;
}

/* Never overwrite a timed-out callback's storage, including during a stop.
 * Reserve space for a failed resync, full shutdown and display end.
 * A late completion is not a confirmed stop. */
struct operation { uint8_t bytes[SF_REPORT_BYTES]; int done; IOReturn result; };

static void complete(void *context, IOReturn result, void *sender, IOHIDReportType type,
                     uint32_t id, uint8_t *bytes, CFIndex length)
{
    (void)sender; (void)type; (void)id; (void)bytes; (void)length;
    struct operation *op = context;
    op->result = result;
    op->done = 1;
}

static int race_write(const uint8_t *bytes)
{
    static struct operation ops[1 + 4 * CHANNELS + 2 + 1];
    static unsigned slot;
    if ((!cleaning && !ready()) || slot >= sizeof ops / sizeof *ops || bytes[0] != 0x60) return 0;
    /* The foreground application lookup can block. Recheck freshness
     * after it, immediately before submitting a report to the base. */
    if (!cleaning && (stopping || state.sync || !race_fresh(&state, clock_ms()))) {
        if (!reason) reason = "timeout";
        return 0;
    }
    struct operation *op = &ops[slot];
    op->done = 0;
    memcpy(op->bytes, bytes, sizeof op->bytes);
    uint64_t until = clock_ms() + 40;
    IOReturn rc = IOHIDDeviceSetReportWithCallback(device, kIOHIDReportTypeOutput, 0x60,
        op->bytes, sizeof op->bytes, 35, complete, op);
    if (rc != kIOReturnSuccess) return 0;
    while (!op->done && clock_ms() < until) pump();
    if (!op->done) { slot++; return 0; }
    return op->result == kIOReturnSuccess;
}

static int transmit(DisplayDevice dev, const uint8_t *reports, size_t bytes)
{
    if (dev != device || !bytes || bytes % SF_REPORT_BYTES) return 0;
    for (size_t i = 0; i < bytes; i += SF_REPORT_BYTES) {
        if (!race_write(reports + i)) return 0;
        delay_ms(8);
    }
    return 1;
}

#include "display_session.h"

static int request_frame(uint64_t now)
{
    char line[64];
    int length = snprintf(line, sizeof line, "q %u %u %u %u\n", state.seq,
                          state.peak, state.effects, race_activity(&state, now));
    return length > 0 && length < (int)sizeof line &&
        write(STDOUT_FILENO, line, (size_t)length) == length;
}

/* One fixed-size, atomic pipe write per question. A stop (X), closure or
 * malformed answer ends the process. No buffered work survives a stop. */
static const char *drive(void)
{
    uint8_t b[RACE_BYTES + 1];
    while (!stopping) {
        pump();
        if (!ready()) break;
        uint64_t now = clock_ms();
        if (!race_fresh(&state, now)) {
            if (state.sync == AWAIT_INPUT || (state.terminal && race_input_late(&state, now)))
                return "input";
            if (state.sync || state.terminal) return "timeout";
            cleaning = 1;
            int stopped = race_resync(&state, now);
            cleaning = 0;
            if (!stopped) return "unsafe";
            if (state.sync == AWAIT_INPUT) input_after = mach_absolute_time();
            continue; /* Recheck focus, device and input after the stops. */
        }
        ssize_t count = read(STDIN_FILENO, b, sizeof b);
        if (!count || (count > 0 && (b[0] == 'X' || (count == sizeof b && b[RACE_BYTES] == 'X'))))
            return "stopped";
        if (count < 0 && errno != EAGAIN && errno != EINTR) return "pipe";
        if (count > 0 && (count != RACE_BYTES || !race_accept(&state, b, now))) return "pipe";
        if (race_ask(&state, now) && !request_frame(now)) return "pipe";
        if (!race_step(&state, now)) {
            /* Foreground lookup can cross a deadline before submission.
             * Only that preflight timeout can use the stop path above. */
            if (!stopping && reason && !strcmp(reason, "timeout")) {
                reason = NULL;
                continue;
            }
            return reason ? reason : "write";
        }
        if (race_complete(&state)) return "stopped";
    }
    return reason ? reason : "stopped";
}

static const char *run(void)
{
    device = find_base();
    if (!device || IOHIDDeviceOpen(device, kIOHIDOptionsTypeNone) != kIOReturnSuccess)
        return "unavailable";
    static uint8_t input[64];
    IOHIDDeviceRegisterRemovalCallback(device, removed, NULL);
    IOHIDDeviceRegisterInputReportWithTimeStampCallback(device, input, sizeof input, motion, NULL);
    IOHIDDeviceScheduleWithRunLoop(device, CFRunLoopGetCurrent(), kCFRunLoopDefaultMode);
    uint64_t until = clock_ms() + 1200;
    while (!stopping && !race_input_ready(&state, clock_ms()) && clock_ms() < until) {
        pump();
        struct pollfd p = {STDIN_FILENO, POLLIN, 0};
        if (poll(&p, 1, 0) != 0) stopping = 1;
    }
    const char *outcome = "stopped";
    if (ready()) {
        outcome = begin_session(device) && ready() ? drive() : "write";
        cleaning = 1;
        if (!race_finish(&state)) outcome = "unsafe";
        else if (!control(device, SF_END, 0)) outcome = "write";
    } else if (reason) outcome = reason;
    IOHIDDeviceUnscheduleFromRunLoop(device, CFRunLoopGetCurrent(), kCFRunLoopDefaultMode);
    IOHIDDeviceClose(device, kIOHIDOptionsTypeNone);
    /* The old handle cannot confirm stops after an actual USB removal.
     * Discard the handle and let the next connection start a new session.
     * A failed stop on a still-attached device remains a distinct fault. */
    return detached ? "disconnected" : outcome;
}

int main(int argc, char **argv)
{
    if (argc != 4 || strcmp(argv[1], "--drive")) return 2;
    char *end;
    long pid = strtol(argv[2], &end, 10);
    if (*end || pid <= 1 || pid != getppid() || getenv("SSH_CONNECTION") || getenv("SSH_TTY") ||
        !nonblocking_fifo(STDIN_FILENO) || !nonblocking_fifo(STDOUT_FILENO)) return 2;
    if (!strcmp(argv[3], "spring")) state.profile = RACE_SPRING;
    else if (!strcmp(argv[3], "damper")) state.profile = RACE_DAMPER;
    else if (!strcmp(argv[3], "kerb")) state.profile = RACE_KERB;
    else if (!strcmp(argv[3], "all")) state.profile = RACE_ALL;
    else if (!strcmp(argv[3], "collision")) state.profile = RACE_COLLISION;
    else return 2;
    parent = (pid_t)pid;
    signal(SIGPIPE, SIG_IGN);
    signal(SIGINT, cancel);
    signal(SIGTERM, cancel);
    signal(SIGHUP, cancel);
    signal(SIGQUIT, cancel);
    signal(SIGTSTP, cancel);
    @autoreleasepool {
        NSString *bundle = [NSRunningApplication runningApplicationWithProcessIdentifier:parent].bundleIdentifier;
        const char *outcome = "focus";
        if (([bundle isEqualToString:@"org.godotengine.godot"] ||
             [bundle isEqualToString:@"com.tribecans.f1.monaco"]) && in_front()) {
            int display = lock_helper(0), force = lock_helper(1);
            outcome = "busy";
            if (display >= 0 && force >= 0 && mach_timebase_info(&timebase) == KERN_SUCCESS)
                outcome = run();
            if (device) CFRelease(device);
            if (display >= 0) close(display);
            if (force >= 0) close(force);
        }
        char line[192];
        int n = snprintf(line, sizeof line, "end %s %u %u %u %u %u %u %u %u %u %u %d %d %u %u\n", outcome,
                         state.peak, state.effects, state.frames,
                         state.starts[0], state.starts[1], state.starts[2], state.starts[3],
                         state.wave_starts, state.game_gaps, state.renewal_gaps,
                         state.frames >= 2 ? state.life_bp : -1,
                         state.frames >= 3 ? state.temp_milli : -1,
                         state.hid.gaps, state.hid.delayed);
        if (n > 0 && n < (int)sizeof line) (void)write(STDOUT_FILENO, line, (size_t)n);
        return strcmp(outcome, "stopped") != 0;
    }
}
