from app.settings.json_files import read_json, write_json
from app.settings.paths import MEMORY_FILE


class MemoryStorage:

    FILE_NAME = MEMORY_FILE

    # Keep the saved history bounded
    MAX_SAVED = 200

    @staticmethod
    def load():

        return read_json(MemoryStorage.FILE_NAME, [])

    @staticmethod
    def save(history):

        write_json(MemoryStorage.FILE_NAME, history[-MemoryStorage.MAX_SAVED:], indent=4)