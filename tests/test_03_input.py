from PyQt5.QtWidgets import QMessageBox
from input_tab import InputTab
import database


def test_save_writes_record(monkeypatch):
    monkeypatch.setattr(QMessageBox, 'information', lambda *a, **kw: None)
    tab = InputTab()
    tab.rank.setCurrentText('1')
    tab.year.setValue(2024)
    tab.work_days.setValue(20)
    tab.worked_days.setValue(10)
    tab.save()
    records = database.session.query(database.Record).all()
    assert len(records) == 1
    assert records[0].rank == 1
    assert records[0].year == 2024
    assert records[0].oklad == 15279
    assert records[0].salary == 7639.5
