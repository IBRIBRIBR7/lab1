from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox,
                             QPushButton, QLabel)
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from database import session, Record, RANKS, PREV_SALARY


class ChartTab(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)

        flt = QHBoxLayout()
        self.f_rank = QComboBox()
        self.f_rank.addItem('Все')
        self.f_rank.addItems([str(r) for r in RANKS])
        self.f_year = QComboBox()
        self._reload_years()
        btn = QPushButton('Динамика заработной платы')
        btn.clicked.connect(self.draw)
        for w in (QLabel('Разряд:'), self.f_rank,
                  QLabel('Год:'), self.f_year, btn):
            flt.addWidget(w)
        lay.addLayout(flt)

        self._groups = []
        self._axes = ()
        self.figure = Figure(figsize=(7, 6))
        self.canvas = FigureCanvas(self.figure)
        lay.addWidget(self.canvas)

        self.canvas.mpl_connect('button_press_event', self.on_click)
        self.canvas.mpl_connect('motion_notify_event', self.on_move)

    def _reload_years(self):
        current = self.f_year.currentText()
        years = sorted({r.year for r in session.query(Record).all()})
        self.f_year.clear()
        self.f_year.addItem('Все')
        for y in years:
            self.f_year.addItem(str(y))
        i = self.f_year.findText(current)
        if i >= 0:
            self.f_year.setCurrentIndex(i)

    def draw(self):
        self._reload_years()
        q = session.query(Record)
        if self.f_rank.currentText() != 'Все':
            q = q.filter(Record.rank == int(self.f_rank.currentText()))
        if self.f_year.currentText() != 'Все':
            q = q.filter(Record.year == int(self.f_year.currentText()))
        rows = q.order_by(Record.id).all()

        self.figure.clear()
        self._groups = []
        ax1 = self.figure.add_subplot(211)
        ax2 = self.figure.add_subplot(212)
        self._axes = (ax1, ax2)

        if not rows:
            ax1.text(0.5, 0.5, 'Нет данных', ha='center', va='center')
            ax2.text(0.5, 0.5, 'Нет данных', ha='center', va='center')
        else:
            xs = list(range(len(rows)))
            labels = [f'№{r.id}' for r in rows]
            worked = [r.worked_days for r in rows]
            sick = [r.work_days - r.worked_days for r in rows]
            salary = [r.salary for r in rows]

            sc1 = ax1.scatter(xs, worked, s=90, color='tab:blue',
                              label='Отработанные дни', zorder=3)
            sc2 = ax1.scatter(xs, sick, s=90, color='tab:red',
                              label='Дни болезни', zorder=3)
            ax1.plot(xs, worked, color='tab:blue', alpha=0.5)
            ax1.plot(xs, sick, color='tab:red', alpha=0.5)
            ax1.set_ylabel('Дни')
            ax1.set_title('Отработанные дни и дни болезни')
            self._groups.append((ax1, sc1, [
                f'Запись №{r.id}: отработано {r.worked_days} из {r.work_days} дн. '
                f'(разряд {r.rank}, {r.year} г.)' for r in rows]))
            self._groups.append((ax1, sc2, [
                f'Запись №{r.id}: дней болезни {r.work_days - r.worked_days} '
                f'(разряд {r.rank}, {r.year} г.)' for r in rows]))

            sc3 = ax2.scatter(xs, salary, s=90, color='tab:green',
                              label='Заработная плата', zorder=3)
            ax2.plot(xs, salary, color='tab:green', alpha=0.5)
            ax2.axhline(PREV_SALARY, color='gray', ls='--',
                        label=f'Прошлый месяц: {PREV_SALARY} руб.')
            ax2.set_ylabel('Руб.')
            ax2.set_title('Заработная плата и сравнение с прошлым месяцем')
            self._groups.append((ax2, sc3, [
                f'Запись №{r.id}: разряд {r.rank}, {r.year} г., оклад {r.oklad:.2f} руб, '
                f'з/п {r.salary:.2f} руб{" (с премией)" if r.bonus else ""}, '
                f'к прошлому месяцу {r.salary - PREV_SALARY:+.2f} руб' for r in rows]))

            for ax in (ax1, ax2):
                ax.set_xticks(xs)
                ax.set_xticklabels(labels)
                ax.grid(alpha=0.3)
                ax.legend(loc='best', fontsize=8)
        self.figure.tight_layout()
        self.canvas.draw()

    def _info_under_cursor(self, event):
        if event.inaxes is None or event.inaxes not in self._axes:
            return None
        for ax, coll, infos in self._groups:
            if ax is not event.inaxes:
                continue
            hit, ind = coll.contains(event)
            if hit and len(ind['ind']):
                return infos[ind['ind'][0]]
        return None

    def on_click(self, event):
        info = self._info_under_cursor(event)
        if info:
            self.window().setWindowTitle(info)

    def on_move(self, event):
        over = self._info_under_cursor(event) is not None
        self.canvas.setCursor(Qt.PointingHandCursor if over else Qt.ArrowCursor)
