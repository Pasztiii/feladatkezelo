import pytest

from app.tasks import TaskNotFound, TaskStore, ValidationError


def test_add_task_defaults():
    store = TaskStore()
    task = store.add("Tanulni")
    assert task == {"id": 1, "title": "Tanulni", "priority": "közepes", "done": False}


def test_ids_increment():
    store = TaskStore()
    assert store.add("a")["id"] == 1
    assert store.add("b")["id"] == 2


@pytest.mark.parametrize("title", ["", "   ", None, 5])
def test_invalid_title(title):
    with pytest.raises(ValidationError):
        TaskStore().add(title)


def test_title_too_long():
    with pytest.raises(ValidationError):
        TaskStore().add("x" * 101)


def test_invalid_priority():
    with pytest.raises(ValidationError):
        TaskStore().add("a", "surgos")


def test_list_order_priority_then_done_last():
    store = TaskStore()
    store.add("alacsony", "alacsony")
    store.add("magas", "magas")
    store.add("közepes", "közepes")
    store.complete(2)
    titles = [t["title"] for t in store.list()]
    assert titles == ["közepes", "alacsony", "magas"]


def test_complete_and_delete():
    store = TaskStore()
    store.add("a")
    assert store.complete(1)["done"] is True
    store.delete(1)
    assert store.list() == []


def test_unknown_task():
    store = TaskStore()
    with pytest.raises(TaskNotFound):
        store.complete(99)
    with pytest.raises(TaskNotFound):
        store.delete(99)


def test_stats_empty():
    assert TaskStore().stats()["completion_percent"] == 0


def test_stats():
    store = TaskStore()
    store.add("a", "magas")
    store.add("b", "magas")
    store.add("c", "alacsony")
    store.add("d")
    store.complete(1)
    stats = store.stats()
    assert stats["total"] == 4
    assert stats["done"] == 1
    assert stats["open"] == 3
    assert stats["completion_percent"] == 25
    assert stats["open_by_priority"] == {"alacsony": 1, "közepes": 1, "magas": 1}
