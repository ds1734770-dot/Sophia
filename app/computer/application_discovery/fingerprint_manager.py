import hashlib
import json

from app.settings.paths import APPLICATION_DATABASE
from app.settings.json_files import read_json, write_json


class FingerprintManager:

    def __init__(self):

        self.file = APPLICATION_DATABASE.parent / "fingerprints.json"

    # ----------------------------------

    def generate(self, applications):

        names = sorted(

            app["name"]

            for app in applications

        )

        data = json.dumps(names)

        return hashlib.sha256(
            data.encode()
        ).hexdigest()

    # ----------------------------------

    def load(self):

        return read_json(self.file, {})

    # ----------------------------------

    def save(self, source, fingerprint):

        data = self.load()

        data[source] = fingerprint

        write_json(self.file, data, indent=4)

    # ----------------------------------

    def changed(self, source, applications):

        current = self.generate(applications)

        saved = self.load()

        return saved.get(source) != current