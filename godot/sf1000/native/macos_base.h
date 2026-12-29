/* Keep the original HID reference across confirmation. A new USB instance,
 * a second wheel, or any other product/mode invalidates the selection. */
static IOHIDDeviceRef find_base(void)
{
    IOHIDManagerRef manager = IOHIDManagerCreate(NULL, kIOHIDOptionsTypeNone);
    if (!manager) return NULL;
    NSDictionary *match = @{@"VendorID": @(0x044f), @"PrimaryUsagePage": @1, @"PrimaryUsage": @4};
    IOHIDManagerSetDeviceMatching(manager, (__bridge CFDictionaryRef)match);
    CFSetRef devices = IOHIDManagerCopyDevices(manager);
    IOHIDDeviceRef selected = NULL;
    if (devices && CFSetGetCount(devices) == 1) {
        const void *value = NULL;
        CFSetGetValues(devices, &value);
        IOHIDDeviceRef d = (IOHIDDeviceRef)value;
        NSDictionary *required = @{
            @"ProductID": @(0xb692), @"Transport": @"USB", @"Product": @"Thrustmaster TS-XW Racer",
            @"MaxOutputReportSize": @64, @"MaxInputReportSize": @64
        };
        int valid = 1;
        for (NSString *key in required) {
            CFTypeRef actual = IOHIDDeviceGetProperty(d, (__bridge CFStringRef)key);
            if (!actual || !CFEqual(actual, (__bridge CFTypeRef)required[key])) valid = 0;
        }
        if (valid) selected = (IOHIDDeviceRef)CFRetain(d);
    }
    if (devices) CFRelease(devices);
    CFRelease(manager);
    return selected;
}
