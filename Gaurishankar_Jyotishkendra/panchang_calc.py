"""
Daily Panchang (almanac) calculation using Swiss Ephemeris.
Computes Tithi, Nakshatra, Yoga, sunrise/sunset and Rahukaal
for major Indian cities (all observed on IST).
"""
import datetime
from zoneinfo import ZoneInfo

import swisseph as swe
from astral import Observer
from astral.sun import sun as solar_calc

swe.set_sid_mode(swe.SIDM_LAHIRI)
FLAGS = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED

TZ_NAME = 'Asia/Kolkata'

CITIES = {
    'ujjain':    {'label': 'Ujjain, MP',    'lat': 23.1765, 'lon': 75.7885},
    'indore':    {'label': 'Indore, MP',    'lat': 22.7196, 'lon': 75.8577},
    'bhopal':    {'label': 'Bhopal, MP',    'lat': 23.2599, 'lon': 77.4126},
    'jabalpur':  {'label': 'Jabalpur, MP',  'lat': 23.1815, 'lon': 79.9864},
    'gwalior':   {'label': 'Gwalior, MP',   'lat': 26.2183, 'lon': 78.1828},
    'goa':       {'label': 'Goa',           'lat': 15.2993, 'lon': 74.1240},
    'mumbai':    {'label': 'Mumbai, MH',    'lat': 19.0760, 'lon': 72.8777},
    'pune':      {'label': 'Pune, MH',      'lat': 18.5204, 'lon': 73.8567},
    'delhi':     {'label': 'Delhi',         'lat': 28.6139, 'lon': 77.2090},
    'varanasi':  {'label': 'Varanasi, UP',  'lat': 25.3176, 'lon': 82.9739},
    'prayagraj': {'label': 'Prayagraj, UP', 'lat': 25.4358, 'lon': 81.8463},
    'haridwar':  {'label': 'Haridwar, UK',  'lat': 29.9457, 'lon': 78.1642},
    'rishikesh': {'label': 'Rishikesh, UK', 'lat': 30.0869, 'lon': 78.2676},
    'jaipur':    {'label': 'Jaipur, RJ',    'lat': 26.9124, 'lon': 75.7873},
    'kolkata':   {'label': 'Kolkata, WB',   'lat': 22.5726, 'lon': 88.3639},
}

NAKSHATRAS = [
    'Ashwini', 'Bharani', 'Krittika', 'Rohini', 'Mrigashira', 'Ardra',
    'Punarvasu', 'Pushya', 'Ashlesha', 'Magha', 'Purva Phalguni',
    'Uttara Phalguni', 'Hasta', 'Chitra', 'Swati', 'Vishakha', 'Anuradha',
    'Jyeshtha', 'Mula', 'Purva Ashadha', 'Uttara Ashadha', 'Shravana',
    'Dhanishta', 'Shatabhisha', 'Purva Bhadrapada', 'Uttara Bhadrapada',
    'Revati',
]

TITHIS = [
    # Shukla Paksha (1-15)
    'Pratipada', 'Dwitiya', 'Tritiya', 'Chaturthi', 'Panchami', 'Shashthi',
    'Saptami', 'Ashtami', 'Navami', 'Dashami', 'Ekadashi', 'Dwadashi',
    'Trayodashi', 'Chaturdashi', 'Purnima',
    # Krishna Paksha (16-30)
    'Pratipada', 'Dwitiya', 'Tritiya', 'Chaturthi', 'Panchami', 'Shashthi',
    'Saptami', 'Ashtami', 'Navami', 'Dashami', 'Ekadashi', 'Dwadashi',
    'Trayodashi', 'Chaturdashi', 'Amavasya',
]

YOGAS = [
    'Vishkambha', 'Priti', 'Ayushman', 'Saubhagya', 'Shobhana', 'Atiganda',
    'Sukarma', 'Dhriti', 'Shula', 'Ganda', 'Vriddhi', 'Dhruva', 'Vyaghata',
    'Harshana', 'Vajra', 'Siddhi', 'Vyatipata', 'Variyan', 'Parigha', 'Shiva',
    'Siddha', 'Sadhya', 'Shubha', 'Shukla', 'Brahma', 'Indra', 'Vaidhriti',
]

WEEKDAYS_EN = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
WEEKDAYS_HI = ['सोमवार', 'मंगलवार', 'बुधवार', 'गुरुवार', 'शुक्रवार', 'शनिवार', 'रविवार']

# Rahukaal: daytime is split into 8 equal parts; this table picks the part
# per weekday (index 0 = Sunday ... 6 = Saturday)
RAHU_PARTS = [8, 2, 7, 5, 6, 4, 3]


def _ut_hours(dt):
    """Julian-day UT hour value for an aware datetime."""
    ut = dt.astimezone(datetime.timezone.utc)
    return ut.hour + ut.minute / 60 + ut.second / 3600


def _fmt_time(dt):
    return dt.strftime('%I:%M %p')


def compute_panchang(city_key, for_date=None):
    """Return panchang dict for a city and date (default: today, IST)."""
    city = CITIES.get(city_key) or CITIES['ujjain']
    tz = ZoneInfo(TZ_NAME)
    day = for_date or datetime.date.today()

    observer = Observer(latitude=city['lat'], longitude=city['lon'])
    solar = solar_calc(observer, date=day, tzinfo=tz)
    sunrise = solar['sunrise']
    sunset = solar['sunset']

    # Sidereal longitudes at sunrise (traditional panchang reference)
    jd = swe.julday(day.year, day.month, day.day, _ut_hours(sunrise))
    sun_lon = swe.calc_ut(jd, swe.SUN, FLAGS)[0][0] % 360
    moon_lon = swe.calc_ut(jd, swe.MOON, FLAGS)[0][0] % 360

    # Tithi from Sun-Moon elongation
    elong = (moon_lon - sun_lon) % 360
    tithi_no = int(elong / 12) + 1
    paksha = 'Shukla' if elong < 180 else 'Krishna'

    # Nakshatra from Moon longitude (27 x 13°20')
    nak_span = 360.0 / 27
    nak_idx = int(moon_lon / nak_span) % 27
    nak_pada = int((moon_lon % nak_span) / (nak_span / 4)) + 1

    # Yoga from (Sun + Moon) longitude
    yoga_sum = (sun_lon + moon_lon) % 360
    yoga_idx = int(yoga_sum / nak_span) % 27

    # Rahukaal: (sunset - sunrise) / 8, weekday-selected part
    weekday_py = day.weekday()              # Mon=0 ... Sun=6
    weekday_sun0 = (weekday_py + 1) % 7     # Sun=0 ... Sat=6
    part = RAHU_PARTS[weekday_sun0]
    seg = (sunset - sunrise) / 8
    rahu_start = sunrise + seg * (part - 1)
    rahu_end = rahu_start + seg

    return {
        'city': city['label'],
        'date': day,
        'weekday_en': WEEKDAYS_EN[weekday_py],
        'weekday_hi': WEEKDAYS_HI[weekday_py],
        'tithi': {
            'name': TITHIS[tithi_no - 1],
            'number': tithi_no,
            'paksha': paksha,
        },
        'nakshatra': {
            'name': NAKSHATRAS[nak_idx],
            'number': nak_idx + 1,
            'pada': nak_pada,
        },
        'yoga': {'name': YOGAS[yoga_idx], 'number': yoga_idx + 1},
        'sunrise': _fmt_time(sunrise),
        'sunset': _fmt_time(sunset),
        'rahukaal': {'start': _fmt_time(rahu_start), 'end': _fmt_time(rahu_end)},
    }
