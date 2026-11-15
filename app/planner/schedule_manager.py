from app.settings.json_files import read_json, write_json
from app.settings.paths import SCHEDULE_FILE


class ScheduleManager:

    def __init__(self):
        self.file = SCHEDULE_FILE
        self.schedules = self.load()

    def load(self):
        return read_json(self.file, {})

    def save(self):
        write_json(self.file, self.schedules, indent=4)

    def add_schedule(self, date, time, task):

        if date not in self.schedules:
            self.schedules[date] = []

        self.schedules[date].append(
            {
                "time": time,
                "task": task
            }
        )

        self.schedules[date].sort(
            key=lambda x: x["time"]
        )

        self.save()

    def get_schedule(self, date):
        return self.schedules.get(date, [])

    def delete_schedule(self, date):

        if date in self.schedules:
            del self.schedules[date]
            self.save()