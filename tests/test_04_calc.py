from input_tab import InputTab


def test_calc_oklad_shows_result_in_label():
    tab = InputTab()
    tab.rank.setCurrentText('2')
    tab.calc_oklad()
    assert '16042.95' in tab.oklad_label.text()
