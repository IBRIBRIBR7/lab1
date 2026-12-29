from datetime import date

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QSpinBox,
                             QCheckBox, QPushButton, QLabel, QMessageBox)
from database import session, Record, RANKS, MROT, BONUS


class InputTab(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)

        self.rank = QComboBox()
        self.rank.addItems([str(r) for r in RANKS])
        self.year = QSpinBox()
        self.year.setRange(2000, 2100)
        self.year.setValue(date.today().year)
        self.work_days = QSpinBox()
        self.work_days.setRange(0, 31)
        self.work_days.setValue(22)
        self.worked_days = QSpinBox()
        self.worked_days.setRange(0, 31)
        self.worked_days.setValue(22)
        self.bonus = QCheckBox(f'Учесть премию {round(BONUS * 100)}%')
        self.coef_label = QLabel()
        self.oklad_label = QLabel('Оклад: —')
        self.salary_label = QLabel('Заработная плата: —')

        for lbl, w in [('Тарифный разряд:', self.rank), ('Год:', self.year),
                       ('Рабочих дней:', self.work_days),
                       ('Отработанных дней:', self.worked_days)]:
            row = QHBoxLayout()
            row.addWidget(QLabel(lbl))
            row.addWidget(w)
            lay.addLayout(row)

        lay.addWidget(QLabel(f'МРОТ: {MROT} руб.'))
        lay.addWidget(self.coef_label)
        lay.addWidget(self.bonus)

        b1 = QPushButton('Рассчитать оклад')
        b1.clicked.connect(self.calc_oklad)
        b2 = QPushButton('Рассчитать з/п')
        b2.clicked.connect(self.calc_salary)
        b3 = QPushButton('Сохранить в БД')
        b3.clicked.connect(self.save)
        for w in (b1, self.oklad_label, b2, self.salary_label, b3):
            lay.addWidget(w)
        lay.addStretch()

        for w in (self.year, self.work_days, self.worked_days):
            w.valueChanged.connect(self._reset)
        self.rank.currentIndexChanged.connect(self._reset)
        self.bonus.toggled.connect(self._reset)
        self._reset()

    def _reset(self, *_):
        self.coef_label.setText(f'Тарифный коэффициент: {self._coef():.2f}')
        self.oklad_label.setText('Оклад: —')
        self.salary_label.setText('Заработная плата: —')

    def _coef(self):
        return RANKS[int(self.rank.currentText())]

    def _oklad_value(self):
        return MROT * self._coef()

    def _salary_value(self):
        work, worked = self.work_days.value(), self.worked_days.value()
        if work <= 0 or worked > work:
            return None
        salary = self._oklad_value() * worked / work
        if self.bonus.isChecked():
            salary *= 1 + BONUS
        return salary

    def calc_oklad(self):
        self.oklad_label.setText(f'Оклад: {self._oklad_value():.2f} руб')

    def calc_salary(self):
        salary = self._salary_value()
        if salary is None:
            QMessageBox.warning(self, 'Ошибка',
                                'Рабочих дней должно быть больше нуля, '
                                'а отработанных — не больше рабочих')
        else:
            self.calc_oklad()
            self.salary_label.setText(f'Заработная плата: {salary:.2f} руб')

    def save(self):
        salary = self._salary_value()
        if salary is None:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля корректно')
            return
        session.add(Record(rank=int(self.rank.currentText()),
                           year=self.year.value(),
                           work_days=self.work_days.value(),
                           worked_days=self.worked_days.value(),
                           oklad=self._oklad_value(),
                           salary=salary,
                           bonus=self.bonus.isChecked()))
        session.commit()
        QMessageBox.information(self, 'Готово', 'Запись сохранена')
        self._reset()
