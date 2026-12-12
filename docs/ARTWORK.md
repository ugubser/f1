# Monza artwork and reference notes

This pilot applies only to the 2024 Italian GP replay (OpenF1 session 9590). It is an original visual reconstruction. No race photographs, maps, game assets, ripped models or commercially sold decal sheets are included.

## Vector sources

The HP, Shell, Ferrari horse, Puma, McLaren, Cisco, Dropbox and Dell paths in `public/marks.js` come from [Simple Icons 16.40.0](https://registry.npmjs.org/simple-icons/-/simple-icons-16.40.0.tgz), from each named SVG under `package/icons`. The collection is distributed under [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md). The original brands retain their respective rights. See the [project disclaimer](https://github.com/simple-icons/simple-icons/blob/develop/DISCLAIMER.md). The paths are recoloured and placed on original panels at runtime. There are no network requests for assets.

## Car references

- [Leclerc at Monza, side view](https://scuderiafans.com/f1-ferrari-has-sf-24-car-found-its-balance-with-aero-updates-introduced-at-monza/) and [front view](https://media.formula1.com/image/upload/c_limit,w_1000,q_auto/v1740000000/trackside-images/2024/F1_Grand_Prix_of_Italy/2169734191.jpg) informed the red wheel covers, black numbers with yellow outlines, pinstripes, white forward-facing wing panels and sponsor placement.
- [McLaren side](https://cdn-2.motorsport.com/images/amp/0rGm9my2/s1000/lando-norris-mclaren-mcl38-3.jpg), [front](https://media.formula1.com/image/upload/c_limit,w_1200,q_auto/v1740000000/trackside-images/2024/F1_Grand_Prix_of_Italy/2169733531.jpg) and [rear](https://cdn.motorsport.com/images/mgl/Y99kAePY/s1000/oscar-piastri-mclaren.jpg) informed the papaya and carbon panels, multicolour covers and wing lettering.
- Other sponsor and tyre lettering is typeset by hand. Chrome wheel colours and badges use simple shapes. The two teams share a chassis approximation. Small supplier stickers, driver-specific helmets, individual aerodynamic packages, reflective mirrors and moving suspension are outside this sample. Sign placement and typography are approximate. No official endorsement is implied.

| Team | Sourced vector marks | Typeset or drawn for the pilot |
| --- | --- | --- |
| Ferrari | HP, Shell, Ferrari horse, Puma | Santander, ZCG, AWS, Ray-Ban, CEVA Logistics, Peroni, Richard Mille, Palantir, HCLSoftware, VGW Play, V-Power |
| McLaren | McLaren, Cisco, Dell, Dropbox | Chrome, OKX, VELO, DP World, DeWalt, Richard Mille, Hilton |
| Both | — | Pirelli and P Zero sidewalls, race numbers and compound rings |

The wheel faces are static. The cockpit lamps are unlit. Use the telemetry HUD for recorded values. One car mesh per team is shared between camera tiles and drivers. Each driver has a separate texture that changes with tyre compound. The renderer uses the detailed car within 90 m of a camera and for its onboard view.

## Circuit references

- [FIA circuit map and pit lane drawing, pages 2–3](https://www.fia.com/sites/default/files/decision-document/2024%20Italian%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zones.pdf) for the separate timing and grid lines, pit side, garage order and pit entry and exit.
- [2024 Monza grandstand map](https://www.monzanet.it/wp-content/uploads/2024/07/GP_F1_2024_LISTINO_PREZZI_6_compressed.pdf) for the relative placement of spectator areas. [F1 grid photograph](https://media.formula1.com/image/upload/c_limit,w_1200,q_auto/fom-website/2025/Miscellaneous/monza-start-2024.jpg) for the timing tower, lighting gantries, advertising bridge and markings.
- All placements use the session's recorded reference lap. Distances, building dimensions, setback, vegetation, sponsor positions, gravel, fencing and spectator detail are illustrative. The 12 m road width and existing racing line remain approximate. The model does not include the entire park, old banking, exact runoff profiles or surveyed topography. Daylight is an art direction choice, independent of weather data.
- Grid marks follow the longitudinal positions of the 20 stationary starters. The pit apron follows the height of the recorded pit trace, with one painted box per team near its observed stops. Offsets and box sizes are estimates. A car may stop short of its box because longitudinal positions remain recorded.

## 2023–2026 car artwork

Historical replays select the constructor and year from the session, then draw the actual car number and tyre compound. The normal season schemes are based on the [2023 launch gallery](https://www.formula1.com/en/latest/article/in-photos-every-2023-f1-car-launch-and-livery-reveal-ahead-of-the-new-season.4uyRCmQdkRKlL0OrmgzzGQ), [2024 field](https://www.autohebdof1.com/news/f1/in-pictures-all-the-liveries-for-the-2024-f1-season.html), [2025 launch gallery](https://www.formula1.com/en/latest/article/in-photos-every-2025-f1-car-livery-after-their-spectacular-f1-75-live.2BZTh37ifdxAASqub3X1HK) and [2026 cars](https://www.autocarindia.com/auto-images/2026-f1-liveries-image-gallery-440079). The 2024 Monza special remains available. Sponsor art, dimensions, sidepod shoulders and the shorter and narrower 2026 body are approximations. One-off promotions, small decals, helmet patterns and exact team aero packages are not reproduced.

Additional paths in marks.js for Adidas, Aston Martin, Atlassian, Audi, Cadillac, Cash App, Ford, Honda, Mastercard, Red Bull, Revolut and Visa use the same Simple Icons release and notices as above. Remaining lettering is typeset. These marks identify the depicted teams and sponsors. No photographs or licensed game models are shipped.
