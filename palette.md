# Core parts palette

The parts to design with when a model isn't limited to one set's inventory. The checker can read
every part's shape and connections, so seating and strength checks mean something. Parts marked
*(unofficial file)* come from Studio's newer, less reviewed files: render them before relying on them.
For anything else, search the index (`./rb index` builds `tools/checker/data/part-index.json`) and
add the part here once it has been used and checked.

Edit freely: `./rb index` checks every row (first column = the LDraw part id to build with).
Columns: size is studs x studs x plates (studs not counted); colours is how many colours LEGO made it in.

## Bricks

The main structure.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 3005 | Brick 1 x 1 | 1 x 1 x 3 | 1 anti-stud, 1 stud | 78 |
| 3004 | Brick 1 x 2 | 2 x 1 x 3 | 2 anti-studs, 2 studs | 73 |
| 3622 | Brick 1 x 3 | 3 x 1 x 3 | 3 anti-studs, 3 studs | 70 |
| 3010 | Brick 1 x 4 | 4 x 1 x 3 | 4 anti-studs, 4 studs | 70 |
| 3009 | Brick 1 x 6 | 6 x 1 x 3 | 6 anti-studs, 6 studs | 66 |
| 3008 | Brick 1 x 8 | 8 x 1 x 3 | 8 anti-studs, 8 studs | 50 |
| 6111 | Brick 1 x 10 | 10 x 1 x 3 | 10 anti-studs, 10 studs | 30 |
| 6112 | Brick 1 x 12 | 12 x 1 x 3 | 12 anti-studs, 12 studs | 25 |
| 3003 | Brick 2 x 2 | 2 x 2 x 3 | 4 anti-studs, 4 studs | 78 |
| 3002 | Brick 2 x 3 | 3 x 2 x 3 | 6 anti-studs, 6 studs | 63 |
| 3001 | Brick 2 x 4 | 4 x 2 x 3 | 8 anti-studs, 8 studs | 77 |
| 2456 | Brick 2 x 6 | 6 x 2 x 3 | 12 anti-studs, 12 studs | 68 |
| 3007 | Brick 2 x 8 | 8 x 2 x 3 | 16 anti-studs, 16 studs | 44 |
| 2357 | Brick 2 x 2 Corner | 2 x 2 x 3 | 3 anti-studs, 3 studs | 51 |
| 14716 | Brick 1 x 1 x 3 | 1 x 1 x 9 | 1 anti-stud, 1 stud | 25 |
| 22886 | Brick 1 x 2 x 3 | 2 x 1 x 9 | 3 anti-studs, 2 studs | 13 |
| 2454 | Brick 1 x 2 x 5 | 2 x 1 x 15 | 2 anti-studs, 2 studs | 47 |
| 30145 | Brick 2 x 2 x 3 | 2 x 2 x 9 | 4 anti-studs, 4 studs | 22 |
| 2356 | Brick 4 x 6 | 6 x 4 x 3 | 24 anti-studs, 24 studs | 14 |

## Plates

Layering, locking bricks together, thin shapes.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 3024 | Plate 1 x 1 | 1 x 1 x 1 | 1 anti-stud, 1 stud | 78 |
| 3023 | Plate 1 x 2 | 2 x 1 x 1 | 2 anti-studs, 2 studs | 84 |
| 3623 | Plate 1 x 3 | 3 x 1 x 1 | 3 anti-studs, 3 studs | 59 |
| 3710 | Plate 1 x 4 | 4 x 1 x 1 | 4 anti-studs, 4 studs | 74 |
| 3666 | Plate 1 x 6 | 6 x 1 x 1 | 6 anti-studs, 6 studs | 58 |
| 3460 | Plate 1 x 8 | 8 x 1 x 1 | 8 anti-studs, 8 studs | 48 |
| 4477 | Plate 1 x 10 | 10 x 1 x 1 | 10 anti-studs, 10 studs | 34 |
| 60479 | Plate 1 x 12 | 12 x 1 x 1 | 12 anti-studs, 12 studs | 19 |
| 3022 | Plate 2 x 2 | 2 x 2 x 1 | 4 anti-studs, 4 studs | 69 |
| 3021 | Plate 2 x 3 | 3 x 2 x 1 | 6 anti-studs, 6 studs | 68 |
| 3020 | Plate 2 x 4 | 4 x 2 x 1 | 8 anti-studs, 8 studs | 75 |
| 3795 | Plate 2 x 6 | 6 x 2 x 1 | 12 anti-studs, 12 studs | 56 |
| 3034 | Plate 2 x 8 | 8 x 2 x 1 | 16 anti-studs, 16 studs | 44 |
| 3832 | Plate 2 x 10 | 10 x 2 x 1 | 20 anti-studs, 20 studs | 32 |
| 2445 | Plate 2 x 12 | 12 x 2 x 1 | 24 anti-studs, 24 studs | 32 |
| 11212 | Plate 3 x 3 | 3 x 3 x 1 | 9 anti-studs, 9 studs | 18 |
| 3031 | Plate 4 x 4 | 4 x 4 x 1 | 16 anti-studs, 16 studs | 39 |
| 3032 | Plate 4 x 6 | 6 x 4 x 1 | 24 anti-studs, 24 studs | 44 |
| 3035 | Plate 4 x 8 | 8 x 4 x 1 | 32 anti-studs, 32 studs | 43 |
| 3958 | Plate 6 x 6 | 6 x 6 x 1 | 36 anti-studs, 36 studs | 45 |
| 3036 | Plate 6 x 8 | 8 x 6 x 1 | 48 anti-studs, 48 studs | 41 |
| 41539 | Plate 8 x 8 | 8 x 8 x 1 | 64 anti-studs, 64 studs | 38 |
| 3030 | Plate 4 x 10 | 10 x 4 x 1 | 40 anti-studs, 40 studs | 35 |
| 2420 | Plate 2 x 2 Corner | 2 x 2 x 1 | 3 anti-studs, 3 studs | 38 |
| 2639 | Plate 4 x 4 Corner | 4 x 4 x 1 | 12 anti-studs, 12 studs | 18 |

## Tiles

Smooth tops and SNOT faces.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 3070b | Tile 1 x 1 | 1 x 1 x 1 | 1 anti-stud | 65 |
| 3069b | Tile 1 x 2 | 2 x 1 x 1 | 2 anti-studs | 74 |
| 63864 | Tile 1 x 3 | 3 x 1 x 1 | 3 anti-studs | 42 |
| 2431 | Tile 1 x 4 | 4 x 1 x 1 | 4 anti-studs | 67 |
| 6636 | Tile 1 x 6 | 6 x 1 x 1 | 6 anti-studs | 50 |
| 4162 | Tile 1 x 8 | 8 x 1 x 1 | 8 anti-studs | 44 |
| 3068b | Tile 2 x 2 | 2 x 2 x 1 | 4 anti-studs | 57 |
| 26603 | Tile 2 x 3 | 3 x 2 x 1 | 6 anti-studs | 29 |
| 87079 | Tile 2 x 4 | 4 x 2 x 1 | 8 anti-studs | 43 |
| 14719 | Tile 2 x 2 Corner | 2 x 2 x 1 | 3 anti-studs | 22 |
| 2412b | Tile, Modified 1 x 2 Grille with Bottom Groove | 2 x 1 x 1 | 2 anti-studs | 47 |
| 35787 | Tile, Modified 2 x 2 Wedge Triangular | 1.85 x 1.85 x 1 | 3 anti-studs | 35 |
| 22385 | Tile, Modified 2 x 3 Pentagonal | 2 x 3 x 1 | 4 anti-studs | 38 |
| 98138 | Tile, Round 1 x 1 | 1 x 1 x 1 | 2 anti-studs | 63 |
| 4150 | Tile, Round 2 x 2 | 2 x 2 x 1 | 4 anti-studs | 34 |
| 24246 | Tile, Round 1 x 1 Half Circle Extended | 1 x 1 x 1 | 1 anti-stud | 44 |
| 27925 | Tile, Round Corner 2 x 2 Macaroni | 2 x 2 x 1 | 2 anti-studs | 43 |
| 27507 | Tile, Round Corner 4 x 4 Macaroni | 4 x 4 x 1 | 5 anti-studs | 39 |
| 25269 | Tile, Round 1 x 1 Quarter *(unofficial file)* | 1 x 1 x 1 | 1 anti-stud | 58 |
| 1748 | Tile, Round 1 x 2 Half *(unofficial file)* | 2 x 1 x 1 | 3 anti-studs | 21 |
| 5091 | Tile, Modified 1 x 2 Wedge Left *(unofficial file)* | 1 x 1.85 x 1 | 1 anti-stud | 22 |
| 5092 | Tile, Modified 1 x 2 Wedge Right *(unofficial file)* | 1 x 1.85 x 1 | 1 anti-stud | 23 |

## Round parts

Curves, columns, details.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 6141 | Plate, Round 1 x 1 | 1 x 1 x 0.38 | 1 anti-stud, 1 stud | 66 |
| 4032a | Plate, Round 2 x 2 with Axle Hole | 2 x 2 x 1 | 4 anti-studs, 4 studs, 1 axle hole | 38 |
| 3062b | Brick, Round 1 x 1 | 1 x 1 x 2.5 | 1 pin hole, 1 stud | 53 |
| 3941 | Brick, Round 2 x 2 with Axle Hole | 2 x 2 x 3 | 4 anti-studs, 4 studs, 1 axle hole | 51 |
| 30357 | Plate, Round Corner 3 x 3 | 3 x 3 x 1 | 8 anti-studs, 8 studs | 38 |
| 30565 | Plate, Round Corner 4 x 4 | 4 x 4 x 1 | 11 anti-studs, 11 studs | 35 |
| 6003 | Plate, Round Corner 6 x 6 | 6 x 6 x 1 | 31 anti-studs, 31 studs | 35 |
| 22888 | Plate, Round Half 4 x 8 | 8 x 4 x 1 | 26 anti-studs, 22 studs | 29 |
| 60474 | Plate, Round 4 x 4 with Hole | 4 x 4 x 1 | 12 anti-studs, 12 studs, 1 pin hole | 26 |
| 85861 | Plate, Round 1 x 1 with Open Stud | 1 x 1 x 0.38 | 1 bar hole, 1 stud | 23 |
| 35480 | Plate, Round 1 x 2 with Open Studs | 2 x 1 x 1 | 2 bar holes, 2 studs | 25 |
| 18674 | Tile, Round 2 x 2 with Open Stud | 2 x 2 x 1 | 4 anti-studs, 1 bar hole, 1 stud | 22 |
| 85080 | Brick, Round Corner 2 x 2 Macaroni with Stud Notch and Reinforced Underside | 2 x 2 x 3 | 2 anti-studs, 2 studs | 37 |
| 48092 | Brick, Round Corner 4 x 4 Macaroni with 3 Studs | 4 x 4 x 3 | 3 anti-studs, 3 studs | 31 |
| 30367c | Brick, Round 2 x 2 Dome Top | 2 x 2 x 3 | 4 anti-studs, 1 axle hole, 1 bar hole, 1 stud | 41 |
| 15395 | Brick, Round 2 x 2 Dome Bottom | 2 x 2 x 3 | 1 anti-stud, 1 stud | 18 |
| 87081 | Brick, Round 4 x 4 with Hole | 4 x 4 x 3 | 12 anti-studs, 12 studs, 1 pin hole | 17 |
| 2577 | Brick, Round Corner 4 x 4 Full Brick | 4 x 4 x 3 | 13 anti-studs, 11 studs | 19 |
| 68568 | Plate, Round Corner 3 x 3 with 2 x 2 Curved Cutout *(unofficial file)* | 3 x 3 x 1 | 4 anti-studs, 4 studs | 25 |

## Jumpers and offset plates

Half-stud offsets and centring.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 3794b | Plate, Modified 1 x 2 with 1 Stud with Groove (Jumper) | 2 x 1 x 1 | 2 anti-studs, 1 bar hole, 1 stud | 22 |
| 15573 | Plate, Modified 1 x 2 with 1 Stud with Groove and Bottom Stud Holder (Jumper) | 2 x 1 x 1 | 3 anti-studs, 1 bar hole, 1 stud | 40 |
| 87580 | Plate, Modified 2 x 2 with Groove and 1 Stud in Center (Jumper) | 2 x 2 x 1 | 4 anti-studs, 1 bar hole, 1 stud | 44 |
| 34103 | Plate, Modified 1 x 3 with 2 Studs (Double Jumper) | 3 x 1 x 1 | 5 anti-studs, 2 bar holes, 2 studs | 28 |
| 41740 | Plate, Modified 1 x 4 with 2 Studs with Groove | 4 x 1 x 1 | 4 anti-studs, 2 studs | 32 |
| 4590 | Plate, Modified 1 x 4 Offset | 3.8 x 1.4 x 1.5 | 4 studs, 2 anti-studs, 2 bar holes | 16 |
| 1745 | Plate, Round 1 x 2 Half with 1 Stud (Jumper) *(unofficial file)* | 2 x 1 x 1 | 2 anti-studs, 1 bar hole, 1 stud | 15 |

## Clips

Hold bars: grips at angles and rotating joints. Check grip by render.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 61252 | Plate, Modified 1 x 1 with Open O Clip (Horizontal Grip) | 1 x 1.7 x 1.86 | 1 anti-stud, 1 clip, 1 stud | 26 |
| 6019 | Plate, Modified 1 x 1 with U Clip (Horizontal Grip) | 1 x 1.7 x 2 | 1 anti-stud, 1 clip, 1 stud | 17 |
| 11476 | Plate, Modified 1 x 2 with Clip on Side (Horizontal Grip) | 2 x 1.7 x 1.86 | 2 anti-studs, 2 studs, 1 bar, 1 clip | 26 |
| 63868 | Plate, Modified 1 x 2 with Clip on End (Horizontal Grip) | 2.7 x 1 x 1.86 | 2 anti-studs, 2 studs, 1 bar, 1 clip | 19 |
| 60470b | Plate, Modified 1 x 2 with 2 Open O Clips (Horizontal Grip) | 2 x 1.7 x 1.86 | 2 anti-studs, 2 studs, 1 bar, 1 clip | 13 |
| 4085c | Plate, Modified 1 x 1 with U Clip Thick (Vertical Grip) | 1 x 1.7 x 1 | 1 anti-stud, 1 clip, 1 stud | 13 |
| 60897 | Plate, Modified 1 x 1 with Open O Clip Thick (Vertical Grip) | 1 x 1.7 x 1 | 1 anti-stud, 1 clip, 1 stud | 21 |
| 60475b | Brick, Modified 1 x 1 with Open O Clip (Vertical Grip) - Hollow Stud | 1 x 1.7 x 3 | 1 bar hole, 1 clip, 1 stud | 15 |
| 95820 | Brick, Modified 1 x 2 with Open O Clip Thick (Vertical Grip) | 2 x 1.7 x 3 | 2 anti-studs, 2 studs, 1 bar, 1 clip | 16 |
| 30237 | Brick, Modified 1 x 2 with Split U Clip Thick (Vertical Grip) | 2 x 1.71 x 3 | 2 anti-studs, 2 studs, 1 bar, 1 clip | 13 |
| 2555 | Tile, Modified 1 x 1 with Clip | 1 x 1 x 2.25 | 1 anti-stud, 1 clip | 26 |
| 15712 | Tile, Modified 1 x 1 with Open O Clip | 1 x 1 x 2.25 | 1 anti-stud, 1 clip | 25 |
| 30350b | Tile, Modified 2 x 3 with 2 Open O Clips | 2 x 3.7 x 1.87 | 6 anti-studs, 2 clips | 25 |

## Bars and bar holders

Go into clips and hollow studs.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 60478 | Plate, Modified 1 x 2 with Bar Handle on End | 2.8 x 1 x 1.5 | 2 anti-studs, 2 bars, 2 studs | 23 |
| 48336 | Plate, Modified 1 x 2 with Bar Handle on Side - Closed Ends | 2 x 1.8 x 1.5 | 2 anti-studs, 2 bars, 2 studs | 21 |
| 2540 | Plate, Modified 1 x 2 with Bar Handle on Side - Free Ends | 2 x 1.8 x 1.5 | 2 anti-studs, 2 bars, 2 studs | 28 |
| 4623 | Plate, Modified 1 x 2 with Bar Arm Up (Horizontal Arm 6mm) | 2 x 1.8 x 3 | 2 anti-studs, 2 bars, 2 studs | 18 |
| 2432 | Tile, Modified 1 x 2 with Bar Handle | 2 x 1 x 4 | 2 anti-studs, 2 bars | 28 |
| 30374 | Bar 4L (Lightsaber Blade / Wand) | 0.4 x 0.4 x 10 | 1 bar | 40 |
| 87994 | Bar 3L (Bar Arrow) | 0.4 x 0.4 x 7.5 | 1 bar | 20 |
| 23443 | Bar Holder with Handle | 0.62 x 0.69 x 4.5 | 1 bar, 1 bar hole | 22 |
| 11090 | Bar Holder with Clip | 0.74 x 0.62 x 4.25 | 1 bar hole, 1 clip | 19 |
| 48729b | Bar 1L with Clip Mechanical Claw - Cut Edges and Hole on Side | 1 x 0.4 x 4.79 | 1 bar, 1 clip | 18 |
| 32828 | Bar 1L with 1 x 1 Round Plate with Hollow Stud | 2 x 1 x 1.25 | 1 anti-stud, 1 bar, 1 bar hole, 1 stud | 17 |

## Studs on side and brackets

Turn building sideways (SNOT).

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 87087 | Brick, Modified 1 x 1 with Stud on Side | 1 x 1 x 3 | 1 anti-stud, 1 bar hole, 1 side stud, 1 stud | 38 |
| 4070 | Brick, Modified 1 x 1 with Headlight | 1 x 1 x 3 | 1 anti-stud, 1 pin hole, 1 side stud, 1 stud | 39 |
| 47905 | Brick, Modified 1 x 1 with Studs on 2 Sides, Opposite | 1 x 1 x 3 | 2 side studs, 1 anti-stud, 1 bar hole, 1 stud | 22 |
| 26604 | Brick, Modified 1 x 1 with Studs on 2 Sides, Adjacent | 1 x 1 x 3 | 2 bar holes, 2 side studs, 1 anti-stud, 1 stud | 11 |
| 4733 | Brick, Modified 1 x 1 with Studs on 4 Sides | 1 x 1 x 3 | 4 side studs, 2 bar holes, 1 pin hole, 1 stud | 20 |
| 11211 | Brick, Modified 1 x 2 with Studs on 1 Side | 2 x 1 x 3 | 2 anti-studs, 2 bar holes, 2 side studs, 2 studs, 1 bar | 29 |
| 30414 | Brick, Modified 1 x 4 with Studs on Side | 4 x 1 x 3 | 4 anti-studs, 4 bar holes, 4 side studs, 4 studs, 3 bars | 28 |
| 32952 | Brick, Modified 1 x 1 x 1 2/3 with Studs on Side | 1 x 1 x 5 | 2 bar holes, 2 side studs, 1 anti-stud, 1 stud | 27 |
| 22885 | Brick, Modified 1 x 2 x 1 2/3 with Studs on Side | 2 x 1 x 5 | 4 bar holes, 4 side studs, 3 anti-studs, 2 studs | 21 |
| 52107 | Brick, Modified 1 x 2 with Studs on 2 Sides | 2 x 1 x 3 | 4 bar holes, 4 side studs, 2 anti-studs, 2 studs, 1 bar | 14 |
| 99206 | Plate, Modified 2 x 2 x 2/3 with 2 Studs on Side - Solid Bottom Tube | 2 x 2 x 2 | 4 anti-studs, 4 studs, 2 bar holes, 2 side studs | 21 |
| 87609 | Plate, Modified 2 x 6 x 2/3 with 4 Studs on Side | 6 x 2 x 2 | 12 anti-studs, 12 studs, 4 bar holes, 4 side studs | 18 |
| 2434 | Brick, Modified 2 x 4 x 2 with Studs on Sides | 4 x 2 x 6 | 24 bar holes, 16 side studs, 8 anti-studs, 8 studs | 13 |
| 36841 | Bracket 1 x 1 - 1 x 1 | 1 x 1.2 x 2.5 | 1 anti-stud, 1 bar hole, 1 side stud, 1 stud | 21 |
| 36840 | Bracket 1 x 1 - 1 x 1 Inverted | 1 x 1.2 x 2.5 | 1 anti-stud, 1 bar hole, 1 side stud, 1 stud | 23 |
| 99781 | Bracket 1 x 2 - 1 x 2 | 2 x 1.2 x 2.5 | 2 anti-studs, 2 bar holes, 2 side studs, 2 studs, 1 bar | 23 |
| 99780 | Bracket 1 x 2 - 1 x 2 Inverted | 2 x 1.2 x 2.5 | 2 anti-studs, 2 bar holes, 2 side studs, 2 studs, 1 bar | 27 |
| 44728 | Bracket 1 x 2 - 2 x 2 | 2 x 1.2 x 5 | 4 bar holes, 4 side studs, 2 anti-studs, 2 studs, 1 bar | 34 |
| 99207 | Bracket 1 x 2 - 2 x 2 Inverted | 2 x 1.2 x 5 | 4 bar holes, 4 side studs, 2 anti-studs, 2 studs, 1 bar | 29 |
| 2436a | Bracket 1 x 2 - 1 x 4 | 4 x 1.2 x 2.5 | 4 bar holes, 4 side studs, 2 anti-studs, 2 studs, 1 bar | 23 |
| 93274 | Bracket 1 x 2 - 2 x 4 | 4 x 1.2 x 5 | 8 bar holes, 8 side studs, 2 anti-studs, 2 studs, 1 bar | 16 |
| 41682 | Bracket 2 x 2 - 1 x 2 Centered | 2 x 2 x 3.5 | 6 anti-studs, 2 side studs, 1 bar | 21 |
| 86876 | Brick, Modified 1 x 2 with Stud on Side with Bottom Stud Holder *(unofficial file)* | 2 x 1 x 3 | 3 anti-studs, 2 studs, 1 bar hole, 1 side stud | 21 |
| 4304 | Plate, Modified 2 x 2 x 2/3 with 2 Studs on Side - Hollow Bottom Tube *(unofficial file)* | 2 x 2 x 2 | 4 anti-studs, 4 studs, 2 bar holes, 2 side studs | 23 |
| 79389 | Bracket 1 x 1 - 1 x 2 *(unofficial file)* | 1 x 1.2 x 5 | 2 bar holes, 2 side studs, 1 anti-stud, 1 stud | 16 |
| 73825 | Bracket 1 x 1 - 1 x 2 Inverted *(unofficial file)* | 1 x 1.2 x 5 | 2 bar holes, 2 side studs, 1 anti-stud, 1 stud | 26 |

## Slopes

Roofs, noses, angled faces.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 54200 | Slope 30 1 x 1 x 2/3 | 1 x 1 x 1.95 | 1 anti-stud | 58 |
| 85984 | Slope 30 1 x 2 x 2/3 | 2 x 1 x 1.95 | 2 anti-studs | 44 |
| 3040b | Slope 45 2 x 1 | 1 x 2 x 3 | 2 anti-studs, 1 stud | 52 |
| 3039 | Slope 45 2 x 2 | 2 x 2 x 3 | 4 anti-studs, 2 studs | 52 |
| 3037 | Slope 45 2 x 4 | 4 x 2 x 3 | 8 anti-studs, 4 studs | 31 |
| 3298 | Slope 33 3 x 2 | 2 x 3 x 3 | 6 anti-studs, 2 studs | 37 |
| 4286 | Slope 33 3 x 1 | 1 x 3 x 3 | 3 anti-studs, 1 stud | 43 |
| 3297 | Slope 33 3 x 4 | 4 x 3 x 3 | 12 anti-studs, 4 studs | 29 |
| 60481 | Slope 65 2 x 1 x 2 | 1 x 2 x 6 | 2 anti-studs, 1 stud | 34 |
| 3678b | Slope 65 2 x 2 x 2 with Bottom Tube | 2 x 2 x 6 | 4 anti-studs, 2 studs | 33 |
| 4460b | Slope 75 2 x 1 x 3 - Hollow Stud | 1 x 2 x 9 | 3 anti-studs, 1 bar hole, 1 stud | 28 |
| 92946 | Slope 45 2 x 1 with 2/3 Cutout | 1 x 2 x 3 | 2 anti-studs, 1 stud | 30 |
| 15571 | Slope 45 2 x 1 Triple with Bottom Stud Holder | 2 x 1 x 3 | 3 anti-studs | 25 |
| 3045 | Slope 45 2 x 2 Double Convex Corner | 2 x 2 x 3 | 4 anti-studs, 1 stud | 29 |
| 3043 | Slope 45 2 x 2 Double | 2 x 2 x 3 | 4 anti-studs | 24 |
| 3675 | Slope 33 3 x 3 Double Convex Corner | 3 x 3 x 3 | 9 anti-studs, 1 stud | 23 |
| 28192 | Slope 45 2 x 1 with Cutout without Stud *(unofficial file)* | 1 x 2 x 3 | 2 anti-studs | 28 |
| 3684b | Slope 75 2 x 2 x 3 Smooth *(unofficial file)* | 2 x 2 x 9 | 4 anti-studs, 2 bar holes, 2 studs | 20 |
| 5404 | Slope 18 2 x 1 x 2/3 *(unofficial file)* | 1 x 2 x 1.97 | 2 anti-studs | 14 |

## Inverted slopes

Undersides and overhangs.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 2449 | Slope, Inverted 75 2 x 1 x 3 | 1 x 2 x 9 | 4 anti-studs, 2 bar holes, 2 studs | 35 |
| 4287a | Slope, Inverted 33 3 x 1 | 1 x 3 x 3 | 3 studs, 1 anti-stud | 29 |
| 3747b | Slope, Inverted 33 3 x 2 with Flat Bottom Pin and Connections between Studs | 2 x 3 x 3 | 6 studs, 2 anti-studs | 20 |
| 3676 | Slope, Inverted 45 2 x 2 Double Convex | 2 x 2 x 3 | 4 studs, 1 anti-stud | 22 |
| 3660 | Slope, Inverted 45 2 x 2 with Flat Bottom Pin | 2 x 2 x 3 | 4 studs, 2 anti-studs | 40 |
| 2341 | Slope, Inverted 45 3 x 1 Double | 1 x 3 x 3 | 3 studs, 1 anti-stud | 17 |
| 3665a | Slope, Inverted 45 2 x 1 *(unofficial file)* | 1 x 2 x 3 | 2 studs, 1 anti-stud, 1 bar hole | 46 |

## Curved slopes

Smooth bodywork.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 11477 | Slope, Curved 2 x 1 x 2/3 | 1 x 2 x 2 | 2 anti-studs | 54 |
| 15068 | Slope, Curved 2 x 2 x 2/3 | 2 x 2 x 2 | 4 anti-studs | 45 |
| 6091 | Slope, Curved 2 x 1 x 1 1/3 with Recessed Stud | 1 x 2 x 4 | 2 anti-studs, 1 stud | 45 |
| 61678 | Slope, Curved 4 x 1 | 1 x 4 x 3 | 5 anti-studs | 39 |
| 50950 | Slope, Curved 3 x 1 | 1 x 3 x 3 | 3 anti-studs | 38 |
| 93273 | Slope, Curved 4 x 1 x 2/3 Double | 1 x 4 x 2 | 4 anti-studs | 38 |
| 42022 | Slope, Curved 6 x 1 with 2 Studs | 1 x 6 x 3 | 6 anti-studs, 2 studs | 37 |
| 6191 | Slope, Curved 1 x 4 x 1 1/3 | 4 x 1 x 4 | 4 anti-studs | 35 |
| 37352 | Slope, Curved 1 x 2 with Bottom Stud Holder | 2 x 1 x 3 | 3 anti-studs | 34 |
| 24201 | Slope, Curved, Inverted 2 x 1 x 2/3 | 1 x 2 x 1.99 | 2 studs, 1 anti-stud | 33 |
| 49307 | Slope, Curved 1 x 1 x 2/3 Double | 1 x 1 x 2 | 1 anti-stud | 29 |
| 42023 | Slope, Curved, Inverted 6 x 1 | 1 x 6 x 3 | 6 studs, 2 anti-studs | 29 |
| 88930 | Slope, Curved 2 x 4 x 2/3 with Bottom Tubes | 4 x 2 x 2 | 8 anti-studs | 28 |
| 47456 | Slope, Curved 3 x 2 x 2/3 with 2 Studs, Wing End | 2 x 3.5 x 2 | 6 anti-studs, 2 studs | 29 |
| 30602 | Slope, Curved 2 x 2 Lip | 2 x 2.4 x 3 | 4 anti-studs | 42 |
| 67810 | Slope, Curved 2 x 2 x 1 1/3 Corner Round with Recessed Stud *(unofficial file)* | 2 x 2 x 4 | 3 anti-studs, 1 stud | 20 |
| 1750 | Slope, Curved, Inverted 2 x 2 with 2 Recessed Studs *(unofficial file)* | 2 x 2 x 3 | 4 studs, 2 anti-studs | 16 |
| 42918 | Slope, Curved 8 x 2 *(unofficial file)* | 2 x 8 x 3 | 16 anti-studs | 14 |

## Wedges

Tapered shapes; most come as left/right pairs.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 29119 | Wedge 2 x 1 x 2/3 Right | 1 x 1.85 x 2 | 1 anti-stud | 36 |
| 29120 | Wedge 2 x 1 x 2/3 Left | 1 x 1.85 x 2 | 1 anti-stud | 34 |
| 41747 | Wedge 6 x 2 Right | 2 x 6 x 3 | 8 anti-studs, 2 studs | 35 |
| 41748 | Wedge 6 x 2 Left | 2 x 6 x 3 | 8 anti-studs, 2 studs | 34 |
| 41767 | Wedge 4 x 2 Right | 2 x 4 x 3 | 6 anti-studs, 4 studs | 25 |
| 41768 | Wedge 4 x 2 Left | 2 x 4 x 3 | 6 anti-studs, 4 studs | 24 |
| 43710 | Wedge 4 x 2 Triple Left | 2 x 4 x 3 | 6 anti-studs, 1 stud | 26 |
| 43711 | Wedge 4 x 2 Triple Right | 2 x 4 x 3 | 6 anti-studs, 1 stud | 26 |
| 41764 | Wedge 6 x 2 Inverted Right | 2 x 6 x 3 | 8 studs, 2 anti-studs | 26 |
| 41765 | Wedge 6 x 2 Inverted Left | 2 x 6 x 3 | 8 studs, 2 anti-studs | 26 |
| 47753 | Wedge 4 x 4 Triple Curved No Studs | 4 x 4 x 3 | 8 anti-studs | 25 |
| 64225 | Wedge 4 x 3 Triple Curved No Studs | 4 x 3 x 3 | 10 anti-studs | 29 |
| 45677 | Wedge 4 x 4 x 2/3 Triple Curved | 4 x 4 x 2 | 16 anti-studs, 2 studs | 26 |
| 52031 | Wedge 4 x 6 x 2/3 Triple Curved | 6 x 4 x 2 | 24 anti-studs, 4 studs | 27 |

## Wedge plates

Pointed and cut-corner plates; left/right pairs.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 2419 | Wedge, Plate 3 x 6 Cut Corners | 6 x 3 x 1 | 12 anti-studs, 12 studs | 33 |
| 2450 | Wedge, Plate 3 x 3 Cut Corner | 3 x 3 x 1 | 6 anti-studs, 6 studs | 33 |
| 24307 | Wedge, Plate 2 x 2 Right | 1.93 x 2 x 1 | 2 anti-studs, 2 studs | 30 |
| 24299 | Wedge, Plate 2 x 2 Left | 1.93 x 2 x 1 | 2 anti-studs, 2 studs | 29 |
| 26601 | Wedge, Plate 2 x 2 Cut Corner | 2 x 2 x 1 | 3 anti-studs, 3 studs | 29 |
| 43719 | Wedge, Plate 4 x 4 | 4 x 4 x 1 | 10 anti-studs, 4 studs | 28 |
| 51739 | Wedge, Plate 2 x 4 | 3.85 x 2 x 1 | 6 anti-studs, 4 studs | 23 |
| 48183 | Wedge, Plate 3 x 4 with Stud Notches | 3.9 x 3 x 1 | 8 anti-studs, 4 studs | 25 |
| 6106 | Wedge, Plate 6 x 6 Cut Corner | 6 x 6 x 1 | 26 anti-studs, 26 studs | 27 |
| 30503 | Wedge, Plate 4 x 4 Cut Corner | 4 x 4 x 1 | 10 anti-studs, 10 studs | 22 |
| 54383 | Wedge, Plate 6 x 3 Right | 2.95 x 6 x 1 | 13 anti-studs, 9 studs | 21 |
| 54384 | Wedge, Plate 6 x 3 Left | 2.95 x 6 x 1 | 13 anti-studs, 9 studs | 21 |
| 50304 | Wedge, Plate 8 x 3 Pentagonal Right | 3 x 8 x 1 | 16 anti-studs, 15 studs | 20 |
| 50305 | Wedge, Plate 8 x 3 Pentagonal Left | 3 x 8 x 1 | 16 anti-studs, 15 studs | 20 |
| 41769a | Wedge, Plate 4 x 2 Right *(unofficial file)* | 2 x 4 x 1 | 5 anti-studs, 4 studs | 37 |
| 41770a | Wedge, Plate 4 x 2 Left *(unofficial file)* | 2 x 4 x 1 | 5 anti-studs, 4 studs | 37 |
| 43722a | Wedge, Plate 3 x 2 Right *(unofficial file)* | 2 x 3 x 1 | 6 anti-studs, 3 studs | 36 |
| 43723a | Wedge, Plate 3 x 2 Left *(unofficial file)* | 2 x 3 x 1 | 6 anti-studs, 3 studs | 37 |
| 65426 | Wedge, Plate 4 x 2 Right, Pointed *(unofficial file)* | 1.93 x 3.5 x 1 | 8 anti-studs, 2 studs | 24 |
| 65429 | Wedge, Plate 4 x 2 Left, Pointed *(unofficial file)* | 1.93 x 3.5 x 1 | 8 anti-studs, 2 studs | 23 |

## Arches

Openings, bridges, curved spans.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 3659 | Arch 1 x 4 | 4 x 1 x 3 | 4 studs, 2 anti-studs | 35 |
| 6182 | Arch 1 x 4 x 2 | 4 x 1 x 6 | 4 studs, 2 anti-studs | 30 |
| 6005 | Arch 1 x 3 x 2 Curved Top | 1 x 3 x 6 | 2 anti-studs, 1 stud | 33 |
| 18653 | Arch 1 x 3 x 2 Inverted | 3 x 1 x 6 | 5 anti-studs, 1 stud | 29 |
| 4490 | Arch 1 x 3 | 3 x 1 x 3 | 3 studs, 2 anti-studs | 23 |
| 6183 | Arch 1 x 6 x 2 Curved Top | 6 x 1 x 6 | 4 anti-studs, 2 studs | 24 |
| 92950 | Arch 1 x 6 Raised Arch | 6 x 1 x 3 | 6 studs, 2 anti-studs | 20 |
| 3455 | Arch 1 x 6 | 6 x 1 x 3 | 6 studs, 2 anti-studs | 18 |
| 78666 | Arch 1 x 2 Inverted *(unofficial file)* | 2 x 1 x 3 | 3 anti-studs, 1 stud | 22 |
| 70681 | Arch 1 x 3 Inverted *(unofficial file)* | 1 x 3 x 3 | 4 anti-studs, 1 stud | 26 |

## Hinges and turntables

Joints that turn. Check angles by render.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 3937 | Hinge Brick 1 x 2 Base | 2 x 1 x 2.75 | 2 anti-studs, 1 hinge | 25 |
| 3938 | Hinge Brick 1 x 2 Top Plate | 2 x 1 x 2 | 2 bar holes, 2 studs, 1 hinge | 21 |
| 6134 | Hinge Brick 2 x 2 Top Plate | 2 x 2 x 2 | 4 bar holes, 4 studs, 1 hinge | 20 |
| 2429c01 | Hinge Plate 1 x 4 Swivel (2429 / 2430) | 4 x 1.4 x 1 | 4 anti-studs, 4 studs, 3 bars, 1 bar hole | 26 |
| 3830 | Hinge Brick 1 x 4 Swivel Top | 2.4 x 1.4 x 3 | 2 anti-studs, 2 studs, 1 bar, 1 pin | 26 |
| 3831 | Hinge Brick 1 x 4 Swivel Base | 2.4 x 1.4 x 3 | 2 anti-studs, 2 studs, 1 bar, 1 pin hole | 26 |
| 44301 | Hinge Plate 1 x 2 Locking with 1 Finger on End with Bottom Groove | 2.77 x 1 x 1.67 | 3 anti-studs, 2 studs, 1 bar, 1 hinge | 16 |
| 44302a | Hinge Plate 1 x 2 Locking with 2 Fingers on End | 2.8 x 1 x 1.5 | 2 anti-studs, 2 studs, 1 bar, 1 hinge | 19 |
| 30383 | Hinge Plate 1 x 2 Locking with 1 Finger on Top | 2 x 1 x 2.42 | 2 anti-studs, 1 bar, 1 hinge, 1 stud | 17 |
| 44300 | Hinge Tile 1 x 3 Locking with 1 Finger on Top | 3 x 1 x 2.42 | 3 anti-studs, 2 bars, 1 hinge | 16 |
| 4315 | Hinge Plate 1 x 4 | 4 x 1.4 x 1 | 4 anti-studs, 4 studs, 3 bars, 1 hinge | 15 |
| 30386 | Hinge Brick 1 x 2 Locking with 1 Finger Vertical End and 2 Fingers Vertical End | 3.57 x 1 x 3 | 2 anti-studs, 2 hinges, 2 studs, 1 bar | 16 |
| 30540 | Hinge Brick 1 x 2 Locking with 2 Fingers Horizontal End | 2.8 x 1 x 3 | 2 anti-studs, 2 studs, 1 bar, 1 hinge | 16 |
| 30365 | Hinge Brick 1 x 2 Locking with 2 Fingers Vertical End | 2.8 x 1 x 3 | 2 anti-studs, 2 studs, 1 bar, 1 hinge | 15 |
| 3680 | Turntable 2 x 2 Plate, Base | 2 x 2 x 1 | 4 anti-studs, 1 pin hole | 15 |
| 3679 | Turntable 2 x 2 Plate, Top | 1.75 x 1.75 x 1 | 4 studs, 1 bar | 8 |
| 3403 | Turntable 4 x 4 Square Base | 4 x 4 x 2.5 | 16 anti-studs | 6 |
| 3404 | Turntable 4 x 4 Top | 4 x 4 x 2.25 | 12 studs, 1 pin hole | 6 |

## Technic

Pins, axles and beams for strong joints and moving parts.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 2780 | Technic, Pin with Short Friction Ridges | 2 x 0.8 x 1.95 | 2 pins, 1 bar hole | 3 |
| 6558 | Technic, Pin 3L with Friction Ridges | 3 x 0.8 x 1.95 | 1 bar hole, 1 pin | 4 |
| 4274 | Technic, Pin 1/2 without Friction Ridges | 1 x 0.8 x 2 | 1 bar hole, 1 pin | 4 |
| 3673 | Technic, Pin without Friction Ridges | 2 x 0.8 x 2 | 1 bar hole, 1 pin | 4 |
| 32054 | Technic, Pin 3L with Friction Ridges and Stop Bush | 3 x 0.9 x 2.25 | 1 axle hole, 1 bar hole, 1 pin | 17 |
| 43093 | Technic, Axle 1L with Pin with Friction Ridges | 2 x 0.8 x 2 | 1 axle end | 4 |
| 4519 | Technic, Axle 3L | 3 x 0.6 x 1.5 | 1 axle end | 6 |
| 3705 | Technic, Axle 4L | 4 x 0.6 x 1.5 | 1 axle end | 6 |
| 32073 | Technic, Axle 5L | 5 x 0.6 x 1.5 | 1 axle end | 5 |
| 3706 | Technic, Axle 6L | 6 x 0.6 x 1.5 | 1 axle end | 5 |
| 3707 | Technic, Axle 8L | 8 x 0.6 x 1.5 | 1 axle end | 6 |
| 3713 | Technic Bush | 0.9 x 1 x 2.25 | 1 anti-stud, 1 axle hole | 8 |
| 6536 | Technic, Axle and Pin Connector Perpendicular | 1 x 1 x 4.75 | 1 axle hole, 1 pin hole | 27 |
| 32039 | Technic, Axle Connector with Axle Hole | 1 x 1.95 x 2.25 | 2 axle holes | 26 |
| 59443 | Technic, Axle Connector 2L (Smooth with x Hole + Orientation) | 0.85 x 2 x 2.18 | 2 axle holes | 19 |
| 62462 | Technic, Pin Connector Round 2L with Slot (Pin Joiner Round) | 2 x 0.9 x 2.25 | 1 pin hole | 25 |
| 32184 | Technic, Axle and Pin Connector Perpendicular 3L with Center Pin Hole | 1 x 1 x 7.25 | 2 axle holes, 1 pin hole | 24 |
| 42003 | Technic, Axle and Pin Connector Perpendicular 3L with 2 Pin Holes | 1 x 1 x 7.25 | 2 pin holes, 1 axle hole | 18 |
| 6541 | Technic, Brick 1 x 1 with Hole | 1 x 1 x 3 | 1 anti-stud, 1 bar hole, 1 pin hole, 1 stud | 33 |
| 3700 | Technic, Brick 1 x 2 with Hole | 2 x 1 x 3 | 2 anti-studs, 2 bar holes, 2 studs, 1 pin hole | 39 |
| 32000 | Technic, Brick 1 x 2 with Holes | 2 x 1 x 3 | 2 anti-studs, 2 bar holes, 2 pin holes, 2 studs | 22 |
| 3701 | Technic, Brick 1 x 4 with Holes | 4 x 1 x 3 | 4 anti-studs, 4 bar holes, 4 studs, 3 pin holes | 25 |
| 3894 | Technic, Brick 1 x 6 with Holes | 6 x 1 x 3 | 6 anti-studs, 6 bar holes, 6 studs, 5 pin holes | 16 |
| 3702 | Technic, Brick 1 x 8 with Holes | 8 x 1 x 3 | 8 anti-studs, 8 bar holes, 8 studs, 7 pin holes | 17 |
| 32064b | Technic, Brick 1 x 2 with Axle Hole (x Shape) | 2 x 1 x 3 | 2 anti-studs, 2 bar holes, 2 studs, 1 axle hole | 13 |
| 11458 | Plate, Modified 1 x 2 with Pin Hole on Top | 2 x 1 x 2.88 | 2 anti-studs, 1 bar, 1 pin hole, 1 stud | 24 |
| 32523 | Technic, Liftarm Thick 1 x 3 | 0.9 x 2.9 x 2.5 | 3 pin holes | 36 |
| 32316 | Technic, Liftarm Thick 1 x 5 | 0.9 x 4.9 x 2.5 | 5 pin holes | 34 |
| 32524 | Technic, Liftarm Thick 1 x 7 | 0.9 x 6.9 x 2.5 | 7 pin holes | 36 |
| 40490 | Technic, Liftarm Thick 1 x 9 | 0.9 x 8.9 x 2.5 | 9 pin holes | 24 |
| 32525 | Technic, Liftarm Thick 1 x 11 | 0.9 x 10.9 x 2.5 | 11 pin holes | 27 |
| 32140 | Technic, Liftarm, Modified Bent Thick L-Shape 2 x 4 | 1.9 x 3.9 x 2.5 | 4 pin holes, 1 axle hole | 35 |
| 32526 | Technic, Liftarm, Modified Bent Thick L-Shape 3 x 5 | 2.9 x 4.9 x 2.5 | 7 pin holes | 33 |
| 6632 | Technic, Liftarm Thin 1 x 3 - Axle Holes | 0.9 x 2.9 x 1.25 | 2 axle holes, 1 pin hole | 25 |
| 32449 | Technic, Liftarm Thin 1 x 4 - Axle Holes | 0.9 x 3.9 x 1.25 | 2 axle holes, 2 pin holes | 22 |
| 18654 | Technic, Liftarm Thick 1 x 1 (Spacer) | 0.9 x 0.9 x 2.5 | 1 anti-stud, 1 pin hole | 22 |
| 3738 | Technic, Plate 2 x 8 with 7 Holes | 8 x 2 x 1 | 16 anti-studs, 16 studs, 7 pin holes | 21 |
| 32001 | Technic, Plate 2 x 6 with 5 Holes | 6 x 2 x 1 | 12 anti-studs, 12 studs, 5 pin holes | 16 |
| 2736 | Technic, Axle 1L with Tow Ball | 1.85 x 0.8 x 2 | 1 axle end | 3 |
| 32174 | Technic, Axle Connector 2 x 3 with Ball Joint Socket - Open Sides, Angled Forks with Closed Axle Holes | 2 x 2.95 x 2.5 | 2 axle holes, 1 pin hole, 1 socket | 34 |

## Panels and windows

Thin walls, cockpit sides.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 4865b | Panel 1 x 2 x 1 with Rounded Corners | 2 x 1 x 3 | 2 anti-studs | 34 |
| 15207 | Panel 1 x 4 x 1 | 4 x 1 x 3 | 4 anti-studs | 33 |
| 87552 | Panel 1 x 2 x 2 with Side Supports - Hollow Studs | 2 x 1 x 6 | 2 anti-studs, 2 bar holes, 2 studs | 20 |
| 87544 | Panel 1 x 2 x 3 with Side Supports - Hollow Studs | 2 x 1 x 9 | 2 anti-studs, 2 bar holes, 2 studs | 20 |
| 60581 | Panel 1 x 4 x 3 with Side Supports - Hollow Studs | 4 x 1 x 9 | 4 anti-studs, 4 bar holes, 4 studs | 28 |
| 6231 | Panel 1 x 1 x 1 Corner | 1 x 1 x 3 | 1 anti-stud | 24 |
| 23969 | Panel 1 x 2 x 1 with Rounded Corners and 2 Sides | 2 x 1 x 3 | 2 anti-studs | 16 |
| 62360 | Windscreen 3 x 6 x 1 Curved | 6 x 2.99 x 3 | 6 anti-studs | 25 |
| 2437 | Windscreen 3 x 4 x 1 1/3 with 2 Studs on Top | 4 x 3 x 4 | 4 anti-studs, 2 bar holes, 2 studs | 15 |

## Wheels

Small wheels and their holders.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 4624 | Wheel 8mm D. x 6mm | 1 x 0.8 x 2.5 | 1 bar hole | 12 |
| 3641 | Tire 15mm D. x 6mm Offset Tread Small | 1.8 x 0.8 x 4.5 |  | 1 |
| 4600 | Plate, Modified 2 x 2 with Wheels Holder | 3.4 x 2 x 1.25 | 4 anti-studs, 4 studs, 2 bars | 5 |
| 6157 | Plate, Modified 2 x 2 with Wheels Holder Wide and Hole | 4.4 x 2 x 2 | 4 studs, 2 bars, 1 pin hole | 10 |
| 2926 | Plate, Modified 1 x 4 with Wheels Holder | 5.4 x 1 x 1.25 | 5 bars, 4 anti-studs, 4 bar holes, 4 studs | 6 |

## Special shapes

Cones, dishes, domes, supports.

| part | name | size | connects with | colours |
|---|---|---|---|---|
| 4589 | Cone 1 x 1 | 1 x 1 x 3 | 1 axle hole, 1 stud | 41 |
| 59900 | Cone 1 x 1 with Top Groove | 1 x 1 x 3 | 1 axle hole, 1 stud | 45 |
| 3942c | Cone 2 x 2 x 2 - Open Stud | 2 x 2 x 6 | 4 anti-studs, 1 axle hole, 1 stud | 36 |
| 6233 | Cone 3 x 3 x 2 | 3 x 3 x 6 | 9 anti-studs, 4 studs, 1 axle hole | 19 |
| 3943b | Cone 4 x 4 x 2 with Axle Hole | 3.99 x 3.99 x 6.01 | 12 anti-studs, 4 studs, 1 axle hole | 22 |
| 4740 | Dish 2 x 2 Inverted (Radar) | 2 x 2 x 1 | 1 bar hole, 1 stud | 49 |
| 43898 | Dish 3 x 3 Inverted (Radar) | 3 x 3 x 2 | 1 bar hole, 1 stud | 36 |
| 3960 | Dish 4 x 4 Inverted (Radar) with Solid Stud | 4 x 4 x 2 | 1 axle hole, 1 stud | 43 |
| 3961 | Dish 8 x 8 Inverted (Radar) - Solid Studs | 8 x 8 x 3 | 4 anti-studs, 4 studs, 1 pin hole | 33 |
| 6259 | Cylinder Half 2 x 4 x 4 | 4 x 2 x 12 | 6 anti-studs, 6 bar holes, 6 studs | 28 |
| 86500 | Cylinder Hemisphere 4 x 4 | 4 x 4 x 5 | 4 anti-studs | 16 |
| 24593 | Cylinder Half 2 x 4 x 2 with 1 x 2 Cutout | 4 x 2 x 6 | 4 anti-studs, 4 bar holes, 4 studs | 15 |
| 43888 | Support 1 x 1 x 6 Solid Pillar | 1 x 1 x 18 | 1 anti-stud, 1 stud | 18 |
| 49668 | Plate, Modified 1 x 1 with Tooth Horizontal | 1 x 2 x 1 | 1 anti-stud, 1 stud | 33 |
| 15070 | Plate, Modified 1 x 1 with Tooth Vertical | 1 x 1.4 x 3 | 1 anti-stud, 1 stud | 18 |
| 4081b | Plate, Modified 1 x 1 with Light Attachment - Thick Ring | 1 x 1.9 x 2 | 2 side studs, 1 anti-stud, 1 bar hole, 1 stud | 22 |
| 32028 | Plate, Modified 1 x 2 with Door Rail | 2 x 1.45 x 1 | 2 anti-studs, 2 studs, 1 bar | 31 |

## Common colours

A model usually takes 3-5 of these. LDraw colour code first.

| code | colour |
|---|---|
| 0 | Black |
| 15 | White |
| 71 | Light Bluish Gray |
| 72 | Dark Bluish Gray |
| 4 | Red |
| 320 | Dark Red |
| 1 | Blue |
| 272 | Dark Blue |
| 14 | Yellow |
| 25 | Orange |
| 2 | Green |
| 288 | Dark Green |
| 19 | Tan |
| 28 | Dark Tan |
| 70 | Reddish Brown |
| 47 | Trans-Clear |
| 36 | Trans-Red |
| 46 | Trans-Yellow |
| 43 | Trans-Light Blue |
