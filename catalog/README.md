# Parts catalogue

A database of standard parts, like a manufacturer's catalogue: rolling
bearings (deep groove ball bearings also closed on both sides), screws, nuts,
washers, pins, screw plugs, grease nipples, sealing rings, retaining rings, shims, parallel keys, lock nuts and lock washers, radial shaft seals,
O-rings and the trapezoidal threads of power screws - with their dimensions, the dimensions of the grooves, keyways,
threads and holes they need, and load ratings where the maker gives them. You
may use it; you do not have to.

## Searching it

`catalog_query(sql)` runs SQL against the database and returns the rows as a
list of dicts (SQLite, read-only, at most 500 rows).

```python
# every standard part by designation: start here
catalog_query("SELECT * FROM part_v WHERE family = 'retaining_ring' AND d_main = 40")
# deep groove ball bearings with a 40 mm bore, smallest first
catalog_query("SELECT designation, d_bore, D_outside, B_width, C_r_kN FROM bearing_v "
              "WHERE type = 'deep_groove_ball' AND d_bore = 40 ORDER BY D_outside")
# the groove a DIN 471 ring for a 40 mm shaft needs
catalog_query("SELECT designation, s_thickness, d2_groove, m_groove, n_min FROM retaining_ring "
              "WHERE standard = 'DIN 471' AND d1_nominal = 40")
# the key and keyway depths for a 45 mm shaft
catalog_query("SELECT * FROM key_size WHERE d_over < 45 AND d_upto >= 45")
# M10 thread and clearance holes
catalog_query("SELECT * FROM thread_v WHERE designation = 'M10'")
catalog_query("SELECT * FROM clearance_hole WHERE d_nominal = 10")
# trapezoidal threads for a 24 mm power screw (preferred pitch first)
catalog_query("SELECT * FROM tr_thread_v WHERE d_nominal = 24 ORDER BY preferred DESC")
```

Units: mm, kN, 1/min, kg. An empty column means the source gives no value.
`status` per row: `verified` (checked against a second source), `unverified`,
`disputed` (see `notes`). `source` holds where each row's values come from.

### Tables and views

| Family | Table / view | Designation (use it in names) |
|---|---|---|
| rolling bearings | `bearing`, `bearing_v` (with its type), `bearing_type` | `32308-B`, `6216`, `NU2212-E-XL-TVP2`, sealed: `6210-C-2HRS`, `6010-2Z` |
| hexagon head screws ISO 4017 / 4014, socket head cap screws ISO 4762 | `screw_size`, `screw_v` (every size and length) | `ISO 4017 - M10x30` |
| hexagon nuts ISO 4032 / 4035 | `nut` | `ISO 4032 - M10` |
| plain washers ISO 7089 / 7090 (7092, 7093-1) | `washer` | `ISO 7089 - 10` |
| parallel pins ISO 8734 / ISO 2338 | `pin_size`, `pin_v` | `ISO 8734 - 8x30` |
| screw plugs DIN 910 / DIN 908 | `plug` | `DIN 910 - M16x1.5` |
| grease nipples DIN 71412 (cone type, form A straight) | `grease_nipple` | `DIN 71412 - AM8x1` |
| sealing rings DIN 7603 | `sealing_ring` | `DIN 7603 - A 16x22x1.5` |
| retaining rings DIN 471 / 472 with their grooves | `retaining_ring` | `DIN 471 - 40x1.75` |
| shim and support rings DIN 988 | `shim` | `DIN 988 - PS 40x50x0.5` |
| parallel keys DIN 6885-1 with keyway depths | `key_size`, `key_v` | `DIN 6885 A - 12x8x32` |
| lock nuts KM (DIN 981), lock washers MB (DIN 5406) | `shaft_nut`, `lock_washer` | `KM 8`, `MB 8` |
| radial shaft seals DIN 3760 (form A, AS) | `shaft_seal` | `DIN 3760 - A 40x62x7` |
| O-rings ISO 3601-1, gland dimensions | `o_ring`, `o_ring_groove` | `ISO 3601 - 50x3.53` |
| ISO metric threads, clearance holes ISO 273 | `thread`, `thread_v` (d2, d3, D1, tap drill, stress area), `clearance_hole` | `M10`, `M40x1.5` |
| metric trapezoidal threads ISO 2902 / 2904 (power screws; thread data only, not insertable) | `tr_thread`, `tr_thread_v` (d2, d3, D1, D4, H1, a_c, core area A3; `preferred` = ISO 2903 pitch) | `Tr 24x5` |
| lengths of screws, keys and pins | `length_series` | |

Every table or view in the table above has a column `designation` - the text
`insert_part` takes (except the trapezoidal threads: a power screw and its nut
are modelled by you and carry the thread designation in their names) - so `WHERE designation = 'DIN 910 - M24x1.5'` works
everywhere. Screws, keys and pins have it in their views with the length
(`screw_v`, `key_v`, `pin_v`); `screw_size`, `key_size` and `pin_size` hold
one row per size without the length.

`part_v` lists every part with `designation`, `family`, `standard`, `d_main`
(bore / nominal diameter), `d_outer`, `length_mm`. Every column of every table
is explained in the comments of `schema.sql` next to this file (also readable
with `catalog_query("SELECT sql FROM sqlite_master WHERE name = 'key_size'")`) - read it for
the symbols (d2 = groove diameter of a retaining ring, t1/t2 = keyway depths in
shaft and hub, ...).

### Rolling bearings

- `bearing_type`: one row per type. `axial` = which axial loads it carries
  (`both`, `one` direction, `none`); `length_compensation` = `inside` when the
  bearing itself lets the shaft move axially (N, NU: floating bearings);
  `mounted` = `pair` for types used in pairs (tapered roller, single row
  angular contact); `radial` = 0 for thrust bearings.
- `bearing` columns (catalogue symbol in brackets):

| Column | Meaning |
|---|---|
| `designation`, `maker`, `base`, `type`, `series` | e.g. `32308-B`, `Schaeffler`, `32308`, `tapered_roller`, `323` |
| `d_bore` (d), `D_outside` (D) | bore, outside diameter |
| `B_width` (B), `T_width` (T), `C_width` (C) | width; tapered roller: cone width B, total width T, cup width C; thrust: height T |
| `r_inner_min`, `r_outer_min` | smallest chamfer of the inner / outer ring |
| `d1_inner_rib` (d1), `D1_outer_rib` (D1) | inner ring shoulder/rib outside diameter, outer ring shoulder/rib inside diameter |
| `E_raceway` (E), `F_raceway` (F) | cylindrical roller bearings: outer / inner raceway diameter |
| `da_shaft_min`, `da_shaft_max` (d_a) | shaft shoulder diameter for the inner ring |
| `Da_housing_min`, `Da_housing_max` (D_a) | housing shoulder diameter for the outer ring |
| `db_shaft_min`, `Db_housing_min`, `Ca_min`, `Cb_min` | tapered roller: abutments at the small cone end and the cup back face |
| `ra_max`, `rb_max` | largest fillet radius at the shaft / housing shoulder |
| `a_centre`, `alpha_deg`, `e`, `Y`, `Y0` | pressure centre distance, contact angle, load factors |
| `C_r_kN`, `C_0r_kN`, `C_ur_kN` | dynamic and static load rating, fatigue limit load |
| `n_ref`, `n_lim`, `mass_kg` | reference speed, limiting speed, mass |
| `s_axial` | N, NU: axial displacement the bearing allows inside |
| `seal` | closed on both sides: `2Z` shields, `2RZ` non-contact seals, `2RS` contact seals (Schaeffler suffix 2RSR / 2HRS); empty = open |

Deep groove ball bearings of the series 618, 619, 60, 62 and 63 are listed open
and, where the maker offers them, closed on both sides - each variant its own
row with its own designation, ratings and speeds (a sealed bearing has a lower
limiting speed; its `d1_inner_rib` / `D1_outer_rib` are the printed d2 / D2 at
the seals). `SELECT designation, seal, n_lim FROM bearing WHERE base = '6210'`
lists them.

## Inserting a part

```python
from fab import insert_part
bearing = insert_part("32308-B", "5 Rolling bearing FAG 32308-B", at=(0, -180, 0), axis=(0, 1, 0))
screw = insert_part("ISO 4017 - M10x30", "31 Hex head screw ISO 4017 - M10x30", at=(120, 0, 85), axis=(0, 0, -1))
key = insert_part("DIN 6885 A - 12x8x32", "20 Key DIN 6885 A - 12x8x32", at=(60, 0, 15), axis=(1, 0, 0), up=(0, 0, 1))
```

`insert_part(designation, name, at=(x, y, z), axis=(dx, dy, dz), spin=0,
up=None, rolling_elements=True, threads=True)` builds the part from its
catalogue row, placed as below, and returns it as a build123d `Compound`
labelled `name` - add it to your assembly as it is. Any designation from
`part_v` works.

Bodies: the part itself is named `name`; a threaded part (screw, nut, KM nut,
screw plug, grease nipple) has a second body `<name> (thread)` with its thread turns; a
bearing has `<name> (inner ring)`, `<name> (outer ring)` and `<name> (rolling
elements)`: all balls or rollers joined by a thin cage ring into one body; a
bearing closed on both sides also has two bodies `<name> (seals)`, its shields
or seals. `rolling_elements=False` /
`threads=False` leave those out.

Frame: the part's local +Z points along `axis`; `at` (mm) is the point where
its local origin lies; `spin` turns it about its axis (degrees):

| Part | Local origin (z = 0) and orientation |
|---|---|
| screws, screw plugs, grease nipples | the underside of the head (a plug: its collar face; a nipple: its hexagon's seating face); the shank runs along `axis`, the head lies behind `at` |
| nuts, KM lock nuts | the bearing face (KM: the chamfered locating face); the nut extends along `axis` |
| washers, MB lock washers, sealing rings, shims, retaining rings | one face; the part extends along `axis`. Retaining rings and MB washers have their lugs / inner tab at local +X (use `spin`) |
| retaining rings | modelled installed: a DIN 471 ring's bore lies on the groove diameter d2, a DIN 472 ring's outside on d2 |
| pins | one end; the pin extends along `axis` |
| keys | `axis` = the key's length direction, `at` = the middle of its bottom face at one end; `up` = its height direction (away from the shaft axis) |
| radial shaft seals | the face on the sealing lip's side (the oil side); the seal extends along `axis` to its air side |
| O-rings | the ring's centre; it lies in the plane normal to `axis` |
| most bearings | one side face lies at `at`, the bearing extends along `axis` |
| tapered roller, single row angular contact, NJ/NF bearings | the inner ring's back face lies at `at`; the bearing carries the axial load that pushes the inner ring along `axis` (towards the outer ring); the inner ring lifts off in the other direction |
| thrust bearings | the shaft washer's back face lies at `at` |

Threads are modelled to the ISO 68-1 profile. The mating thread is yours: a
tapped hole or a shaft thread can be modelled thread turns or a plain hole at
the tap drill size (`thread_v.tap_drill`) or at
the nominal diameter. The other dimensions a part needs - groove, keyway,
clearance hole, seal seat - are in its table.
