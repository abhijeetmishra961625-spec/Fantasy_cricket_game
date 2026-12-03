"""Headless self-test:  QT_QPA_PLATFORM=offscreen python test_app.py"""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import sys
from PyQt5 import QtWidgets
from PyQt5.QtCore import Qt
import fantasy_cricket as fc
import database, scoring

app = QtWidgets.QApplication(sys.argv)
messages = []
for fn in ("show_warning", "show_info", "show_error"):
    setattr(fc, fn, lambda parent, msg, title="", _f=fn: messages.append((_f, msg)))
fc.QtWidgets.QInputDialog.getText = staticmethod(lambda *a, **k: ("TestXI", True))
fc.QtWidgets.QInputDialog.getItem = staticmethod(lambda *a, **k: ("TestXI", True))

# scoring sanity: Kohli Match1 = 51+5+10+2(SR 104)+4+8+4 +10 runout
rec = database.get_match_record("Match1", "Kohli")
print("Kohli Match1 points:", scoring.player_points(rec))
assert scoring.player_points(rec) == 51 + 15 + 6 + 8 + 4 + 10

w = fc.FantasyCricketWindow()
assert not w.radioBat.isEnabled()
w.new_team()
assert w.radioBat.isEnabled() and w.listPlayers.count() == 5

def add(cat_radio, name):
    cat_radio.setChecked(True)
    for i in range(w.listPlayers.count()):
        if w.listPlayers.item(i).data(Qt.UserRole) == name:
            w.add_player(w.listPlayers.item(i)); return
    raise AssertionError(name)

for n in ("Kohli", "Yuvraj", "Rahane", "Dhoni"): add(w.radioBat, n)
for n in ("Axar", "Pandya", "Jadeja"): add(w.radioBow, n)
for n in ("Dhawan", "Ashwin", "Bhuwaneshwar"): add(w.radioAr, n)
add(w.radioWk, "Bumrah")
assert len(w.selected_players) == 11
print("used", w.points_used(), "available", w.valuePointsAvailable.text())
messages.clear()
add(w.radioWk, "Umesh")           # rejected: team already full
print(messages); assert messages and messages[0][0] == "show_warning"
w.save_team(); print(messages[-1])
w.remove_player(w.listSelected.item(0)); assert len(w.selected_players) == 10
messages.clear(); add(w.radioWk, "Umesh"); print(messages[-1]); assert "one wicket-keeper" in messages[-1][1]
add(w.radioBat, "Kohli")
w.save_team(); print(messages[-1])

w2 = fc.FantasyCricketWindow(); w2.open_team(); assert len(w2.selected_players) == 11

d = fc.EvaluateDialog(); d.comboTeam.setCurrentIndex(1)
d.calculate_score(); print(messages[-1])
d.comboMatch.setCurrentIndex(1); d.calculate_score()
print("Total:", d.labelTotal.text(), [(d.listPlayers.item(i).text(), d.listPoints.item(i).text()) for i in range(d.listPlayers.count())])
assert int(d.labelTotal.text()) == sum(int(d.listPoints.item(i).text()) for i in range(11))
print("ALL OK")
