from input_tab import InputTab


def test_salary_formula():
    tab = InputTab()
    tab.rank.setCurrentText('1')
    tab.work_days.setValue(20)
    tab.worked_days.setValue(10)
    assert tab._salary_value() == 7639.5
