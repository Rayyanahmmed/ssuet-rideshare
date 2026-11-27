"""Pakistani phone number normalisation.

Members may type a mobile number in any common form. We store one standard
form: ``+92`` followed by the 10-digit mobile number (for example ``+923001234567``).

Accepted inputs (spaces, dashes and brackets are ignored):
  * ``03001234567``      local format with the leading 0
  * ``3001234567``       10 digits without the 0
  * ``+923001234567``    already international
  * ``923001234567``     country code without the plus sign
  * ``00923001234567``   international dialling prefix
"""

import re

_PK_MOBILE = re.compile(r"^\+92\d{10}$")


def normalize_pk_phone(raw: str) -> str:
    if raw is None:
        raise ValueError("Enter a valid phone number.")
    text = raw.strip()
    has_plus = text.startswith("+")
    digits = re.sub(r"\D", "", text)

    if has_plus:
        national = digits[2:] if digits.startswith("92") else digits
    elif digits.startswith("0092"):
        national = digits[4:]
    elif digits.startswith("92") and len(digits) == 12:
        national = digits[2:]
    elif digits.startswith("0") and len(digits) == 11:
        national = digits[1:]
    else:
        national = digits

    if len(national) != 10 or not national.startswith("3"):
        raise ValueError("Enter a valid Pakistani mobile number, for example 3001234567.")

    normalized = f"+92{national}"
    if not _PK_MOBILE.match(normalized):
        raise ValueError("Enter a valid Pakistani mobile number, for example 3001234567.")
    return normalized
