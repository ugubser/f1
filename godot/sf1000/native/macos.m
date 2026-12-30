/* Experimental macOS TS-XW adapter. Never seize HID input or switch modes. */
#import <AppKit/AppKit.h>
#include <ForceFeedback/ForceFeedback.h>
#include <ForceFeedback/IOForceFeedbackLib.h>
#include <IOKit/IOKitKeys.h>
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
#include "macos_lock.h"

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
#include "display_test.h"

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

/* The B692 descriptor advertises 0x0A, but the SF1000 receives 0x60.
 * Print the advertised IDs for comparison only. */
static void print_output_ids(DisplayDevice dev)
{
    CFArrayRef elements = IOHIDDeviceCopyMatchingElements(dev, NULL, kIOHIDOptionsTypeNone);
    if (!elements) return;
    uint8_t seen[256] = {0};
    for (CFIndex i = 0; i < CFArrayGetCount(elements); i++) {
        IOHIDElementRef e = (IOHIDElementRef)CFArrayGetValueAtIndex(elements, i);
        if (IOHIDElementGetType(e) != kIOHIDElementTypeOutput) continue;
        uint32_t id = IOHIDElementGetReportID(e);
        if (id < sizeof seen && !seen[id]) {
            printf(", advertised output ID 0x%02X", (unsigned)id);
            seen[id] = 1;
        }
    }
    CFRelease(elements);
}

enum operation { OP_PROBE, OP_PROBE_FORCE, OP_DEMO, OP_LIVE, OP_FORCE };

/* Only FF_OK permits the Apple backend. An unsuccessful API call is
 * different from FFERR_NOINTERFACE. Show the independent registry evidence
 * without opening a device or loading a plug-in. */
static int probe_feedback(io_service_t hid)
{
    if (!hid) {
        puts(", no HID service for the Apple ForceFeedback check.");
        return 0;
    }
    HRESULT result = FFIsForceFeedback(hid);
    if (result == FF_OK) {
        puts(", Apple ForceFeedback interface present.");
        return 1;
    }
    const char *reason = result == FFERR_NOINTERFACE ? "FFERR_NOINTERFACE" :
        result == FFERR_INVALIDPARAM ? "FFERR_INVALIDPARAM" : "unexpected result";
    printf(", Apple ForceFeedback unavailable (%s, 0x%08X)", reason, (unsigned)result);
    CFTypeRef plugins = IORegistryEntryCreateCFProperty(hid, CFSTR(kIOCFPlugInTypesKey),
        kCFAllocatorDefault, 0);
    if (plugins && CFGetTypeID(plugins) == CFDictionaryGetTypeID()) {
        CFStringRef uuid = CFUUIDCreateString(NULL, kIOForceFeedbackLibTypeID);
        if (uuid) {
            int found = 0;
            for (id key in (__bridge NSDictionary *)plugins) {
                if ([key isKindOfClass:[NSString class]] &&
                    [key caseInsensitiveCompare:(__bridge NSString *)uuid] == NSOrderedSame)
                    found = 1;
            }
            printf(", force plug-in %s", found ? "listed" : "not listed");
            CFRelease(uuid);
        }
    }
    if (plugins) CFRelease(plugins);
    puts(".");
    return 0;
}

static int run(DisplayDevice dev, enum operation op)
{
    int output = property(dev, CFSTR(kIOHIDMaxOutputReportSizeKey));
    service = IOHIDDeviceGetService(dev);
    if (op == OP_PROBE || op == OP_PROBE_FORCE || op == OP_FORCE) {
        printf("044F:%04X, maximum output %d bytes",
            property(dev, CFSTR(kIOHIDProductIDKey)), output);
        print_output_ids(dev);
        int ff = probe_feedback(service);
        if (op == OP_FORCE) return ff && feedback();
        if (op == OP_PROBE_FORCE && !ff) {
            fputs("Apple force feedback is unavailable. Use Drive with SF1000 USB.command for the native USB driver.\n", stderr);
            return 0;
        }
    }
    if (output < SF_REPORT_BYTES - 1) {
        fprintf(stderr, "SF1000 output too small (%d bytes).\n", output);
        return 0;
    }
    if (op == OP_PROBE || op == OP_PROBE_FORCE) return 1;
    IOReturn rc = IOHIDDeviceOpen(dev, kIOHIDOptionsTypeNone);
    if (rc != kIOReturnSuccess) {
        fprintf(stderr, "SF1000 shared HID open failed (0x%08x).\n", (unsigned)rc);
        return 0;
    }
    int ok;
    if (op == OP_DEMO) {
        struct sf_sample sample = {0};
        puts("SF1000 display only, 15 seconds. Watch for 3 / 123 and 5 / 205 with rev lights. Ctrl+C stops early.");
        fflush(stdout);
        ok = display_test(dev, 1, sample, 0);
        if (ok && !stopping) puts("macOS accepted the display writes. Check the rim for visible output.");
    } else {
        unsigned counts[4] = {0};
        ok = live(dev, counts);
        printf("Display updates per group: %u %u %u %u\n",
            counts[0], counts[1], counts[2], counts[3]);
    }
    IOHIDDeviceClose(dev, kIOHIDOptionsTypeNone);
    return ok;
}

int main(int argc, char **argv)
{
    enum operation op;
    if (argc == 2 && !strcmp(argv[1], "--probe")) op = OP_PROBE;
    else if (argc == 2 && !strcmp(argv[1], "--probe-force")) op = OP_PROBE_FORCE;
    else if (argc == 2 && !strcmp(argv[1], "--demo")) op = OP_DEMO;
    else if (argc == 2 && !strcmp(argv[1], "--live")) op = OP_LIVE;
    else if (argc == 3 && !strcmp(argv[1], "--force")) {
        char *end;
        long pid = strtol(argv[2], &end, 10);
        if (*end || pid <= 0 || pid != getppid()) return 2;
        owner = (pid_t)pid;
        op = OP_FORCE;
    } else {
        fputs("Use --probe for read-only detection or --demo for the 15-second display test.\n", stderr);
        return 2;
    }
    signal(SIGPIPE, SIG_IGN);
    signal(SIGINT, stop);
    signal(SIGTERM, stop);
    @autoreleasepool {
        /* One lock per role and user, released by the OS on exit. */
        int lock = lock_helper(op == OP_FORCE);
        if (lock < 0) {
            perror("Cannot lock the SF1000 helper. Close other Drive sessions");
            return 1;
        }
        /* USB enumeration can precede the macOS joystick service after
         * B691 disappears. Only the live display waits for HID to appear.
         * No report or mode request is retried. */
        int ok = 0;
        for (unsigned attempt = 0; !stopping; attempt++) {
            IOHIDManagerRef manager = IOHIDManagerCreate(kCFAllocatorDefault, kIOHIDOptionsTypeNone);
            if (!manager) break;
            NSDictionary *match = @{ @kIOHIDVendorIDKey: @(0x044f) };
            IOHIDManagerSetDeviceMatching(manager, (__bridge CFDictionaryRef)match);
            CFSetRef devices = IOHIDManagerCopyDevices(manager);
            struct selection selected = {0};
            if (devices) CFSetApplyFunction(devices, select_device, &selected);
            if (selected.count == 1) ok = run(selected.dev, op);
            if (devices) CFRelease(devices);
            CFRelease(manager);
            if (selected.count || op != OP_LIVE || attempt == 10) {
                if (selected.count != 1) fputs("Expected one TS-XW in B692 or B696 mode.\n", stderr);
                break;
            }
            delay_ms(100);
        }
        close(lock);
        return ok ? 0 : 1;
    }
}
