/* Experimental macOS TS-XW adapter. Never seize HID input or switch modes. */
#import <AppKit/AppKit.h>
#include <ForceFeedback/ForceFeedback.h>
#include <IOKit/hid/IOHIDManager.h>
#include <IOKit/hid/IOHIDKeys.h>
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/file.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>
#include "telemetry.h"
#include "force.h"

typedef IOHIDDeviceRef DisplayDevice;
static volatile sig_atomic_t stopping;
static pid_t owner;
static io_service_t service;
static FFDeviceObjectReference wheel;
static FFEffectObjectReference effects[3];

static void stop(int sig)
{
    (void)sig;
    stopping = 1;
}

static uint64_t clock_ms(void)
{
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (uint64_t)t.tv_sec * 1000 + (uint64_t)t.tv_nsec / 1000000;
}

static void delay_ms(unsigned ms)
{
    usleep(ms * 1000);
}

static int session_id(uint32_t *id)
{
    *id = arc4random();
    return 1;
}

static int pipe_ready(void)
{
    struct stat info;
    int flags = fcntl(STDIN_FILENO, F_GETFL);
    return flags >= 0 && !fstat(STDIN_FILENO, &info) && S_ISFIFO(info.st_mode) &&
        !fcntl(STDIN_FILENO, F_SETFL, flags | O_NONBLOCK);
}

/* A partial read must never overwrite the most recent complete record. */
static int read_latest(uint8_t *out, size_t size)
{
    static uint8_t pending[SF_DRIVE_BYTES];
    static size_t used;
    int ready = 0;
    for (;;) {
        ssize_t n = read(STDIN_FILENO, pending + used, size - used);
        if (n < 0) {
            if (errno == EINTR) continue;
            return errno == EAGAIN ? ready : -2;
        }
        if (!n) return used ? -2 : -1;
        used += (size_t)n;
        if (used == size) {
            memcpy(out, pending, size);
            ready = 1;
            used = 0;
        }
    }
}

static int transmit(DisplayDevice dev, const uint8_t *reports, size_t bytes)
{
    if (!bytes || bytes % SF_REPORT_BYTES) return 0;
    for (size_t i = 0; i < bytes; i += SF_REPORT_BYTES) {
        const uint8_t *r = reports + i;
        if (r[0] != 0x60 || r[1] || r[2] != 0x42 || !r[3] || r[3] > SF_FRAGMENT_BYTES)
            return 0;
        IOReturn rc = IOHIDDeviceSetReport(dev, kIOHIDReportTypeOutput, r[0], r, SF_REPORT_BYTES);
        if (rc != kIOReturnSuccess) {
            fprintf(stderr, "SF1000 report 0x60 rejected (0x%08x).\n", (unsigned)rc);
            return 0;
        }
        delay_ms(8);
    }
    return 1;
}

#include "live.h"

static int foreground(void)
{
    @autoreleasepool {
        return NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier == owner;
    }
}

static void release(void)
{
    for (unsigned i = 0; i < 3; i++) {
        if (effects[i]) {
            FFEffectStop(effects[i]);
            FFDeviceReleaseEffect(wheel, effects[i]);
            effects[i] = NULL;
        }
    }
    if (wheel) FFReleaseDevice(wheel);
    wheel = NULL;
}

static int open_wheel(void)
{
    FFCAPABILITIES caps = {0};
    return FFCreateDevice(service, &wheel) == FF_OK &&
        FFDeviceGetForceFeedbackCapabilities(wheel, &caps) == FF_OK &&
        caps.numFfAxes && caps.ffAxes[0] == FFJOFS_X;
}

static int apply(unsigned index, unsigned strength)
{
    FFCONDITION condition = {0};
    condition.lPositiveCoefficient = condition.lNegativeCoefficient = (LONG)strength;
    condition.dwPositiveSaturation = condition.dwNegativeSaturation = strength;
    DWORD axis = FFJOFS_X;
    LONG direction = 0;
    FFEFFECT effect = {0};
    effect.dwSize = sizeof effect;
    effect.dwFlags = FFEFF_CARTESIAN | FFEFF_OBJECTOFFSETS;
    effect.dwDuration = EFFECT_US;
    effect.dwGain = FF_FFNOMINALMAX;
    effect.dwTriggerButton = FFEB_NOTRIGGER;
    effect.cAxes = 1;
    effect.rgdwAxes = &axis;
    effect.rglDirection = &direction;
    effect.cbTypeSpecificParams = sizeof condition;
    effect.lpvTypeSpecificParams = &condition;
    if (!effects[index]) {
        CFUUIDRef kind = index ? kFFEffectType_Damper_ID : kFFEffectType_Spring_ID;
        if (FFDeviceCreateEffect(wheel, kind, &effect, &effects[index]) != FF_OK) return 0;
    }
    return FFEffectSetParameters(effects[index], &effect,
        FFEP_TYPESPECIFICPARAMS | FFEP_START) == FF_OK;
}

static int quiet(void)
{
    int ok = 1;
    for (unsigned i = 0; i < 3; i++) {
        if (effects[i] && FFEffectStop(effects[i]) != FF_OK) ok = 0;
    }
    return ok;
}

static int stop_bump(void)
{
    return !effects[2] || FFEffectStop(effects[2]) == FF_OK;
}

static int play_bump(unsigned strength, unsigned period_ms)
{
    DWORD axis = FFJOFS_X;
    LONG direction = 1;
    FFPERIODIC wave = {strength, 0, 0, period_ms * 1000u};
    FFEFFECT effect = {0};
    effect.dwSize = sizeof effect;
    effect.dwFlags = FFEFF_CARTESIAN | FFEFF_OBJECTOFFSETS;
    effect.dwDuration = wave.dwPeriod;
    effect.dwGain = FF_FFNOMINALMAX;
    effect.dwTriggerButton = FFEB_NOTRIGGER;
    effect.cAxes = 1;
    effect.rgdwAxes = &axis;
    effect.rglDirection = &direction;
    effect.cbTypeSpecificParams = sizeof wave;
    effect.lpvTypeSpecificParams = &wave;
    if (!effects[2] && FFDeviceCreateEffect(wheel, kFFEffectType_Sine_ID,
        &effect, &effects[2]) != FF_OK) return 0;
    return FFEffectSetParameters(effects[2], &effect,
        FFEP_TYPESPECIFICPARAMS | FFEP_DURATION | FFEP_START) == FF_OK;
}

#include "feedback.h"

static int property(DisplayDevice dev, CFStringRef key)
{
    CFTypeRef value = IOHIDDeviceGetProperty(dev, key);
    int number = 0;
    if (value && CFGetTypeID(value) == CFNumberGetTypeID())
        CFNumberGetValue(value, kCFNumberIntType, &number);
    return number;
}

struct selection { DisplayDevice dev; int count; };

static void select_device(const void *value, void *context)
{
    DisplayDevice dev = (DisplayDevice)value;
    struct selection *match = context;
    int product = property(dev, CFSTR(kIOHIDProductIDKey));
    if ((product != 0xb692 && product != 0xb696) ||
        property(dev, CFSTR(kIOHIDVendorIDKey)) != 0x044f ||
        !(IOHIDDeviceConformsTo(dev, 1, 4) || IOHIDDeviceConformsTo(dev, 1, 5))) return;
    match->dev = dev;
    match->count++;
}

static int run(DisplayDevice dev, int probe, int force)
{
    int output = property(dev, CFSTR(kIOHIDMaxOutputReportSizeKey));
    service = IOHIDDeviceGetService(dev);
    if (probe || force) {
        int ff = service && FFIsForceFeedback(service) == FF_OK;
        printf("044F:%04X, maximum output %d bytes, ForceFeedback interface %s.\n",
            property(dev, CFSTR(kIOHIDProductIDKey)), output, ff ? "present" : "unavailable");
        if (probe) return 1;
        return ff && feedback();
    }
    if (output < 63 || IOHIDDeviceOpen(dev, kIOHIDOptionsTypeNone) != kIOReturnSuccess)
        return 0;
    unsigned counts[4] = {0};
    int ok = live(dev, counts);
    printf("Display updates per group: %u %u %u %u\n",
        counts[0], counts[1], counts[2], counts[3]);
    IOHIDDeviceClose(dev, kIOHIDOptionsTypeNone);
    return ok;
}

int main(int argc, char **argv)
{
    int probe = argc == 2 && !strcmp(argv[1], "--probe");
    int force = argc == 3 && !strcmp(argv[1], "--force");
    if (force) {
        char *end;
        long pid = strtol(argv[2], &end, 10);
        if (*end || pid <= 0 || pid != getppid()) return 2;
        owner = (pid_t)pid;
    } else if (!probe && (argc != 2 || strcmp(argv[1], "--live"))) return 2;
    signal(SIGPIPE, SIG_IGN);
    signal(SIGINT, stop);
    signal(SIGTERM, stop);
    @autoreleasepool {
        /* One lock per role and user, released by the OS on exit. */
        NSString *path = [NSTemporaryDirectory() stringByAppendingPathComponent:
            force ? @"drive-sf1000-force.lock" : @"drive-sf1000-display.lock"];
        int lock = open(path.fileSystemRepresentation, O_CREAT | O_NOFOLLOW | O_RDWR, 0600);
        if (lock < 0 || flock(lock, LOCK_EX | LOCK_NB)) return 1;
        IOHIDManagerRef manager = IOHIDManagerCreate(kCFAllocatorDefault, kIOHIDOptionsTypeNone);
        if (!manager) return 1;
        NSDictionary *match = @{ @kIOHIDVendorIDKey: @(0x044f) };
        IOHIDManagerSetDeviceMatching(manager, (__bridge CFDictionaryRef)match);
        CFSetRef devices = IOHIDManagerCopyDevices(manager);
        struct selection selected = {0};
        if (devices) CFSetApplyFunction(devices, select_device, &selected);
        if (selected.count != 1) fputs("Expected one TS-XW in B692 or B696 mode.\n", stderr);
        int ok = selected.count == 1 && run(selected.dev, probe, force);
        if (devices) CFRelease(devices);
        CFRelease(manager);
        close(lock);
        return ok ? 0 : 1;
    }
}
