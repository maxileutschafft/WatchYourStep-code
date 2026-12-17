-- Parts database (SQLite). Built from the CSV files in catalog/data by
-- catalog/build_db.py; never edited directly. Units: mm, kN, 1/min, kg, degrees.

CREATE TABLE source (
    id        TEXT PRIMARY KEY,          -- family prefix + number, e.g. "tr-012"
    url       TEXT NOT NULL,             -- web page or PDF (with #page=N for PDFs)
    title     TEXT,
    publisher TEXT,                      -- maker or standards body
    accessed  TEXT,                      -- YYYY-MM-DD
    note      TEXT
);

CREATE TABLE part_family (
    family      TEXT PRIMARY KEY,        -- rolling_bearing, screw, nut, retaining_ring, key ...
    description TEXT,
    tables      TEXT                     -- tables and views that hold it
);

-- One row per bearing type: what the type can carry, i.e. its degrees of freedom.
CREATE TABLE bearing_type (
    type                TEXT PRIMARY KEY,   -- e.g. tapered_roller, cylindrical_roller_NU
    name_en             TEXT NOT NULL,
    name_de             TEXT NOT NULL,
    rolling_element     TEXT NOT NULL,      -- ball | cylinder | taper | barrel | needle
    radial              INTEGER NOT NULL,   -- 1 = centres the shaft radially, 0 = thrust only
    axial               TEXT NOT NULL CHECK (axial IN ('both', 'one', 'none')),
    length_compensation TEXT NOT NULL CHECK (length_compensation IN ('none', 'inside', 'inside_one_way')),
    separable           INTEGER NOT NULL,   -- rings can be mounted separately
    misalignment        TEXT,               -- what angular misalignment it accepts
    mounted             TEXT NOT NULL CHECK (mounted IN ('single', 'pair')),  -- pair: used in pairs for both directions
    standard            TEXT,               -- dimension standard, e.g. ISO 15, ISO 355
    designation_pattern TEXT NOT NULL,      -- regex on the upper-case designation
    match_order         INTEGER NOT NULL,   -- patterns are tried in this order
    description         TEXT,
    book_ref            TEXT                -- Maschinenelemente (repo book), page
);

-- One row per bearing. Columns a maker does not publish stay NULL.
CREATE TABLE bearing (
    designation  TEXT NOT NULL,      -- maker's full designation, e.g. 32308-B, NU2212-E-XL-TVP2
    maker        TEXT NOT NULL,      -- Schaeffler (FAG/INA), SKF, NSK ...
    base         TEXT NOT NULL,      -- designation without suffixes, e.g. 32308, NU2212
    type         TEXT NOT NULL REFERENCES bearing_type(type),
    series       TEXT NOT NULL,      -- e.g. 62, 323, NU22
    d_bore       REAL NOT NULL,      -- bore (thrust: shaft washer bore)
    D_outside    REAL NOT NULL,      -- outside diameter (thrust: housing washer OD)
    B_width      REAL,               -- ring width (tapered: cone width)
    T_width      REAL,               -- tapered: total width; thrust: height
    C_width      REAL,               -- tapered: cup width
    r_inner_min  REAL,               -- smallest chamfer of the inner ring (r1,2 min)
    r_outer_min  REAL,               -- smallest chamfer of the outer ring (r3,4 min)
    d1_inner_rib REAL,               -- inner ring shoulder/rib outside diameter (thrust: housing washer bore)
    D1_outer_rib REAL,               -- outer ring shoulder/rib inside diameter (thrust: shaft washer OD)
    E_raceway    REAL,               -- raceway diameter over the rollers (N, NJ...: outer raceway)
    F_raceway    REAL,               -- raceway diameter under the rollers (NU...: inner raceway)
    da_shaft_min REAL,               -- abutment: shaft shoulder, smallest diameter
    da_shaft_max REAL,               -- abutment: shaft shoulder, largest diameter
    db_shaft_min REAL,               -- tapered: abutment at the small end of the cone; cylindrical NJ/NUP: d_c min
    Da_housing_min REAL,             -- abutment: housing shoulder, smallest diameter
    Da_housing_max REAL,             -- abutment: housing shoulder, largest diameter
    Db_housing_min REAL,             -- tapered: abutment at the back face of the cup
    Ca_min       REAL,               -- tapered: axial abutment width at the cup front
    Cb_min       REAL,               -- tapered: axial abutment width at the cup back
    ra_max       REAL,               -- largest fillet radius at the shaft abutment
    rb_max       REAL,               -- largest fillet radius at the housing abutment
    a_centre     REAL,               -- distance of the pressure centre from the back face
    alpha_deg    REAL,               -- nominal contact angle
    e            REAL,               -- load ratio limit (tapered, angular contact)
    Y            REAL,               -- axial load factor
    Y0           REAL,               -- static axial load factor
    C_r_kN       REAL,               -- basic dynamic load rating (thrust: C_a)
    C_0r_kN      REAL,               -- basic static load rating (thrust: C_0a)
    C_ur_kN      REAL,               -- fatigue limit load
    n_ref        REAL,               -- reference (thermal) speed, 1/min
    n_lim        REAL,               -- limiting speed, 1/min
    mass_kg      REAL,
    z_elements   INTEGER,            -- number of rolling elements (per row)
    Dw_element   REAL,               -- rolling element diameter (tapered: mean)
    Lw_roller    REAL,               -- roller length
    s_axial      REAL,               -- N/NU/NJ: permissible axial displacement inside the bearing
    seal         TEXT CHECK (seal IS NULL OR seal IN ('2Z', '2RS', '2RZ')),
                                     -- closed on both sides: 2Z shields, 2RZ non-contact seals,
                                     -- 2RS contact seals (Schaeffler 2RSR / 2HRS / 2BRS); empty = open
    sources      TEXT NOT NULL,      -- source ids, ";"-separated
    status       TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT,            -- source id of the independent check
    notes        TEXT,
    PRIMARY KEY (maker, designation)
);

CREATE INDEX bearing_base ON bearing(base);
CREATE INDEX bearing_bore ON bearing(type, d_bore);

CREATE VIEW bearing_v AS
SELECT b.*, t.name_en AS type_name, t.radial, t.axial, t.length_compensation,
       t.separable, t.mounted, t.rolling_element
FROM bearing b JOIN bearing_type t USING (type);

-- ---------------------------------------------------------------------------
-- Further standard parts. Every table ends with the same bookkeeping columns:
-- sources (source ids, ";"-separated), status (unverified | verified |
-- disputed), checked_against (source id of the independent check), notes.
-- Designations are written "<standard> - <size>", e.g. "DIN 471 - 40x1.75".
-- ---------------------------------------------------------------------------

-- Nominal lengths of parts sold in length steps (screws, keys, pins).
CREATE TABLE length_series (
    series   TEXT NOT NULL,           -- screw | key | pin
    l        REAL NOT NULL,           -- nominal length
    sources  TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT,
    PRIMARY KEY (series, l)
);

-- ISO metric threads (ISO 261 sizes). Profile values follow from d and P by
-- ISO 68-1 / ISO 724 (view thread_v).
CREATE TABLE thread (
    designation TEXT PRIMARY KEY,     -- M10 (coarse), M40x1.5 (fine)
    d_nominal   REAL NOT NULL,        -- major diameter d
    P_pitch     REAL NOT NULL,
    coarse      INTEGER NOT NULL,     -- 1 = coarse pitch series
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT
);

CREATE VIEW thread_v AS
SELECT *, round(d_nominal - 0.649519 * P_pitch, 3) AS d2_pitch,      -- pitch (flank) diameter
          round(d_nominal - 1.226869 * P_pitch, 3) AS d3_minor,      -- minor diameter, external thread
          round(d_nominal - 1.082532 * P_pitch, 3) AS D1_minor,      -- minor diameter, internal thread
          round(d_nominal - P_pitch, 2) AS tap_drill,
          round(3.14159265 / 4 * ((2 * d_nominal - 1.876388 * P_pitch) / 2) * ((2 * d_nominal - 1.876388 * P_pitch) / 2), 2)
              AS As_stress_mm2
FROM thread;

-- Metric trapezoidal threads (power screws): the diameter-pitch combinations of
-- ISO 2902 (`preferred` = the pitch ISO 2903 selects). Profile values follow
-- from d and P by ISO 2904 (view tr_thread_v); single start (P_h = P).
CREATE TABLE tr_thread (
    designation TEXT PRIMARY KEY,     -- Tr 24x5
    d_nominal   REAL NOT NULL,        -- nominal (major) diameter d of the screw
    P_pitch     REAL NOT NULL,        -- pitch P
    series      INTEGER,              -- diameter choice 1 / 2 / 3 (ISO 2902)
    preferred   INTEGER NOT NULL,     -- 1 = selected pitch (ISO 2903)
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT
);

-- ISO 2904: clearance a_c by pitch (1.5: 0.15; 2-5: 0.25; 6-12: 0.5; 14-44: 1),
-- H1 = 0.5 P (flank overlap), h3 = H4 = 0.5 P + a_c, d2 = D2 = d - 0.5 P,
-- d3 = d - 2 h3, D1 = d - P, D4 = d + 2 a_c; A3 = core cross-section of the screw.
CREATE VIEW tr_thread_v AS
SELECT *, ac AS a_c,
          round(0.5 * P_pitch, 3) AS H1_overlap,
          round(0.5 * P_pitch + ac, 3) AS h3_depth,
          round(d_nominal - 0.5 * P_pitch, 3) AS d2_pitch,
          round(d_nominal - P_pitch - 2 * ac, 3) AS d3_minor,
          round(d_nominal - P_pitch, 3) AS D1_minor,
          round(d_nominal + 2 * ac, 3) AS D4_major,
          round(3.14159265 / 4 * (d_nominal - P_pitch - 2 * ac) * (d_nominal - P_pitch - 2 * ac), 2) AS A3_core_mm2
FROM (SELECT *, CASE WHEN P_pitch <= 1.5 THEN 0.15 WHEN P_pitch <= 5 THEN 0.25
                     WHEN P_pitch <= 12 THEN 0.5 ELSE 1.0 END AS ac FROM tr_thread);

-- Clearance holes for bolts and screws (ISO 273).
CREATE TABLE clearance_hole (
    designation TEXT,                 -- thread size, e.g. M10 (filled by build_db)
    d_nominal REAL PRIMARY KEY,       -- thread size d
    fine      REAL, medium REAL, coarse REAL,   -- hole diameter d_h per series
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT
);

-- Hexagon head screws ISO 4017 (thread to the head), ISO 4014 (part thread),
-- hexagon socket head cap screws ISO 4762. Lengths: length_series 'screw'.
CREATE TABLE screw_size (
    standard   TEXT NOT NULL CHECK (standard IN ('ISO 4017', 'ISO 4014', 'ISO 4762')),
    thread     TEXT NOT NULL,         -- M10
    d_nominal  REAL NOT NULL,
    P_pitch    REAL NOT NULL,
    k_head     REAL NOT NULL,         -- head height k (nominal)
    s_af       REAL,                  -- hexagon: width across flats s; ISO 4762: hexagon socket size s
    e_corners  REAL,                  -- hexagon: width across corners e min
    dw_min     REAL,                  -- hexagon: bearing face diameter d_w min
    dk_head    REAL,                  -- ISO 4762: head diameter d_k max
    t_socket   REAL,                  -- ISO 4762: socket depth t min
    da_max     REAL,                  -- transition diameter under the head d_a max
    r_min      REAL,                  -- fillet radius under the head r min
    b_short    REAL,                  -- ISO 4014 / 4762: thread length b for l <= 125
    b_mid      REAL,                  -- b for 125 < l <= 200
    b_long     REAL,                  -- b for l > 200
    l_full_thread_max REAL,           -- ISO 4762: lengths up to this are threaded to the head
    l_min      REAL NOT NULL,         -- shortest and longest nominal length of this size
    l_max      REAL NOT NULL,
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT,
    PRIMARY KEY (standard, thread)
);

CREATE VIEW screw_v AS
SELECT s.standard || ' - ' || s.thread || 'x' || printf('%g', l.l) AS designation,
       s.standard, s.thread, s.d_nominal, s.P_pitch, l.l AS l_length,
       CASE WHEN s.standard = 'ISO 4017' THEN l.l
            WHEN s.standard = 'ISO 4762' AND l.l <= coalesce(s.l_full_thread_max, 0) THEN l.l
            WHEN l.l <= 125 THEN s.b_short WHEN l.l <= 200 THEN s.b_mid ELSE s.b_long END AS b_thread,
       s.k_head, s.s_af, s.e_corners, s.dw_min, s.dk_head, s.t_socket, s.da_max, s.r_min, s.status
FROM screw_size s JOIN length_series l ON l.series = 'screw' AND l.l BETWEEN s.l_min AND s.l_max;

-- Hexagon nuts ISO 4032 (style 1), ISO 4035 (thin).
CREATE TABLE nut (
    designation TEXT,                 -- ISO 4032 - M10 (filled by build_db)
    standard   TEXT NOT NULL CHECK (standard IN ('ISO 4032', 'ISO 4035')),
    thread     TEXT NOT NULL,
    d_nominal  REAL NOT NULL, P_pitch REAL NOT NULL,
    s_af       REAL NOT NULL,         -- width across flats
    m_height   REAL NOT NULL,         -- nut height m max
    e_corners  REAL,                  -- e min
    dw_min     REAL,                  -- bearing face diameter
    da_max     REAL,                  -- countersink diameter at the bore
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT,
    PRIMARY KEY (standard, thread)
);

-- Plain washers ISO 7089 (normal), ISO 7090 (chamfered), ISO 7092 (small), ISO 7093-1 (large).
CREATE TABLE washer (
    designation TEXT,                 -- ISO 7089 - 10 (filled by build_db)
    standard   TEXT NOT NULL CHECK (standard IN ('ISO 7089', 'ISO 7090', 'ISO 7092', 'ISO 7093-1')),
    size       REAL NOT NULL,         -- nominal size = thread diameter
    d1_inner   REAL NOT NULL,         -- hole diameter d1 min (nominal)
    d2_outer   REAL NOT NULL,         -- outside diameter d2 max (nominal)
    h_thickness REAL NOT NULL,        -- thickness h (nominal)
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT,
    PRIMARY KEY (standard, size)
);

-- Parallel pins: ISO 8734 (hardened dowel pins), ISO 2338 (m6). Lengths: length_series 'pin'.
CREATE TABLE pin_size (
    standard   TEXT NOT NULL CHECK (standard IN ('ISO 8734', 'ISO 2338')),
    d_nominal  REAL NOT NULL,
    c_chamfer  REAL,                  -- ISO 2338: chamfer c; ISO 8734: chamfer a / c
    r_radius   REAL,                  -- ISO 8734: radius of the domed end
    l_min      REAL NOT NULL, l_max REAL NOT NULL,
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT,
    PRIMARY KEY (standard, d_nominal)
);

CREATE VIEW pin_v AS
SELECT p.standard || ' - ' || printf('%g', p.d_nominal) || 'x' || printf('%g', l.l) AS designation,
       p.standard, p.d_nominal, l.l AS l_length, p.c_chamfer, p.r_radius, p.status
FROM pin_size p JOIN length_series l ON l.series = 'pin' AND l.l BETWEEN p.l_min AND p.l_max;

-- Screw plugs with collar: DIN 910 (hexagon head), DIN 908 (hexagon socket).
CREATE TABLE plug (
    designation TEXT,                 -- DIN 910 - M16x1.5 (filled by build_db)
    standard   TEXT NOT NULL CHECK (standard IN ('DIN 910', 'DIN 908')),
    thread     TEXT NOT NULL,         -- M16x1.5
    d_nominal  REAL NOT NULL, P_pitch REAL NOT NULL,
    d_collar   REAL NOT NULL,         -- collar diameter (d2 / d3 in the standard)
    c_collar   REAL,                  -- collar thickness c
    i_thread   REAL NOT NULL,         -- length of the threaded pin i
    k_head     REAL,                  -- DIN 910: head height k (without collar); DIN 908: total head height
    s_af       REAL,                  -- DIN 910: width across flats; DIN 908: socket size
    e_corners  REAL,
    t_socket   REAL,                  -- DIN 908: socket depth
    l_total    REAL,                  -- overall length, if listed
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT,
    PRIMARY KEY (standard, thread)
);

-- Grease nipples DIN 71412 (cone type), form A (straight). The angled forms B / C were
-- taken out on 2026-10-19: no table legend for their dimensions, never used.
CREATE TABLE grease_nipple (
    designation TEXT,                 -- DIN 71412 - AM8x1 (filled by build_db: standard - form + thread)
    standard   TEXT NOT NULL CHECK (standard = 'DIN 71412'),
    form       TEXT NOT NULL CHECK (form = 'A'),
    thread     TEXT NOT NULL,         -- M6, M8x1, M10x1, R1/8 ...
    d_nominal  REAL NOT NULL,         -- nominal (major) thread diameter
    P_pitch    REAL NOT NULL,
    l_thread   REAL NOT NULL,         -- length of the threaded shank
    s_af       REAL NOT NULL,         -- hexagon width across flats
    l_total    REAL,                  -- overall length L as printed in the DIN 71412 table (thread end to head top)
    d_head     REAL,                  -- head (cone) diameter, where a source gives it
    sources    TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT,
    PRIMARY KEY (standard, form, thread)
);

-- Sealing rings DIN 7603 (form A, flat), for screw plugs.
CREATE TABLE sealing_ring (
    designation TEXT PRIMARY KEY,     -- DIN 7603 - A 16x22x1.5
    standard   TEXT NOT NULL, form TEXT NOT NULL,
    d1_inner   REAL NOT NULL, d2_outer REAL NOT NULL, s_thickness REAL NOT NULL,
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT
);

-- Retaining rings DIN 471 (shafts) and DIN 472 (bores) with their grooves.
CREATE TABLE retaining_ring (
    designation TEXT PRIMARY KEY,     -- DIN 471 - 40x1.75
    standard   TEXT NOT NULL CHECK (standard IN ('DIN 471', 'DIN 472')),
    maker      TEXT NOT NULL,
    d1_nominal REAL NOT NULL,         -- shaft (471) / bore (472) diameter d1
    s_thickness REAL NOT NULL,        -- ring thickness s
    d3_free    REAL,                  -- free (uninstalled) inner (471) / outer (472) diameter d3
    a_lug      REAL,                  -- lug height a max
    b_radial   REAL,                  -- radial width b (approx.)
    d5_hole    REAL,                  -- lug hole diameter d5 min
    d2_groove  REAL NOT NULL,         -- groove diameter d2
    m_groove   REAL NOT NULL,         -- groove width m (H13)
    t_groove   REAL,                  -- groove depth t
    n_min      REAL,                  -- minimum collar width n beyond the groove
    d4_clearance REAL,                -- installed envelope: 471 largest outside, 472 smallest inside diameter d4
    FN_groove_kN REAL,                -- axial load capacity of the groove F_N
    FR_ring_kN REAL,                  -- axial load capacity of the ring F_R (sharp-edged abutment)
    g_chamfer  REAL,                  -- largest chamfer / radius of the abutting part g
    mass_kg_1000 REAL,                -- mass per 1000 pieces
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT
);

-- Shim and support rings DIN 988 (PS: shim ring, S: support ring).
CREATE TABLE shim (
    designation TEXT PRIMARY KEY,     -- DIN 988 - PS 40x50x0.5, DIN 988 - S 40x50
    standard   TEXT NOT NULL, kind TEXT NOT NULL CHECK (kind IN ('PS', 'S')),
    maker      TEXT NOT NULL,
    d1_inner   REAL NOT NULL, d2_outer REAL NOT NULL, s_thickness REAL NOT NULL,
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT
);

-- Parallel keys DIN 6885-1 and their keyways, per key cross-section b x h.
CREATE TABLE key_size (
    b_width    REAL NOT NULL, h_height REAL NOT NULL,
    d_over     REAL NOT NULL,         -- for shaft diameters over ...
    d_upto     REAL NOT NULL,         -- ... up to and including
    t1_shaft   REAL NOT NULL,         -- keyway depth in the shaft t1
    t1_tol     REAL,                  -- upper deviation of t1 (+)
    t2_hub     REAL NOT NULL,         -- keyway depth in the hub t2
    t2_tol     REAL,                  -- upper deviation of t2 (+)
    s_chamfer_min REAL, s_chamfer_max REAL,   -- key edge chamfer s (r1)
    r_keyway_min REAL, r_keyway_max REAL,     -- keyway bottom radius r2
    l_min      REAL NOT NULL, l_max REAL NOT NULL,
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT,
    PRIMARY KEY (b_width, h_height)
);

CREATE VIEW key_v AS
SELECT 'DIN 6885 ' || f.form || ' - ' || printf('%g', k.b_width) || 'x' || printf('%g', k.h_height) || 'x'
           || printf('%g', l.l) AS designation,
       f.form, k.b_width, k.h_height, l.l AS l_length, k.d_over, k.d_upto, k.t1_shaft, k.t1_tol, k.t2_hub,
       k.t2_tol, k.status
FROM key_size k JOIN length_series l ON l.series = 'key' AND l.l BETWEEN k.l_min AND k.l_max
     CROSS JOIN (SELECT 'A' AS form UNION ALL SELECT 'B') f;

-- Lock nuts KM (DIN 981 / ISO 2982-2) and lock washers MB (DIN 5406 / ISO 2982-2).
CREATE TABLE shaft_nut (
    designation TEXT PRIMARY KEY,     -- KM 8
    standard   TEXT NOT NULL, maker TEXT NOT NULL,
    thread     TEXT NOT NULL,         -- M40x1.5
    d_nominal  REAL NOT NULL, P_pitch REAL NOT NULL,
    d1_face    REAL,                  -- outside diameter of the locating face d1
    d2_outside REAL NOT NULL,         -- outside diameter d2
    B_width    REAL NOT NULL,         -- nut width B
    b_slot     REAL,                  -- slot width b
    h_slot     REAL,                  -- slot depth h
    lock_washer TEXT,                 -- matching lock washer, e.g. MB 8
    mass_kg    REAL,
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT
);

CREATE TABLE lock_washer (
    designation TEXT PRIMARY KEY,     -- MB 8
    standard   TEXT NOT NULL, maker TEXT NOT NULL,
    d_bore     REAL NOT NULL,         -- bore d (= thread diameter)
    d1_ring    REAL,                  -- outside diameter of the washer ring d1
    d2_tabs    REAL NOT NULL,         -- outside diameter over the outer tabs d2
    B_thickness REAL NOT NULL,
    b_tab      REAL,                  -- outer tab width b
    f_tab      REAL,                  -- inner tab width f
    M_tab      REAL,                  -- inner tab dimension M (tab edge to the opposite bore edge)
    f1_groove  REAL,                  -- shaft keyway width for the inner tab, if listed
    mass_kg    REAL,
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT
);

-- Radial shaft seals DIN 3760 (form A: one lip, AS: with dust lip).
CREATE TABLE shaft_seal (
    designation TEXT PRIMARY KEY,     -- DIN 3760 - A 40x62x8
    standard   TEXT NOT NULL, form TEXT NOT NULL CHECK (form IN ('A', 'AS')),
    maker      TEXT NOT NULL,
    maker_designation TEXT,           -- e.g. Simmerring BAUM 40x62x8
    d1_shaft   REAL NOT NULL, d2_bore REAL NOT NULL, b_width REAL NOT NULL,
    d3_chamfer_max REAL,              -- shaft lead-in: diameter at the start of the chamfer, max
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT
);

-- O-rings ISO 3601-1 and gland dimensions per cross-section.
CREATE TABLE o_ring (
    designation TEXT PRIMARY KEY,     -- ISO 3601 - 50x3.55
    standard   TEXT NOT NULL, maker TEXT NOT NULL,
    size_code  TEXT,                  -- ISO 3601-1 size code, if listed
    d1_inner   REAL NOT NULL, d2_section REAL NOT NULL,
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT
);

CREATE TABLE o_ring_groove (
    d2_section REAL PRIMARY KEY,
    maker      TEXT NOT NULL,
    radial_static_depth REAL,         -- radial static gland: groove depth t (incl. gap)
    radial_static_width REAL,         -- groove width b
    axial_static_depth REAL,          -- axial (face) static gland: groove depth h
    axial_static_width REAL,          -- groove width b
    squeeze_min_pct REAL, squeeze_max_pct REAL,   -- recommended squeeze range, static
    sources TEXT NOT NULL, status TEXT NOT NULL CHECK (status IN ('unverified', 'verified', 'disputed')),
    checked_against TEXT, notes TEXT
);

-- Every standard part by designation (search here first).
CREATE VIEW part_v AS
SELECT designation, 'rolling_bearing' AS family, type AS standard, d_bore AS d_main, D_outside AS d_outer,
       coalesce(T_width, B_width) AS length_mm, status FROM bearing
UNION ALL SELECT designation, 'screw', standard, d_nominal, NULL, l_length, status FROM screw_v
UNION ALL SELECT designation, 'nut', standard, d_nominal, s_af, m_height, status FROM nut
UNION ALL SELECT designation, 'washer', standard, d1_inner, d2_outer, h_thickness, status FROM washer
UNION ALL SELECT designation, 'pin', standard, d_nominal, NULL, l_length, status FROM pin_v
UNION ALL SELECT designation, 'plug', standard, d_nominal, d_collar, i_thread, status FROM plug
UNION ALL SELECT designation, 'grease_nipple', standard, d_nominal, s_af, l_total, status FROM grease_nipple
UNION ALL SELECT designation, 'sealing_ring', standard, d1_inner, d2_outer, s_thickness, status FROM sealing_ring
UNION ALL SELECT designation, 'retaining_ring', standard, d1_nominal, d2_groove, s_thickness, status FROM retaining_ring
UNION ALL SELECT designation, 'shim', standard, d1_inner, d2_outer, s_thickness, status FROM shim
UNION ALL SELECT designation, 'key', 'DIN 6885', b_width, h_height, l_length, status FROM key_v
UNION ALL SELECT designation, 'shaft_nut', standard, d_nominal, d2_outside, B_width, status FROM shaft_nut
UNION ALL SELECT designation, 'lock_washer', standard, d_bore, d2_tabs, B_thickness, status FROM lock_washer
UNION ALL SELECT designation, 'shaft_seal', standard, d1_shaft, d2_bore, b_width, status FROM shaft_seal
UNION ALL SELECT designation, 'o_ring', standard, d1_inner, d1_inner + 2 * d2_section, d2_section, status FROM o_ring;
