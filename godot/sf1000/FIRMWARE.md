# Can Drive draw a custom page on the factory SF1000?

*Wi-Fi edition, TS-XW base, December 2026*

The confirmed software interface is telemetry. Drive can supply the values for built-in dashboards and LEDs. I found no public, reproducible way to have the factory rim render custom graphics, install a modified firmware image on it and reliably recover the original system. This is a limit of the available evidence. The factory firmware was left untouched.

## What the evidence covers

- Thrustmaster describes [separate firmware for the base and rim](https://support.thrustmaster.com/en/product/ferrarisf1000addon-en/), [native and UDP telemetry](https://support.thrustmaster.com/en/kb/1899-en/) and [dashboard layouts](https://www.thrustmaster.com/en-gb/products/formula-wheel-add-on-ferrari-sf1000-edition/). Its published Windows SDK test checks the screen and LEDs. Its [recovery procedure](https://support.thrustmaster.com/en/kb/1788-en/) is specifically for an unresponsive wheel.
- Studying the existing protocol lets a new game feed the rim. The [SimHub plug-in](https://github.com/ducng99/SimHub-SF1000-UDP) uses this approach. Even the [USB conversion project](https://github.com/3DSimMod/SF1000-USB-Adapter) uses Wi-Fi to feed the dashboard.
- The [SF1000 Custom Firmware showcase](https://github.com/brusky85/SF1000-Custom-Firmware) describes custom ESP32-S3 hardware with a live track map. Its author has released no source, firmware image or board design for that project. It establishes neither the processor inside the original rim nor compatibility with a stock SF1000.

The key question for [Thrustmaster developer support](https://support.thrustmaster.com/en/product/ferrarisf1000addon-en/) is whether the original Wi-Fi rim on the TS-XW accepts custom LCD pages or bitmap frames through a supported interface. A positive answer would let us pursue the map without replacing firmware.

## What Drive could supply

I measured the [existing minimap](../drive/hud.gd#L619) in the 0.48.0 game pack. Encoding each vertex as two signed 16-bit values with eight fractional bits took 1,464 bytes for Monaco and 2,568 bytes for Monza, excluding headers. In a local round trip, each vertex moved by less than 0.01 pixel at a 272-pixel map span. No map was sent to the wheel.

A programmable page could keep the outline and receive live car positions and timing. To keep it level while turning, calibrate the physical angle from [raw controller input](../drive/controls.gd#L340) before the [game's response curve and steering limits](../drive/bindings.gd#L142). Apply the opposite angle around the display centre. A circular map would avoid clipping. Showing the entire race would also require a way to deliver and display video frames.
