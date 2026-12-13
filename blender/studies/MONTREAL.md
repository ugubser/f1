# Circuit Gilles-Villeneuve · June 2024

Start with the [matched views and race clips](reviews/Montreal/index.html). In the [Blender study](output/Montreal/Montreal.blend), frames 1, 25, 49, 73, 97 and 121 show the paddock, Senna corner, Pont des Îles, L’Épingle, the Wall of Champions and Île Notre-Dame. The inspection camera starts at frame 145. The [station list](output/Montreal/reference.csv) links 176 points on the course to the time in the pole video.

## Registration

[Lewis Hamilton’s lap 70](https://api.openf1.org/v1/laps?session_key=9531&driver_number=44&lap_number=70) in the Canadian Grand Prix took 74.856 seconds. The race survey samples this driving line at 4,314 points about a metre apart. The car's path differs from the FIA centreline. The 762-point service road follows his lap 25 stop. The pavement bridges a short reversal in the reported location while the car is stopped. The replay retains the recorded coordinates. Beside the grid a narrow divider limits the optional lateral estimate towards the pit wall.

[George Russell’s 2024 pole lap](https://www.youtube.com/watch?v=fAQe0i2rzKg) starts about 5.22 seconds into the clip. The visual checks follow [car 63 on qualifying lap 19](https://api.openf1.org/v1/laps?session_key=9527&driver_number=63&lap_number=19). Projecting that lap onto the race survey matches camera positions through braking and acceleration. The replay clock uses the selected session.

## What to compare

| Section | Public reference | Reconstructed details |
| --- | --- | --- |
| Starting straight | [FIA event notes, pages 2–3](https://www.fia.com/sites/default/files/decision-document/2024%20Canadian%20Grand%20Prix%20-%20Event%20Notes%20-%20Circuit%20Map%2C%20Pit%20Lane%20Drawing%20and%20Red%20Zones.pdf) and [paddock plans](https://cdnarchitect.s3.ca-central-1.amazonaws.com/2019/04/07122445/NewPaddockF1.pdf) | Start truss, team order, timber roof lattice, glass stair towers, decks and floating hospitality units |
| Senna to T5 | [Visitor map, page 10](https://gpcanada.ca/wp-content/uploads/2024/05/guide-visiteurwebsite.pdf#page=10) and [river chicane from above](https://www.youtube.com/watch?v=qIq2otAEiUI) | Pit exit, yellow and green kerbs, open lawn, dense foliage and small stands |
| T6 to T9 | [Casino exterior](https://commons.wikimedia.org/wiki/File:Casino_de_Montr%C3%A9al.JPG), [second elevation](https://commons.wikimedia.org/wiki/File:Casino_de_Montreal_01.jpg) and [island panorama](https://www.youtube.com/watch?v=7AgMkfwFyFQ&t=666s) | Stepped white pavilion, river embankments, steel and concrete bridge spans and piers |
| T10 and T11 | [Hairpin looking along both straights](https://commons.wikimedia.org/wiki/File:Circuit_Gilles_Villeneuve_Hairpin.jpg) and [island skyline](https://www.youtube.com/watch?v=7AgMkfwFyFQ&t=779s) | Back-to-back terraces, arcing stands, wooded ridge, observation tower and geodesic dome |
| T12 to T14 | [Pole lap, final sector](https://www.youtube.com/watch?v=fAQe0i2rzKg&t=53s) | Brake markers, pit slip road, painted escape lane, covered terrace and double row of Québec panels |

The [Olympic Basin](https://www.parcjeandrapeau.com/en/olympic-basin-montreal/) sets the scale of the eastern shore. The [Biosphère history](https://www.parcjeandrapeau.com/en/the-dome-biosphere-history/) and [Jacques Cartier Bridge specifications](https://jacquescartierchamplain.ca/en/structures/jacques-cartier-bridge/about/) supplement the [bridge photograph](https://commons.wikimedia.org/wiki/File:Jacques_Cartier_Bridge_September_2010.jpg).

## Limits and reuse

The [Montréal map subset](maps/README.md#montreal) supplies building outlines, waterways, parks and bridges. It postdates the race. The river edge beyond the islands, ground heights, foliage, structures, wall offsets and seating blocks are approximations. Temporary signs and static garage assignments follow 2024 across the replay seasons. Lighting is fixed and the scene does not simulate changing rain. All models and graphics are built locally. The public photographs and clips are for comparison only.

The [course](montreal.py), [paddock and seating](quebec.py), [Expo landmarks](expo.py) and [bridges](viaduct.py) use the common survey and materials. The [inspection guide](../INSPECTION.md#rebuild-montréal) covers the build. The [geometry report](reviews/Montreal/geometry.json) includes the paved pit forks. The [render report](reviews/Montreal/review.json) covers the cameras and wheel contact.
