"""
Vedic Kundli (birth chart) calculation using Swiss Ephemeris.
Computes sidereal (Lahiri ayanamsa) positions and renders chart data.
"""
import datetime
from zoneinfo import ZoneInfo

import swisseph as swe
from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder

# Lahiri ayanamsa, sidereal longitudes, with speed for retrograde detection
swe.set_sid_mode(swe.SIDM_LAHIRI)
FLAGS = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED

RASHIS = [
    'Mesha', 'Vrishabha', 'Mithuna', 'Karka', 'Simha', 'Kanya',
    'Tula', 'Vrishchika', 'Dhanu', 'Makara', 'Kumbha', 'Meena',
]

NAKSHATRAS = [
    'Ashwini', 'Bharani', 'Krittika', 'Rohini', 'Mrigashira', 'Ardra',
    'Punarvasu', 'Pushya', 'Ashlesha', 'Magha', 'Purva Phalguni',
    'Uttara Phalguni', 'Hasta', 'Chitra', 'Swati', 'Vishakha', 'Anuradha',
    'Jyeshtha', 'Mula', 'Purva Ashadha', 'Uttara Ashadha', 'Shravana',
    'Dhanishta', 'Shatabhisha', 'Purva Bhadrapada', 'Uttara Bhadrapada',
    'Revati',
]

TITHIS = [
    'Pratipada', 'Dwitiya', 'Tritiya', 'Chaturthi', 'Panchami', 'Shashthi',
    'Saptami', 'Ashtami', 'Navami', 'Dashami', 'Ekadashi', 'Dwadashi',
    'Trayodashi', 'Chaturdashi', 'Purnima',
    'Pratipada', 'Dwitiya', 'Tritiya', 'Chaturthi', 'Panchami', 'Shashthi',
    'Saptami', 'Ashtami', 'Navami', 'Dashami', 'Ekadashi', 'Dwadashi',
    'Trayodashi', 'Chaturdashi', 'Amavasya',
]

# (display name, swe planet id, short code)
GRAHAS = [
    ('Sun', swe.SUN, 'Su'),
    ('Moon', swe.MOON, 'Mo'),
    ('Mars', swe.MARS, 'Ma'),
    ('Mercury', swe.MERCURY, 'Me'),
    ('Jupiter', swe.JUPITER, 'Ju'),
    ('Venus', swe.VENUS, 'Ve'),
    ('Saturn', swe.SATURN, 'Sa'),
    ('Rahu', swe.MEAN_NODE, 'Ra'),
]

_geocoder = Nominatim(user_agent='gaurishankar-jyotishkendra/1.0')
_tf = TimezoneFinder()


def geocode_place(place):
    """Return (lat, lon, display_name) for a place string."""
    loc = _geocoder.geocode(place, timeout=15)
    if not loc:
        raise ValueError('Location not found. Please enter a valid city/place name.')
    return loc.latitude, loc.longitude, loc.address


def _ut_hours(dob, tob, tz_name):
    """Convert local date/time to UT decimal hours using the IANA timezone."""
    local_dt = datetime.datetime.combine(dob, tob)
    tz = ZoneInfo(tz_name)
    offset = tz.utcoffset(local_dt) or datetime.timedelta(0)
    ut_dt = local_dt - offset
    return ut_dt.hour + ut_dt.minute / 60 + ut_dt.second / 3600


def _rashi(lon):
    idx = int(lon / 30) % 12
    return RASHIS[idx], idx, lon % 30


def _nakshatra_pada(lon):
    span = 360.0 / 27
    idx = int(lon / span) % 27
    pada = int((lon % span) / (span / 4)) + 1
    return NAKSHATRAS[idx], idx + 1, pada


def compute_kundli(name, gender, dob, tob, place):
    lat, lon, place_display = geocode_place(place)
    tz_name = _tf.timezone_at(lat=lat, lng=lon)
    if not tz_name:
        raise ValueError('Timezone not found for this location.')
    ut = _ut_hours(dob, tob, tz_name)

    jd = swe.julday(dob.year, dob.month, dob.day, ut)

    # Whole-sign houses ('W'); ascmc[0] = Ascendant longitude (sidereal)
    _cusps, ascmc = swe.houses_ex(jd, lat, lon, b'W', FLAGS)
    lagna_lon = ascmc[0] % 360
    lagna_rashi, lagna_idx, lagna_deg = _rashi(lagna_lon)

    planets = []
    for label, pid, code in GRAHAS:
        res = swe.calc_ut(jd, pid, FLAGS)
        coords = res[0]  # (lon, lat, dist, lon_speed, lat_speed, dist_speed)
        planets.append(_make_planet(label, code, coords[0] % 360, coords[3], lagna_idx))

    # Ketu = Rahu + 180 degrees
    rahu_lon = planets[7]['longitude']
    ketu_lon = (rahu_lon + 180) % 360
    planets.append(_make_planet('Ketu', 'Ke', ketu_lon, -1.0, lagna_idx))

    sun_lon = planets[0]['longitude']
    moon_lon = planets[1]['longitude']

    elong = (moon_lon - sun_lon) % 360
    tithi_no = int(elong / 12) + 1
    paksha = 'Shukla' if elong < 180 else 'Krishna'

    # South Indian chart: 12 cells, fixed sign order 1..12
    cells = []
    for sign_num in range(1, 13):
        sign_idx = sign_num - 1
        occupants = []
        for p in planets:
            if p['rashi_num'] == sign_num:
                occupants.append(p)
        cells.append({
            'sign_num': sign_num,
            'sign_name': RASHIS[sign_idx],
            'is_lagna': sign_num == lagna_idx + 1,
            'planets': occupants,
        })

    moon_rashi, moon_idx, _ = _rashi(moon_lon)
    nak_name, nak_num, nak_pada = _nakshatra_pada(moon_lon)
    sun_rashi, _, _ = _rashi(sun_lon)

    return {
        'name': name,
        'gender': gender,
        'dob': dob.strftime('%d %b %Y'),
        'tob': tob.strftime('%I:%M %p'),
        'place': place_display,
        'tz': tz_name,
        'lagna': {'rashi': lagna_rashi, 'degree': round(lagna_deg, 2)},
        'moon': {'rashi': moon_rashi, 'nakshatra': nak_name,
                 'nakshatra_num': nak_num, 'pada': nak_pada},
        'sun_rashi': sun_rashi,
        'tithi': {'name': TITHIS[tithi_no - 1], 'number': tithi_no, 'paksha': paksha},
        'planets': planets,
        'cells': [cells[i:i + 3] for i in range(0, 12, 3)],
    }


def _make_planet(label, code, lon, speed, lagna_idx):
    rashi, idx, deg = _rashi(lon)
    return {
        'name': label,
        'code': code,
        'longitude': round(lon, 4),
        'rashi': rashi,
        'rashi_num': idx + 1,
        'degree': round(deg, 2),
        'house': ((idx - lagna_idx) % 12) + 1,
        'retrograde': speed < 0,
    }
