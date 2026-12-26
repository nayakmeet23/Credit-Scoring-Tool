"""Shared test data for Meet Nayak's (mkn12) test packages."""

import json
import os
import tempfile


def new_applicant(**changes):
    """A valid applicant as typed in by a loan officer."""
    data = {
        "first_name": "Meet",
        "last_name": "Nayak",
        "email": "meet@example.com",
        "age": 24,
        "postcode": "le4 6pz",
        "loan_term_years": 5,
        "residential_status": "RENTING",
        "years_at_address": 2,
    }
    data.update(changes)
    return data


def stored_record(**changes):
    """The same applicant after registration (postcode normalised, id added)."""
    record = new_applicant(postcode="LE4 6PZ", applicant_id="NAYME-0001")
    record.update(changes)
    return record


def registry_with_one(**changes):
    """A registry holding one stored applicant."""
    record = stored_record(**changes)
    return {record["applicant_id"]: record}


def temp_path(file_name):
    """Path of a not-yet-existing file inside a fresh temporary folder."""
    return os.path.join(tempfile.mkdtemp(prefix="cst_"), file_name)


def file_with(content, file_name="applicants.json"):
    """Create a temporary file with the given text content and return its path."""
    path = temp_path(file_name)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(content)
    return path


def json_file(records):
    """Create a temporary JSON file holding the given records."""
    return file_with(json.dumps(records))


def missing_folder_path():
    """Path inside a folder that does not exist."""
    return os.path.join(tempfile.mkdtemp(prefix="cst_"), "no_such_folder", "applicants.json")


class InTempFolder(object):
    """Mixin: run each test inside a fresh temporary working folder.

    Needed for paths without a folder part (e.g. "applicants.json"), so the
    tests never write into the project folder.
    """

    def setUp(self):
        self._previous_folder = os.getcwd()
        os.chdir(tempfile.mkdtemp(prefix="cst_"))

    def tearDown(self):
        os.chdir(self._previous_folder)
