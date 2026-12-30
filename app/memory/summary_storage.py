from app.settings.json_files import read_json, write_json
from app.settings.paths import SUMMARY_FILE


class SummaryStorage:

    FILE = SUMMARY_FILE

    @classmethod
    def load(cls):
        return read_json(cls.FILE, "")

    @classmethod
    def save(cls, summary):
        write_json(cls.FILE, summary, indent=4)
