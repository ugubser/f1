//! TS-XW startup for the Mac game and the standalone Terminal shortcut.
//! No firmware updates, driver changes, force effects or automatic retries.
#![forbid(unsafe_code)]

#[cfg(not(any(test, target_os = "macos")))]
fn main() {
    eprintln!("The TS-XW startup helper is for macOS only.");
}

#[cfg(any(test, target_os = "macos"))]
mod gate {
    pub const VENDOR: u16 = 0x044f;
    pub const STARTUP: u16 = 0xb691;
    pub const ACTIVE: [u16; 3] = [0xb692, 0xb693, 0xb696];

    // The local port and ephemeral IOKit entry let us reject a device swap
    // while the prompt is open. Neither identifier leaves this process.
    #[derive(Clone, Copy, PartialEq, Eq, Debug)]
    pub struct Wheel {
        pub vendor: u16,
        pub product: u16,
        pub port: u32,
        pub entry: u64,
    }

    pub fn single(wheels: impl Iterator<Item = Wheel>) -> Result<Option<Wheel>, &'static str> {
        let mut matching = wheels.filter(|d| {
            d.vendor == VENDOR && (d.product == STARTUP || ACTIVE.contains(&d.product))
        });
        let Some(wheel) = matching.next() else {
            return Ok(None);
        };
        if matching.next().is_some() {
            return Err("More than one possible wheel. Connect just the TS-XW.");
        }
        if wheel.port == 0 || wheel.entry == 0 {
            return Err("Cannot verify the wheel's USB connection.");
        }
        Ok(Some(wheel))
    }

    pub fn candidate(wheels: impl Iterator<Item = Wheel>) -> Result<Wheel, &'static str> {
        let wheel = single(wheels)?.ok_or("No TS-XW in startup mode. Run Check Wheel.command.")?;
        if wheel.product != STARTUP {
            return Err("A native or advanced wheel is already visible. Try Drive TS-XW.command.");
        }
        Ok(wheel)
    }

    pub fn confirmed(terminal: bool, answer: &str) -> bool {
        terminal && answer.trim_end_matches(['\r', '\n']) == "WHEEL"
    }

    pub fn active_on_port(before: Wheel, after: Wheel) -> bool {
        before.vendor == VENDOR
            && before.product == STARTUP
            && after.vendor == VENDOR
            && after.port == before.port
            && ACTIVE.contains(&after.product)
    }
}

#[cfg(target_os = "macos")]
mod mac {
    use super::gate::*;
    use nusb::{
        DeviceInfo, MaybeFuture,
        transfer::{ControlOut, ControlType, Recipient},
    };
    use std::{
        io::{self, IsTerminal, Write},
        thread,
        time::Duration,
    };

    fn identify(d: &DeviceInfo) -> Wheel {
        Wheel {
            vendor: d.vendor_id(),
            product: d.product_id(),
            port: d.location_id(),
            entry: d.registry_entry_id(),
        }
    }

    fn devices() -> Result<Vec<DeviceInfo>, &'static str> {
        nusb::list_devices()
            .wait()
            .map(|devices| devices.collect())
            .map_err(|_| "Unable to check USB devices.")
    }

    fn confirm() -> Result<(), &'static str> {
        let terminal = io::stdin().is_terminal() && io::stdout().is_terminal();
        if !terminal || std::env::args_os().len() != 1 {
            return Err("Open Prepare TS-XW.command in Terminal to confirm in person.");
        }
        println!("TS-XW startup mode detected (044f:b691).\n");
        println!("This asks the base once to enter its native wheel mode.");
        println!("The rim may spin rapidly through 1080 degrees during calibration.");
        println!("Secure the base. Keep hands, feet, cables and other people clear.");
        println!("Leave the wheel and pedals untouched until movement has stopped.\n");
        print!("Type WHEEL and press Return to proceed. Anything else cancels. ");
        io::stdout()
            .flush()
            .map_err(|_| "Cannot display confirmation.")?;
        let mut answer = String::new();
        io::stdin()
            .read_line(&mut answer)
            .map_err(|_| "Cannot read confirmation.")?;
        if !confirmed(
            io::stdin().is_terminal() && io::stdout().is_terminal(),
            &answer,
        ) {
            return Err("Cancelled.");
        }
        Ok(())
    }

    pub fn prepare() -> Result<bool, &'static str> {
        let args: Vec<_> = std::env::args_os().skip(1).collect();
        let status = args.len() == 1 && args[0] == "--status";
        let drive = args.len() == 1 && args[0] == "--drive";
        if !args.is_empty() && !drive && !status {
            return Err("Unexpected startup argument.");
        }
        let list = devices()?;
        if drive || status {
            match single(list.iter().map(identify)) {
                Ok(None) => {
                    println!("absent");
                    return Ok(false);
                }
                Err(_) => {
                    println!("ambiguous");
                    return Ok(false);
                }
                Ok(Some(wheel)) if wheel.product != STARTUP => {
                    println!("ready {:04x}", wheel.product);
                    return Ok(true);
                }
                _ if status => {
                    println!("startup");
                    return Ok(true);
                }
                _ => {}
            }
        }
        let before = candidate(list.iter().map(identify))?;
        if drive {
            // Drive answers on its own pipe only for a wheel launch or a
            // local reconnect action. Never resume an unanswered request.
            if io::stdin().is_terminal() || io::stdout().is_terminal() {
                return Err("Use the Drive launcher.");
            }
            println!("startup");
            io::stdout().flush().map_err(|_| "Drive closed.")?;
            let mut answer = String::new();
            io::stdin()
                .read_line(&mut answer)
                .map_err(|_| "Drive closed.")?;
            if answer != "START\n" {
                return Err("Cancelled.");
            }
        } else {
            confirm()?;
        }
        let list = devices()?;
        if candidate(list.iter().map(identify))? != before {
            return Err("USB connection changed during confirmation.");
        }
        let device = list
            .iter()
            .find(|d| identify(d) == before)
            .ok_or("The wheel disappeared.")?
            .open()
            .wait()
            .map_err(
                |_| "Could not open the wheel. Close other wheel apps and check USB access.",
            )?;
        let descriptor = device.device_descriptor();
        if descriptor.vendor_id() != VENDOR || descriptor.product_id() != STARTUP {
            return Err("Unexpected device. Stopping.");
        }

        // Interface vendor request 0x41/83, TS-XW mode 10. The wheel can
        // disconnect before acknowledging. Check the new ID, never resend.
        // https://github.com/her001/tmdrv/blob/master/tmdrv_devices/thrustmaster_tsxw.py
        let request = ControlOut {
            control_type: ControlType::Vendor,
            recipient: Recipient::Interface,
            request: 83,
            value: 10,
            index: 0,
            data: &[],
        };
        let result = device.control_out(request, Duration::from_secs(2)).wait();
        drop(device);
        if !drive {
            println!("Keep clear while the base starts. Waiting for wheel mode…");
        }
        for _ in 0..40 {
            thread::sleep(Duration::from_millis(250));
            let Ok(devices) = devices() else { continue };
            if let Ok(Some(active)) = single(devices.iter().map(identify))
                && active_on_port(before, active)
            {
                if drive {
                    println!("ready {:04x}", active.product);
                } else {
                    println!("Wheel mode detected (044f:{:04x}).", active.product);
                    println!("Wait until movement stops, then open Check Wheel.command.");
                }
                return Ok(true);
            }
        }
        if let Err(e) = result {
            eprintln!("USB request result: {e}");
        }
        if drive {
            println!("timeout");
            return Ok(false);
        }
        println!("Wheel mode was not confirmed. No retry was made.");
        println!("Wait for all movement to stop, then run Check Wheel.command.");
        Ok(false)
    }
}

#[cfg(target_os = "macos")]
fn main() {
    match mac::prepare() {
        Ok(true) => (),
        Ok(false) => std::process::exit(2),
        Err(reason) => {
            eprintln!("{reason} No mode request sent.");
            std::process::exit(1);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::gate::*;

    const BASE: Wheel = Wheel {
        vendor: VENDOR,
        product: STARTUP,
        port: 42,
        entry: 7,
    };

    #[test]
    fn distinguish_idle_active_and_ambiguous() {
        assert_eq!(single([].into_iter()), Ok(None));
        assert_eq!(single([BASE].into_iter()), Ok(Some(BASE)));
        for product in ACTIVE {
            let active = Wheel { product, ..BASE };
            assert_eq!(single([active].into_iter()), Ok(Some(active)));
            assert!(single([active, BASE].into_iter()).is_err());
            assert!(candidate([active].into_iter()).is_err());
        }
    }

    #[test]
    fn only_one_verified_base() {
        assert_eq!(candidate([BASE].into_iter()), Ok(BASE));
        assert!(candidate([].into_iter()).is_err());
        for other in [
            Wheel { vendor: 1, ..BASE },
            Wheel {
                product: 0xb690,
                ..BASE
            },
            Wheel { port: 0, ..BASE },
            Wheel { entry: 0, ..BASE },
        ] {
            assert!(candidate([other].into_iter()).is_err());
        }
        let copilot = Wheel {
            product: 0x0405,
            ..BASE
        };
        assert_eq!(candidate([BASE, copilot].into_iter()), Ok(BASE));
        let swapped = Wheel { entry: 8, ..BASE };
        assert_ne!(candidate([swapped].into_iter()), Ok(BASE));
        assert!(candidate([BASE, swapped].into_iter()).is_err());
    }

    #[test]
    fn no_active_device_is_eligible() {
        for product in ACTIVE {
            let ready = Wheel { product, ..BASE };
            assert!(candidate([ready].into_iter()).is_err());
            assert!(candidate([ready, BASE].into_iter()).is_err());
            assert!(active_on_port(BASE, ready));
            assert!(!active_on_port(BASE, Wheel { port: 77, ..ready }));
            assert!(!active_on_port(BASE, Wheel { vendor: 3, ..ready }));
        }
        assert!(!active_on_port(BASE, BASE));
    }

    #[test]
    fn no_default_or_piped_confirmation() {
        assert!(confirmed(true, "WHEEL\n"));
        assert!(!confirmed(false, "WHEEL\n"));
        for answer in ["", "\n", "yes", "wheel", "WHEEL!", " WHEEL", "WHEEL "] {
            assert!(!confirmed(true, answer));
        }
    }
}
