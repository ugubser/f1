/* Optional standalone DirectInput client. No display or force on startup. */
#define WIN32_LEAN_AND_MEAN
#define DIRECTINPUT_VERSION 0x0800
#include <windows.h>
#include <dinput.h>
#include <stdio.h>
#include <share.h>
#include <wchar.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include "windows_pipe.h"
#include "force.h"

static IDirectInput8W *api;
static IDirectInputDevice8W *wheel;
static IDirectInputEffect *effects[3];
static unsigned cycles, peak_bump;

static HWND window;
static DWORD owner;
static int stopping;
static GUID found;
static int matches;
static int saturation;
static int firm, isolated;
static unsigned samples, acquisitions, peak[2], playing[2];
static FILE *trace;

/* Keep live diagnostics off the anonymous pipes. Godot only writes to them. */
static void start_trace(void)
{
    wchar_t path[MAX_PATH];
    DWORD count = GetModuleFileNameW(NULL, path, MAX_PATH);
    if (!count || count >= MAX_PATH || count < 5) return;
    if (_wcsicmp(path + count - 4, L".exe")) return;
    memcpy(path + count - 4, L".log", sizeof L".log");
    trace = _wfsopen(path, L"w", _SH_DENYWR);
}

static BOOL CALLBACK select_wheel(const DIDEVICEINSTANCEW *d, void *unused)
{
    (void)unused;
    if (d->guidProduct.Data1 == 0xb696044f) {
        found = d->guidInstance;
        matches++;
    }
    return DIENUM_CONTINUE;
}

static void release(void)
{
    for (unsigned i = 0; i < 3; i++) {
        if (effects[i]) {
            IDirectInputEffect_Stop(effects[i]);
            IDirectInputEffect_Release(effects[i]);
            effects[i] = NULL;
        }
    }
    if (wheel) {
        if (samples && acquisitions <= 10) {
            fprintf(trace, "Released after %u total updates. Peak spring=%u damper=%u\n",
                samples, peak[0], peak[1]);
            fflush(trace);
        }
        IDirectInputDevice8_Unacquire(wheel);
        IDirectInputDevice8_Release(wheel);
        wheel = NULL;
    }
}

static int checked(const char *operation, HRESULT result)
{
    if (FAILED(result)) fprintf(trace, "%s failed (0x%08lx)\n", operation, (unsigned long)result);
    return SUCCEEDED(result);
}

static DWORD state(void)
{
    DWORD flags = 0;
    if (!checked("GetForceFeedbackState", IDirectInputDevice8_GetForceFeedbackState(wheel, &flags)))
        return 0;
    fprintf(trace, "FFB flags=0x%08lx actuators=%s power=%s user-switch=%s paused=%d stopped=%d\n", flags,
        flags & DIGFFS_ACTUATORSOFF ? "off" : flags & DIGFFS_ACTUATORSON ? "on" : "unknown",
        flags & DIGFFS_POWEROFF ? "off" : flags & DIGFFS_POWERON ? "on" : "unknown",
        flags & DIGFFS_USERFFSWITCHOFF ? "off" : flags & DIGFFS_USERFFSWITCHON ? "on" : "unknown",
        !!(flags & DIGFFS_PAUSED), !!(flags & DIGFFS_STOPPED));
    return flags;
}

static int open_wheel(void)
{
    matches = 0;
    if (!checked("EnumDevices", IDirectInput8_EnumDevices(api, DI8DEVCLASS_GAMECTRL,
        select_wheel, NULL, DIEDFL_ATTACHEDONLY | DIEDFL_FORCEFEEDBACK))) return 0;
    if (matches != 1) {
        fprintf(trace, "Expected one B696 force-feedback device, found %d\n", matches);
        return 0;
    }
    if (!checked("CreateDevice", IDirectInput8_CreateDevice(api, &found, &wheel, NULL)) ||
        !checked("SetDataFormat", IDirectInputDevice8_SetDataFormat(wheel, &c_dfDIJoystick2)) ||
        !checked("SetCooperativeLevel", IDirectInputDevice8_SetCooperativeLevel(wheel, window,
            DISCL_EXCLUSIVE | DISCL_BACKGROUND)) ||
        !checked("Acquire", IDirectInputDevice8_Acquire(wheel))) return 0;
    DIEFFECTINFOW info = {0};
    info.dwSize = sizeof info;
    saturation = SUCCEEDED(IDirectInputDevice8_GetEffectInfo(wheel, &info, &GUID_Spring)) &&
        (info.dwEffType & DIEFT_SATURATION);
    if (++acquisitions > 2) return 1;
    DIPROPDWORD gain = {{sizeof gain, sizeof gain.diph, 0, DIPH_DEVICE}, 0};
    if (checked("Read gain", IDirectInputDevice8_GetProperty(wheel, DIPROP_FFGAIN, &gain.diph)))
        fprintf(trace, "DirectInput gain %lu/10000\n", gain.dwData);
    state();
    fflush(trace);
    return 1;
}

static int condition_effect(unsigned index, unsigned strength, int play)
{
    DICONDITION condition = {0};
    unsigned coefficient = index ? strength : spring_slope(strength, saturation);
    condition.lPositiveCoefficient = condition.lNegativeCoefficient = (LONG)coefficient;
    condition.dwPositiveSaturation = condition.dwNegativeSaturation = strength;
    DWORD axis = DIJOFS_X;
    LONG direction = 0;
    DIEFFECT effect = {0};
    effect.dwSize = sizeof effect;
    effect.dwFlags = DIEFF_CARTESIAN | DIEFF_OBJECTOFFSETS;
    effect.dwDuration = EFFECT_US; /* Also send Stop explicitly on idle. */
    effect.dwGain = DI_FFNOMINALMAX;
    effect.dwTriggerButton = DIEB_NOTRIGGER;
    effect.cAxes = 1;
    effect.rgdwAxes = &axis;
    effect.rglDirection = &direction;
    effect.cbTypeSpecificParams = sizeof condition;
    effect.lpvTypeSpecificParams = &condition;
    if (!effects[index]) {
        const GUID *kind = index ? &GUID_Damper : &GUID_Spring;
        if (!checked(index ? "Create damper" : "Create spring",
            IDirectInputDevice8_CreateEffect(wheel, kind, &effect, &effects[index], NULL))) return 0;
    }
    if (!play) return 1;
    return checked(index ? "Start damper" : "Start spring",
        IDirectInputEffect_SetParameters(effects[index], &effect, DIEP_TYPESPECIFICPARAMS | DIEP_START));
}

static int apply(unsigned index, unsigned strength)
{
    /* In capture mode leave unused slots empty. Never skip a zero update
     * to an already allocated condition. */
    if (isolated && !strength && !effects[index]) return 1;
    if (!index) strength = spring_limit(strength, firm);
    if (!condition_effect(index, strength, 1)) return 0;
    if (strength > peak[index]) peak[index] = strength;
    if (!playing[index]) {
        DWORD flags = 0;
        if (SUCCEEDED(IDirectInputEffect_GetEffectStatus(effects[index], &flags)))
            playing[index] = !!(flags & DIEGES_PLAYING);
    }
    if ((index || isolated) && ++samples == 10) {
        fprintf(trace, "Driver playback spring=%u damper=%u\n", playing[0], playing[1]);
        state();
        fflush(trace);
    }
    return 1;
}

static int quiet(void)
{
    int ok = 1;
    for (unsigned i = 0; i < 3; i++) {
        if (effects[i] && !checked("Stop", IDirectInputEffect_Stop(effects[i]))) ok = 0;
    }
    return ok;
}

static void trace_stop(const char *reason, uint64_t gap)
{
    static unsigned events;
    if (++events <= 60 || events % 100 == 0) {
        fprintf(trace, "Stop %s gap=%llu ms updates=%u cycles=%u\n",
            reason, (unsigned long long)gap, samples, cycles);
        fflush(trace);
    }
}

static int stop_bump(void)
{
    return !effects[2] || checked("Stop sine", IDirectInputEffect_Stop(effects[2]));
}

/* One zero-offset, full-period waveform on the steering axis. A zero
 * magnitude is reserved for the no-playback capability probe. */
static int play_bump(unsigned strength, unsigned period_ms)
{
    DWORD axis = DIJOFS_X;
    LONG direction = 1;
    DIPERIODIC wave = {spring_limit(strength, firm), 0, 0, period_ms * 1000u};
    DIEFFECT effect = {0};
    effect.dwSize = sizeof effect;
    effect.dwFlags = DIEFF_CARTESIAN | DIEFF_OBJECTOFFSETS;
    effect.dwDuration = wave.dwPeriod;
    effect.dwGain = DI_FFNOMINALMAX;
    effect.dwTriggerButton = DIEB_NOTRIGGER;
    effect.cAxes = 1;
    effect.rgdwAxes = &axis;
    effect.rglDirection = &direction;
    effect.cbTypeSpecificParams = sizeof wave;
    effect.lpvTypeSpecificParams = &wave;
    if (!effects[2] && !checked("Create sine", IDirectInputDevice8_CreateEffect(
        wheel, &GUID_Sine, &effect, &effects[2], NULL))) return 0;
    if (!strength) return 1;
    if (!checked("Start sine", IDirectInputEffect_SetParameters(effects[2], &effect,
        DIEP_TYPESPECIFICPARAMS | DIEP_DURATION | DIEP_START))) return 0;
    if (wave.dwMagnitude > peak_bump) peak_bump = wave.dwMagnitude;
    if (++cycles <= 65 || cycles % 100 == 0) {
        DWORD flags = 0;
        HRESULT result = IDirectInputEffect_GetEffectStatus(effects[2], &flags);
        fprintf(trace, "Sine cycle=%u magnitude=%lu period=%u ms playing=%d\n",
            cycles, wave.dwMagnitude, period_ms,
            SUCCEEDED(result) ? !!(flags & DIEGES_PLAYING) : -1);
        fflush(trace);
    }
    return 1;
}

static int foreground(void)
{
    DWORD pid = 0;
    MSG msg;
    while (PeekMessageW(&msg, NULL, 0, 0, PM_REMOVE)) {
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }
    GetWindowThreadProcessId(GetForegroundWindow(), &pid);
    return pid == owner;
}

#define TRACE_STOP trace_stop
#define clock_ms GetTickCount64
#define delay_ms Sleep
#include "feedback.h"

int main(int argc, char **argv)
{
    int probe = argc == 2 && !strcmp(argv[1], "--probe");
    firm = argc == 4 && !strcmp(argv[3], "--firm");
    isolated = argc == 4 && !strcmp(argv[3], "--isolated");
    if (!probe && ((!firm && !isolated && argc != 3) || strcmp(argv[1], "--force") || !pipe_ready() ||
        strspn(argv[2], "0123456789") != strlen(argv[2]))) return 2;
    if (!probe) start_trace();
    if (!trace) trace = stderr;
    if (!probe) {
        fprintf(trace, "Spring profile=%s limit=%u damper limit=%u\n",
            firm ? "firm" : "standard", spring_limit(SPRING_LIMIT, firm), (unsigned)DAMPER_LIMIT);
        fflush(trace);
    }
    owner = probe ? 1 : strtoul(argv[2], NULL, 10);
    HINSTANCE module = GetModuleHandleW(NULL);
    if (!owner || !checked("DirectInput8Create", DirectInput8Create(module, DIRECTINPUT_VERSION,
        &IID_IDirectInput8W, (void **)&api, NULL))) return 1;
    window = CreateWindowW(L"STATIC", L"Drive feedback", WS_POPUP,
        0, 0, 1, 1, NULL, NULL, module, NULL);
    int ok = window && (probe ? open_wheel() : feedback());
    if (probe) {
        if (ok) {
            for (unsigned i = 0; i < 2; i++) {
                DIEFFECTINFOW info = {0};
                info.dwSize = sizeof info;
                if (checked("Effect capabilities", IDirectInputDevice8_GetEffectInfo(wheel, &info,
                    i ? &GUID_Damper : &GUID_Spring)))
                    printf("%s saturation=%d flags=0x%08lx\n", i ? "Damper" : "Spring",
                        !!(info.dwEffType & DIEFT_SATURATION), info.dwEffType);
            }
            ok = condition_effect(0, 0, 0) && condition_effect(1, 0, 0) && play_bump(0, 70);
            if (ok) puts("Created spring, damper and sine with zero strength, without starting playback.");
            Sleep(500);
            IDirectInputDevice8_Poll(wheel);
            state();
        }
        release();
    }
    if (!probe) {
        fprintf(trace, "Acquisitions=%u updates=%u peak spring=%u damper=%u playback=%u/%u\n",
            acquisitions, samples, peak[0], peak[1], playing[0], playing[1]);
        fprintf(trace, "Sine cycles=%u peak magnitude=%u\n", cycles, peak_bump);
        if (trace != stderr) fclose(trace);
    }
    if (window) DestroyWindow(window);
    IDirectInput8_Release(api);
    return ok ? 0 : 1;
}
