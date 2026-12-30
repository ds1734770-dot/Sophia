from app.settings.json_files import read_json, write_json
from app.settings.paths import PROFILE_FILE


class ProfileStorage:

    FILE_NAME = PROFILE_FILE

    @staticmethod
    def load():

        return read_json(ProfileStorage.FILE_NAME, {})

    @staticmethod
    def save(profile):

        write_json(ProfileStorage.FILE_NAME, profile, indent=4)