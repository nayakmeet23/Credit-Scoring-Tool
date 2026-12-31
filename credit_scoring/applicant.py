"""Applicant registration, validation and record persistence.

Owner: Meet Nayak (mkn12)
User stories: US-01 to US-09

Applicant records are plain dictionaries kept in a "registry" dictionary
(applicant_id -> record). The registry is persisted as a serialized JSON
text file, so no database is needed.
"""

import json
import os

MIN_AGE = 18
MAX_AGE_AT_MATURITY = 75
MAX_LOAN_TERM_YEARS = 25
MAX_EMAIL_LENGTH = 254
MAX_SEQUENCE = 9999

RESIDENTIAL_BASE_POINTS = {
    "HOMEOWNER": 60,
    "MORTGAGE": 50,
    "RENTING": 30,
    "WITH_PARENTS": 20,
}

REQUIRED_FIELDS = (
    "first_name",
    "last_name",
    "email",
    "age",
    "postcode",
    "loan_term_years",
)

UPDATABLE_FIELDS = ("email", "postcode", "residential_status", "years_at_address")


class ApplicantManager:
    """Applicant registration, validation and persistence (US-01 to US-09, mkn12).

    Every user story is one static method, so each piece of code has a
    "file -> class -> function" path.
    """

    @staticmethod
    def validate_applicant_age(age, loan_term_years):
        """US-01: Check that the applicant's age is acceptable for the loan term.

        An applicant must be at least 18 and must not be older than 75 when the
        loan finishes (age + term).

        Returns "VALID", "UNDERAGE" or "TOO_OLD_AT_MATURITY".
        Raises ValueError for a negative age or a term outside 1-25 years.
        """
        if age < 0 or loan_term_years < 1 or loan_term_years > MAX_LOAN_TERM_YEARS:
            raise ValueError("Age must be >= 0 and the loan term between 1 and 25 years")
        if age < MIN_AGE:
            return "UNDERAGE"
        if age + loan_term_years > MAX_AGE_AT_MATURITY:
            return "TOO_OLD_AT_MATURITY"
        return "VALID"


    @staticmethod
    def normalise_uk_postcode(postcode):
        """US-02: Validate a UK postcode and return it in standard form.

        Spaces are removed and letters upper-cased, then the postcode is split
        into the outward code (all but the last 3 characters) and the inward code
        (last 3 characters, digit followed by two letters).
        Example: "le1 7rh" -> "LE1 7RH".

        Raises ValueError if the postcode is missing or malformed.
        """
        if postcode is None:
            raise ValueError("Postcode is required")
        compact = postcode.replace(" ", "").upper()
        if len(compact) < 5 or len(compact) > 7:
            raise ValueError("Postcode must contain 5 to 7 characters")
        outward = compact[:-3]
        inward = compact[-3:]
        if not outward[0].isalpha() or not outward.isalnum():
            raise ValueError("Invalid outward code")
        if not inward[0].isdigit() or not inward[1:].isalpha():
            raise ValueError("Invalid inward code")
        return outward + " " + inward


    @staticmethod
    def validate_email(email):
        """US-03: Return True if the e-mail address is structurally valid.

        Rules: not empty, no spaces, at most 254 characters, exactly one "@",
        a non-empty local part and a domain containing a dot that does not
        start or end with a dot.
        """
        if not email or " " in email or len(email) > MAX_EMAIL_LENGTH:
            return False
        if email.count("@") != 1:
            return False
        local, domain = email.split("@")
        if not local or "." not in domain:
            return False
        if domain.startswith(".") or domain.endswith("."):
            return False
        return True


    @staticmethod
    def generate_applicant_id(first_name, last_name, sequence):
        """US-04: Build a readable applicant id such as "NAYME-0001".

        The id is the first 3 letters of the surname (padded with X when the
        surname is shorter), the first 2 letters of the first name and a 4-digit
        sequence number.

        Raises ValueError if a name is missing or the sequence is outside 1-9999.
        """
        if not first_name or not last_name:
            raise ValueError("First name and last name are required")
        if sequence < 1 or sequence > MAX_SEQUENCE:
            raise ValueError("Sequence must be between 1 and 9999")
        last_part = last_name.strip().upper()[:3]
        first_part = first_name.strip().upper()[:2]
        if len(last_part) < 3:
            last_part = last_part + "X" * (3 - len(last_part))
        return "{}{}-{:04d}".format(last_part, first_part, sequence)


    @staticmethod
    def score_residential_stability(status, years_at_address):
        """US-05: Score how stable the applicant's living situation is (0-100).

        Base points depend on the residential status; time at the current
        address adds points (5+ years: +40, 2-5 years: +20) or removes points
        (under 1 year: -10).

        Raises ValueError for negative years or an unknown status.
        """
        if years_at_address < 0:
            raise ValueError("Years at address cannot be negative")
        key = status.upper()
        if key not in RESIDENTIAL_BASE_POINTS:
            raise ValueError("Unknown residential status: " + status)
        points = RESIDENTIAL_BASE_POINTS[key]
        if years_at_address >= 5:
            points += 40
        elif years_at_address >= 2:
            points += 20
        elif years_at_address < 1:
            points -= 10
        return points


    @staticmethod
    def register_applicant(registry, applicant):
        """US-06: Validate a new applicant and add them to the registry.

        Checks required fields, e-mail format, duplicate e-mail and age
        eligibility, normalises the postcode and assigns an applicant id.

        Returns the new applicant id. Raises ValueError when any check fails.
        """
        missing = [field for field in REQUIRED_FIELDS if field not in applicant]
        if missing:
            raise ValueError("Missing fields: " + ", ".join(missing))
        if not ApplicantManager.validate_email(applicant["email"]):
            raise ValueError("Invalid e-mail address")
        for existing in registry.values():
            if existing["email"].lower() == applicant["email"].lower():
                raise ValueError("An applicant with this e-mail already exists")
        if ApplicantManager.validate_applicant_age(applicant["age"], applicant["loan_term_years"]) != "VALID":
            raise ValueError("Applicant is not eligible because of age")
        record = dict(applicant)
        record["postcode"] = ApplicantManager.normalise_uk_postcode(applicant["postcode"])
        record["applicant_id"] = ApplicantManager.generate_applicant_id(
            applicant["first_name"], applicant["last_name"], len(registry) + 1
        )
        registry[record["applicant_id"]] = record
        return record["applicant_id"]


    @staticmethod
    def save_applicants(registry, file_path):
        """US-07: Serialize the registry to a JSON text file.

        The file name must end in ".json" or ".txt" and its folder must exist.
        Records are written sorted by applicant id.

        Returns the number of records written. Raises ValueError for a bad path.
        """
        if not file_path:
            raise ValueError("A file path is required")
        if not (file_path.endswith(".json") or file_path.endswith(".txt")):
            raise ValueError("File must be a .json or .txt text file")
        directory = os.path.dirname(file_path)
        if directory and not os.path.isdir(directory):
            raise ValueError("Folder does not exist: " + directory)
        records = sorted(registry.values(), key=lambda record: record["applicant_id"])
        with open(file_path, "w", encoding="utf-8") as handle:
            json.dump(records, handle, indent=2)
        return len(records)


    @staticmethod
    def load_applicants(file_path):
        """US-08: Load the registry from a JSON text file.

        A missing or empty file gives an empty registry. A corrupted file, a
        file that does not hold a list, or a record without an applicant_id
        raises ValueError.
        """
        if not os.path.exists(file_path):
            return {}
        with open(file_path, "r", encoding="utf-8") as handle:
            content = handle.read()
        if not content.strip():
            return {}
        try:
            records = json.loads(content)
        except json.JSONDecodeError:
            raise ValueError("Applicant file is corrupted") from None
        if not isinstance(records, list):
            raise ValueError("Applicant file must contain a list of records")
        registry = {}
        for record in records:
            if "applicant_id" not in record:
                raise ValueError("Found a record without an applicant_id")
            registry[record["applicant_id"]] = record
        return registry


    @staticmethod
    def update_applicant_details(registry, applicant_id, field, value):
        """US-09: Update one editable field of an existing applicant.

        Only e-mail, postcode, residential status and years at address can be
        changed; each new value is validated before it is stored.

        Returns the updated record. Raises ValueError for an unknown applicant,
        a field that cannot be edited or an invalid value.
        """
        if applicant_id not in registry:
            raise ValueError("Unknown applicant: " + str(applicant_id))
        if field not in UPDATABLE_FIELDS:
            raise ValueError("Field cannot be updated: " + str(field))
        if field == "email":
            if not ApplicantManager.validate_email(value):
                raise ValueError("Invalid e-mail address")
        elif field == "postcode":
            value = ApplicantManager.normalise_uk_postcode(value)
        elif field == "residential_status":
            if value.upper() not in RESIDENTIAL_BASE_POINTS:
                raise ValueError("Unknown residential status: " + value)
            value = value.upper()
        elif value < 0:
            raise ValueError("Years at address cannot be negative")
        registry[applicant_id][field] = value
        return registry[applicant_id]
