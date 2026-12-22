"""Small, resilient local history store for successful calculator results."""
import json
import os


class CalculationHistory:
    def __init__(self, path, limit=50):
        if not isinstance(limit, int) or limit < 1:
            raise ValueError("History limit must be a positive integer")
        self.path = path
        self.limit = limit

    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, ValueError, TypeError):
            return []
        if not isinstance(data, list):
            return []
        return [item for item in data if isinstance(item, dict)][-self.limit:]

    def add(self, record):
        if not isinstance(record, dict):
            raise ValueError("History record must be an object")
        records = self.load()
        safe_record = {
            "time": str(record.get("time", ""))[:32],
            "mode": str(record.get("mode", ""))[:32],
            "expression": str(record.get("expression", ""))[:500],
            "variable": str(record.get("variable", ""))[:32],
            "angle": str(record.get("angle", ""))[:8],
            "result": str(record.get("result", ""))[:8000],
        }
        records.append(safe_record)
        self._write(records[-self.limit:])
        return safe_record

    def clear(self):
        self._write([])

    def _write(self, records):
        directory = os.path.dirname(os.path.abspath(self.path))
        os.makedirs(directory, exist_ok=True)
        temporary = self.path + ".tmp"
        try:
            with open(temporary, "w", encoding="utf-8") as file:
                json.dump(records, file, ensure_ascii=False, indent=2)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, self.path)
        finally:
            try:
                if os.path.exists(temporary):
                    os.remove(temporary)
            except OSError:
                pass
