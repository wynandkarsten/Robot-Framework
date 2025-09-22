# sa_id.py
import random
import datetime

def compute_luhn_check(payload12: str) -> str:
    """Compute Luhn check digit for a 12-digit numeric string."""
    if not payload12.isdigit() or len(payload12) != 12:
        raise ValueError("payload12 must be a 12-digit numeric string")
    digits = [int(d) for d in payload12]
    s = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 0:
            dbl = d * 2
            s += (dbl - 9) if dbl > 9 else dbl
        else:
            s += d
    check = (10 - (s % 10)) % 10
    return str(check)

def validate_sa_id(sa_id: str) -> bool:
    """Validate a 13-digit SA ID using Luhn on the first 12 digits."""
    if not sa_id.isdigit() or len(sa_id) != 13:
        return False
    payload12 = sa_id[:12]
    expected = compute_luhn_check(payload12)
    return sa_id[-1] == expected

def _random_dob(start_year=1900, end_year=None):
    if end_year is None:
        end_year = datetime.date.today().year
    start = datetime.date(start_year, 1, 1)
    end = datetime.date(end_year, 12, 31)
    days = (end - start).days
    return start + datetime.timedelta(days=random.randrange(days + 1))

def _random_dob_between(min_age: int, max_age: int) -> datetime.date:
    """Pick a random DOB for someone between min_age and max_age years old."""
    today = datetime.date.today()
    # oldest = today - max_age
    start_year = today.year - max_age
    end_year = today.year - min_age
    # Keep same month/day, adjust for Feb 29 safely
    try:
        start_date = datetime.date(start_year, today.month, today.day)
    except ValueError:
        start_date = datetime.date(start_year, 2, 28)
    try:
        end_date = datetime.date(end_year, today.month, today.day)
    except ValueError:
        end_date = datetime.date(end_year, 2, 28)
    if start_date > end_date:
        start_date, end_date = end_date, start_date
    delta_days = (end_date - start_date).days
    return start_date + datetime.timedelta(days=random.randint(0, delta_days))

def generate_sa_id(dob=None, gender=None, seq=None, citizen=0, a_digit=None, age_range=None):
    """
    Generate a valid 13-digit South African ID.
    - dob: None or datetime.date or 'YYYY-MM-DD' or 'YYYYMMDD' or 'YYMMDD'
    - gender: None, 'M' or 'F'
    - seq: optional 4-digit string or int to force SSSS (0-9999)
    - citizen: 0 or 1 or 2 (default 0)
    - a_digit: optional single digit (commonly 8 or 9)
    - age_range: tuple(min_age, max_age), e.g. (18, 65). Overrides random dob.
    """
    # Determine DOB
    if dob is None:
        if age_range:
            min_age, max_age = map(int, age_range)
            d = _random_dob_between(min_age, max_age)
        else:
            d = _random_dob(1900)
    elif isinstance(dob, datetime.date):
        d = dob
    else:
        ds = str(dob)
        if len(ds) == 8 and ds.isdigit():  # YYYYMMDD
            d = datetime.date(int(ds[:4]), int(ds[4:6]), int(ds[6:8]))
        elif len(ds) == 6 and ds.isdigit():  # YYMMDD
            yy = int(ds[:2])  # convert string safely
            year = 1900 + yy if yy >= 50 else 2000 + yy
            d = datetime.date(year, int(ds[2:4]), int(ds[4:6]))
        else:  # ISO YYYY-MM-DD
            d = datetime.date.fromisoformat(ds)

    yy = d.strftime("%y")
    mmdd = d.strftime("%m%d")
    yymmdd = yy + mmdd  # first 6 digits

    # sequence SSSS (4 digits)
    if seq is None:
        if gender is None:
            gender = random.choice(['M', 'F'])
        if str(gender).upper().startswith('M'):
            s_val = random.randint(5000, 9999)
        else:
            s_val = random.randint(0, 4999)
    else:
        s_val = int(seq) % 10000
    ssss = f"{s_val:04d}"

    # citizen digit
    c = int(citizen) if str(citizen).isdigit() else 0

    # A digit (commonly 8 or 9)
    if a_digit is None:
        a = random.choice([8, 9])
    else:
        a = int(str(a_digit)[0])

    payload12 = yymmdd + ssss + str(c) + str(a)
    check = compute_luhn_check(payload12)
    return payload12 + check

# Robot Framework library wrapper
class SAIDLibrary:
    def compute_luhn_check(self, payload12: str) -> str:
        return compute_luhn_check(payload12)

    def validate_sa_id(self, sa_id: str) -> bool:
        return validate_sa_id(sa_id)

    def generate_sa_id(self, dob=None, gender=None, seq=None, citizen=0, a_digit=None, age_range=None) -> str:
        return generate_sa_id(
            dob=dob,
            gender=gender,
            seq=seq,
            citizen=citizen,
            a_digit=a_digit,
            age_range=age_range,
        )
