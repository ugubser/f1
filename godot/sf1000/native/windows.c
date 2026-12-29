/* Standalone, opt-in SF1000 display test on Windows x64. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <bcrypt.h>
#include <cfgmgr32.h>
#include <hidsdi.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "telemetry.h"

static volatile LONG stopping;

static BOOL WINAPI stop(DWORD event)
{
    if (event != CTRL_C_EVENT && event != CTRL_BREAK_EVENT) return FALSE;
    InterlockedExchange(&stopping, 1);
    return TRUE;
}

static int compatible(HANDLE dev)
{
    HIDD_ATTRIBUTES attr = {0};
    attr.Size = sizeof attr;
    if (!HidD_GetAttributes(dev, &attr) ||
        attr.VendorID != 0x044f || attr.ProductID != 0xb696) return 0;

    PHIDP_PREPARSED_DATA data;
    if (!HidD_GetPreparsedData(dev, &data)) return 0;
    HIDP_CAPS caps;
    HIDP_VALUE_CAPS values[128];
    USHORT count = 128;
    int found = 0;
    if (HidP_GetCaps(data, &caps) == HIDP_STATUS_SUCCESS &&
        caps.UsagePage == 1 && caps.Usage == 4 &&
        caps.OutputReportByteLength == SF_REPORT_BYTES &&
        HidP_GetValueCaps(HidP_Output, values, &count, data) == HIDP_STATUS_SUCCESS) {
        for (USHORT i = 0; i < count; i++)
            if (values[i].ReportID == 0x60) found = 1;
    }
    HidD_FreePreparsedData(data);
    return found;
}

static HANDLE wheel(int write_access)
{
    GUID guid;
    ULONG size;
    HidD_GetHidGuid(&guid);
    if (CM_Get_Device_Interface_List_SizeW(&size, &guid, NULL,
            CM_GET_DEVICE_INTERFACE_LIST_PRESENT) != CR_SUCCESS) return INVALID_HANDLE_VALUE;
    WCHAR *paths = calloc(size, sizeof *paths);
    if (!paths) return INVALID_HANDLE_VALUE;
    HANDLE result = INVALID_HANDLE_VALUE;
    WCHAR *match = NULL;
    if (CM_Get_Device_Interface_ListW(&guid, NULL, paths, size,
            CM_GET_DEVICE_INTERFACE_LIST_PRESENT) != CR_SUCCESS) goto done;
    for (WCHAR *p = paths; *p; p += wcslen(p) + 1) {
        const WCHAR *id = wcschr(p, L'#');
        if (!id || _wcsnicmp(id + 1, L"vid_044f&pid_b696", 17)) continue;
        HANDLE dev = CreateFileW(p, 0, FILE_SHARE_READ | FILE_SHARE_WRITE,
                                 NULL, OPEN_EXISTING, 0, NULL);
        if (dev == INVALID_HANDLE_VALUE) continue;
        int ok = compatible(dev);
        CloseHandle(dev);
        if (!ok) continue;
        if (match) goto done;
        match = p;
    }
    if (match) {
        result = CreateFileW(match, write_access ? GENERIC_WRITE : 0,
                             FILE_SHARE_READ | FILE_SHARE_WRITE, NULL,
                             OPEN_EXISTING, FILE_FLAG_OVERLAPPED, NULL);
        if (result != INVALID_HANDLE_VALUE && !compatible(result)) {
            CloseHandle(result);
            result = INVALID_HANDLE_VALUE;
        }
    }
done:
    free(paths);
    return result;
}

static int transmit(HANDLE dev, const uint8_t *reports, size_t bytes)
{
    if (!bytes || bytes % SF_REPORT_BYTES) return 0;
    for (size_t i = 0; i < bytes; i += SF_REPORT_BYTES) {
        const uint8_t *r = reports + i;
        if (r[0] != 0x60 || r[1] || r[2] != 0x42 || !r[3] || r[3] > SF_FRAGMENT_BYTES)
            return 0;
        OVERLAPPED op = {0};
        DWORD written = 0;
        /* At most one outstanding operation on this private handle. */
        if (!WriteFile(dev, r, SF_REPORT_BYTES, &written, &op)) {
            if (GetLastError() != ERROR_IO_PENDING) return 0;
            if (!GetOverlappedResultEx(dev, &op, &written, 250, FALSE)) {
                CancelIoEx(dev, &op);
                GetOverlappedResult(dev, &op, &written, TRUE);
                return 0;
            }
        }
        if (written != SF_REPORT_BYTES) return 0;
        Sleep(8);
    }
    return 1;
}

static int control(HANDLE dev, enum sf_command cmd, uint32_t id)
{
    uint8_t reports[3 * SF_REPORT_BYTES];
    size_t n = sf_session_reports(reports, sizeof reports, cmd, id);
    return transmit(dev, reports, n);
}

static int number(const char *text, unsigned limit, unsigned *out)
{
    if (!*text || strspn(text, "0123456789") != strlen(text)) return 0;
    unsigned long n = strtoul(text, NULL, 10);
    if (n > limit) return 0;
    *out = n;
    return 1;
}

static int begin_session(HANDLE dev)
{
    uint32_t id;
    if (BCryptGenRandom(NULL, (PUCHAR)&id, sizeof id, BCRYPT_USE_SYSTEM_PREFERRED_RNG))
        return 0;
    int ok = control(dev, SF_HELLO, id);
    Sleep(17);
    if (ok && !stopping) ok = control(dev, SF_HELLO, id);
    Sleep(26);
    if (ok && !stopping) ok = control(dev, SF_ACTIVATE, id);
    Sleep(480);
    return ok;
}

/* Godot owns the write end. Discard superseded frames during setup or
 * stalls, close on EOF and stop displaying stale data after half a second. */
static int live(HANDLE dev)
{
    HANDLE input = GetStdHandle(STD_INPUT_HANDLE);
    if (GetFileType(input) != FILE_TYPE_PIPE) return 0;
    int active = 0, ok = 1;
    ULONGLONG last = 0;
    while (ok && !stopping) {
        DWORD available;
        if (!PeekNamedPipe(input, NULL, 0, NULL, &available, NULL)) {
            ok = GetLastError() == ERROR_BROKEN_PIPE;
            break;
        }
        if (available < SF_DRIVE_BYTES) {
            if (active && GetTickCount64() - last >= 500) {
                ok = control(dev, SF_END, 0);
                active = 0;
            }
            Sleep(4);
            continue;
        }
        uint8_t frame[SF_DRIVE_BYTES], reports[3 * SF_REPORT_BYTES];
        while (available >= sizeof frame) {
            DWORD n;
            if (!ReadFile(input, frame, sizeof frame, &n, NULL) || n != sizeof frame) {
                ok = 0;
                break;
            }
            available -= SF_DRIVE_BYTES;
        }
        if (!ok) break;
        size_t bytes = sf_drive_reports(reports, sizeof reports, frame);
        if (!bytes) {
            ok = 0;
            break;
        }
        last = GetTickCount64();
        if (!active) {
            active = 1;
            ok = begin_session(dev);
            /* Wait for a fresh sample after the startup delay. */
            continue;
        }
        ok = transmit(dev, reports, bytes);
    }
    if (active && !control(dev, SF_END, 0)) ok = 0;
    return ok;
}

static int run(HANDLE dev, int demo, struct sf_sample sample, unsigned lights)
{
    int ok = begin_session(dev);
    /* The Windows driver strips the USB session status from HID input.
     * Timings match the tested base. Write success only confirms delivery. */
    ULONGLONG start = GetTickCount64();
    while (ok && !stopping) {
        unsigned elapsed = (unsigned)(GetTickCount64() - start);
        if (elapsed >= 15000) break;
        if (demo) {
            unsigned phase = elapsed / 100 % 30;
            int high = elapsed / 3000 % 2;
            sample.gear = high ? '5' : '3';
            sample.speed_kmh_x10 = high ? 2050 : 1230;
            sample.rpm = high ? 14200 : 7800;
            sample.rpm_percent_x10 = high ? 975 : 520;
            lights = phase < 15 ? phase + 1 : 30 - phase;
        }
        uint8_t reports[3 * SF_REPORT_BYTES];
        uint16_t mask = (uint16_t)((1u << lights) - 1);
        size_t n = sf_dashboard_reports(reports, sizeof reports, &sample, mask);
        ok = transmit(dev, reports, n);
        Sleep(80);
    }
    return control(dev, SF_END, 0) && ok;
}

int main(int argc, char **argv)
{
    int probe = argc == 2 && !strcmp(argv[1], "--probe");
    int demo = argc == 2 && !strcmp(argv[1], "--demo");
    struct sf_sample sample = {0};
    sample.present = SF_GEAR | SF_SPEED | SF_RPM | SF_RPM_PERCENT;
    unsigned lights = 0;
    int stream = argc == 2 && !strcmp(argv[1], "--live");
    if (!probe && !demo && !stream) {
        if (argc != 7 || strcmp(argv[1], "--show") || strlen(argv[2]) != 1 ||
            !strchr("RN12345678", argv[2][0]) ||
            !number(argv[3], 999, &sample.speed_kmh_x10) ||
            !number(argv[4], 65535, &sample.rpm) ||
            !number(argv[5], 100, &sample.rpm_percent_x10) ||
            !number(argv[6], 15, &lights)) {
            fputs("Use --probe, --demo or --show GEAR KMH RPM RPM_PERCENT LED_COUNT\n"
                  "Display tests run for 15 seconds. Ctrl+C stops early.\n", stderr);
            return 2;
        }
        sample.gear = (uint32_t)argv[2][0];
        sample.speed_kmh_x10 *= 10;
        sample.rpm_percent_x10 *= 10;
    }
    HANDLE lock = CreateMutexW(NULL, FALSE, L"Local\\DriveSF1000Display");
    if (!lock || GetLastError() == ERROR_ALREADY_EXISTS) {
        fputs("Cannot start a second display session.\n", stderr);
        if (lock) CloseHandle(lock);
        return 1;
    }
    HANDLE dev = wheel(!probe);
    int ok = dev != INVALID_HANDLE_VALUE;
    if (!ok) {
        fputs("Expected one available 044F:B696 Advanced Mode wheel with report 0x60.\n", stderr);
    } else {
        puts("Found 044F:B696 with 64-byte display output.");
        if (stream) {
            ok = SetConsoleCtrlHandler(stop, TRUE) && live(dev);
        } else if (!probe) {
            puts("Sending a 15-second SF1000 display test. Press Ctrl+C to stop.");
            ok = SetConsoleCtrlHandler(stop, TRUE) && run(dev, demo, sample, lights);
            if (!ok) fputs("Display session failed. Check the wheel connection.\n", stderr);
        }
        CloseHandle(dev);
    }
    CloseHandle(lock);
    return ok ? 0 : 1;
}
