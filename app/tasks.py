"""Üzleti logika: feladatok kezelése (memóriában tárolva)."""
import threading

PRIORITIES = {"alacsony": 1, "közepes": 2, "magas": 3}
MAX_TITLE_LENGTH = 100


class ValidationError(ValueError):
    """Hibás bemenet jelzésére."""


class TaskNotFound(KeyError):
    """A keresett feladat nem létezik."""


class TaskStore:
    """Egyszerű, szálbiztos feladattároló."""

    def __init__(self):
        self._tasks = {}
        self._next_id = 1
        self._lock = threading.Lock()

    def add(self, title, priority="közepes"):
        if not isinstance(title, str) or not title.strip():
            raise ValidationError("A feladat címe nem lehet üres.")
        title = title.strip()
        if len(title) > MAX_TITLE_LENGTH:
            raise ValidationError(
                f"A feladat címe legfeljebb {MAX_TITLE_LENGTH} karakter lehet."
            )
        if priority not in PRIORITIES:
            raise ValidationError(
                "Érvénytelen prioritás (alacsony, közepes vagy magas)."
            )
        with self._lock:
            task = {
                "id": self._next_id,
                "title": title,
                "priority": priority,
                "done": False,
            }
            self._tasks[task["id"]] = task
            self._next_id += 1
            return dict(task)

    def list(self):
        """Nyitott feladatok elöl (magas prioritás először), kész feladatok a végén."""
        with self._lock:
            tasks = [dict(t) for t in self._tasks.values()]
        tasks.sort(
            key=lambda t: (t["done"], -PRIORITIES[t["priority"]], t["id"])
        )
        return tasks

    def complete(self, task_id):
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None:
                raise TaskNotFound(task_id)
            task["done"] = True
            return dict(task)

    def delete(self, task_id):
        with self._lock:
            if task_id not in self._tasks:
                raise TaskNotFound(task_id)
            del self._tasks[task_id]

    def stats(self):
        with self._lock:
            tasks = list(self._tasks.values())
        total = len(tasks)
        done = sum(1 for t in tasks if t["done"])
        open_count = total - done
        percent = round(done * 100 / total) if total else 0
        by_priority = {p: 0 for p in PRIORITIES}
        for t in tasks:
            if not t["done"]:
                by_priority[t["priority"]] += 1
        return {
            "total": total,
            "done": done,
            "open": open_count,
            "completion_percent": percent,
            "open_by_priority": by_priority,
        }
