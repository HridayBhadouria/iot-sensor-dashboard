from app.models import ReadingIn
from app.storage import Storage


def make_storage(tmp_path):
    return Storage(db_path=tmp_path / "test.db")


def test_add_returns_reading_with_id(tmp_path):
    store = make_storage(tmp_path)
    saved = store.add(ReadingIn(device_id="g1", sensor="temperature", value=21.0, unit="C"))
    assert saved.id == 1
    assert saved.device_id == "g1"
    assert store.count() == 1


def test_latest_orders_newest_first_and_limits(tmp_path):
    store = make_storage(tmp_path)
    for v in range(5):
        store.add(ReadingIn(device_id="g1", sensor="humidity", value=float(v), unit="%"))
    latest = store.latest(limit=3)
    assert [r.value for r in latest] == [4.0, 3.0, 2.0]


def test_latest_filters_by_sensor(tmp_path):
    store = make_storage(tmp_path)
    store.add(ReadingIn(device_id="g1", sensor="temperature", value=22.0, unit="C"))
    store.add(ReadingIn(device_id="g1", sensor="humidity", value=55.0, unit="%"))
    temps = store.latest(sensor="temperature")
    assert len(temps) == 1 and temps[0].sensor == "temperature"


def test_alert_flag_for_out_of_range_value(tmp_path):
    store = make_storage(tmp_path)
    hot = store.add(ReadingIn(device_id="g1", sensor="temperature", value=50.0, unit="C"))
    ok = store.add(ReadingIn(device_id="g1", sensor="temperature", value=22.0, unit="C"))
    assert hot.alert is True
    assert ok.alert is False


def test_stats_aggregates_per_sensor(tmp_path):
    store = make_storage(tmp_path)
    for v in (10.0, 20.0, 60.0):  # 60 is an alert (>35)
        store.add(ReadingIn(device_id="g1", sensor="temperature", value=v, unit="C"))
    stats = {s.sensor: s for s in store.stats()}
    temp = stats["temperature"]
    assert temp.count == 3
    assert temp.minimum == 10.0 and temp.maximum == 60.0
    assert temp.average == 30.0
    assert temp.alerts == 1
