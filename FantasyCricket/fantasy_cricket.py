"""Fantasy Cricket - main application (PyQt5).

Run:  python fantasy_cricket.py
"""
import os
import sqlite3
import sys

from PyQt5 import QtWidgets, uic
from PyQt5.QtCore import Qt

import database
import scoring

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MAIN_UI = os.path.join(BASE_DIR, "fantasy_cricket.ui")
EVALUATE_UI = os.path.join(BASE_DIR, "evaluate_dialog.ui")

TOTAL_POINTS = 1000
TEAM_SIZE = 11
# category: (maximum allowed, minimum needed to save a team, full name)
CATEGORY_RULES = {
    "BAT": (5, 3, "batsmen"),
    "BWL": (5, 3, "bowlers"),
    "AR":  (3, 1, "all-rounders"),
    "WK":  (1, 1, "wicket-keeper"),
}


def show_error(parent, message, title="Fantasy Cricket"):
    QtWidgets.QMessageBox.critical(parent, title, message)


def show_warning(parent, message, title="Fantasy Cricket"):
    QtWidgets.QMessageBox.warning(parent, title, message)


def show_info(parent, message, title="Fantasy Cricket"):
    QtWidgets.QMessageBox.information(parent, title, message)


class FantasyCricketWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi(MAIN_UI, self)

        self.all_players = {}      # player -> (category, value)
        self.selected_players = []  # players in the user's team
        self.team_name = ""

        self.category_buttons = {"BAT": self.radioBat, "BWL": self.radioBow,
                                 "AR": self.radioAr, "WK": self.radioWk}
        self.category_counters = {"BAT": self.countBat, "BWL": self.countBow,
                                  "AR": self.countAr, "WK": self.countWk}

        self._load_players()
        self._connect_signals()
        self.set_team_controls_enabled(False)
        self.refresh_summary()

    # ----- setup -------------------------------------------------------------------------
    def _load_players(self):
        try:
            self.all_players = database.get_all_players()
        except sqlite3.Error as error:
            show_error(self, "Could not read the player database:\n%s" % error)

    def _connect_signals(self):
        self.actionNewTeam.triggered.connect(self.new_team)
        self.actionOpenTeam.triggered.connect(self.open_team)
        self.actionSaveTeam.triggered.connect(self.save_team)
        self.actionEvaluateTeam.triggered.connect(self.evaluate_team)
        for button in self.category_buttons.values():
            button.toggled.connect(self.show_players_of_category)
        self.listPlayers.itemDoubleClicked.connect(self.add_player)
        self.listSelected.itemDoubleClicked.connect(self.remove_player)

    def set_team_controls_enabled(self, enabled):
        for button in self.category_buttons.values():
            button.setEnabled(enabled)
        self.listPlayers.setEnabled(enabled)
        self.listSelected.setEnabled(enabled)

    # ----- helpers -----------------------------------------------------------------------
    def current_category(self):
        for category, button in self.category_buttons.items():
            if button.isChecked():
                return category
        return None

    def category_count(self, category):
        return sum(1 for p in self.selected_players if self.all_players[p][0] == category)

    def points_used(self):
        return sum(self.all_players[p][1] for p in self.selected_players)

    def refresh_summary(self):
        for category, label in self.category_counters.items():
            label.setText(str(self.category_count(category)))
        used = self.points_used()
        self.valuePointsUsed.setText(str(used))
        self.valuePointsAvailable.setText(str(TOTAL_POINTS - used))
        self.labelTeamName.setText(self.team_name)

    def refresh_selected_list(self):
        self.listSelected.clear()
        for player in self.selected_players:
            self.listSelected.addItem(player)

    def show_players_of_category(self):
        """Fill the left list with the not-yet-selected players of the chosen category."""
        self.listPlayers.clear()
        category = self.current_category()
        if category is None:
            return
        for player, (ctg, value) in self.all_players.items():
            if ctg == category and player not in self.selected_players:
                item = QtWidgets.QListWidgetItem("%s (%d)" % (player, value))
                item.setData(Qt.UserRole, player)
                self.listPlayers.addItem(item)

    def start_team(self, team_name, players):
        self.team_name = team_name
        self.selected_players = list(players)
        self.set_team_controls_enabled(True)
        self.refresh_selected_list()
        self.refresh_summary()
        self.radioBat.setChecked(True)
        self.show_players_of_category()

    # ----- selection rules ---------------------------------------------------------------
    def selection_error(self, player):
        """Return the message explaining why `player` cannot be added, or None if he can."""
        category, value = self.all_players[player]
        maximum, _minimum, label = CATEGORY_RULES[category]
        if len(self.selected_players) >= TEAM_SIZE:
            return "You can't select more than %d players." % TEAM_SIZE
        if self.category_count(category) >= maximum:
            if category == "WK":
                return "You can't select more than one wicket-keeper."
            return "You can't select more than %d %s." % (maximum, label)
        if value > TOTAL_POINTS - self.points_used():
            return "Not enough points available to select %s." % player
        return None

    def add_player(self, item):
        player = item.data(Qt.UserRole)
        error = self.selection_error(player)
        if error:
            show_warning(self, error)
            return
        self.selected_players.append(player)
        self.refresh_selected_list()
        self.show_players_of_category()
        self.refresh_summary()

    def remove_player(self, item):
        player = item.text()
        if player in self.selected_players:
            self.selected_players.remove(player)
        self.refresh_selected_list()
        self.show_players_of_category()
        self.refresh_summary()

    def team_validation_error(self):
        """Message describing why the current team cannot be saved (None when valid)."""
        if len(self.selected_players) != TEAM_SIZE:
            return "Your team needs exactly %d players (you have %d)." % (
                TEAM_SIZE, len(self.selected_players))
        for category, (_maximum, minimum, label) in CATEGORY_RULES.items():
            if self.category_count(category) < minimum:
                return "Your team needs at least %d %s." % (minimum, label)
        return None

    # ----- Manage Teams menu -------------------------------------------------------------
    def new_team(self):
        name, accepted = QtWidgets.QInputDialog.getText(self, "New Team", "Enter the name of the team:")
        name = name.strip()
        if not accepted:
            return
        if not name:
            show_warning(self, "Team name cannot be empty.")
            return
        if "," in name:
            show_warning(self, "Team name cannot contain a comma.")
            return
        self.start_team(name, [])

    def open_team(self):
        try:
            names = database.get_team_names()
        except sqlite3.Error as error:
            show_error(self, "Could not read saved teams:\n%s" % error)
            return
        if not names:
            show_info(self, "There are no saved teams yet.")
            return
        name, accepted = QtWidgets.QInputDialog.getItem(self, "Open Team", "Select a team:", names, 0, False)
        if not accepted:
            return
        try:
            team = database.get_team(name)
        except sqlite3.Error as error:
            show_error(self, "Could not open the team:\n%s" % error)
            return
        if team is None:
            show_error(self, "Team '%s' was not found." % name)
            return
        players, _value = team
        self.start_team(name, [p for p in players if p in self.all_players])

    def save_team(self):
        if not self.team_name:
            show_warning(self, "Create a new team (or open one) before saving.")
            return
        error = self.team_validation_error()
        if error:
            show_warning(self, error)
            return
        try:
            database.save_team(self.team_name, self.selected_players, self.points_used())
        except sqlite3.Error as db_error:
            show_error(self, "Could not save the team:\n%s" % db_error)
            return
        show_info(self, "Team '%s' saved." % self.team_name)

    def evaluate_team(self):
        try:
            dialog = EvaluateDialog(self)
        except sqlite3.Error as error:
            show_error(self, "Could not read teams/matches:\n%s" % error)
            return
        dialog.exec_()


class EvaluateDialog(QtWidgets.QDialog):
    """Pop-up that scores a saved team against one match."""

    TEAM_PLACEHOLDER = "Select Team"
    MATCH_PLACEHOLDER = "Select Match"

    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi(EVALUATE_UI, self)
        self.comboTeam.addItems([self.TEAM_PLACEHOLDER] + database.get_team_names())
        self.comboMatch.addItems([self.MATCH_PLACEHOLDER] + database.get_match_names())
        self.buttonCalculate.clicked.connect(self.calculate_score)
        # keep the two lists scrolled together
        self.listPlayers.verticalScrollBar().valueChanged.connect(self.listPoints.verticalScrollBar().setValue)
        self.listPoints.verticalScrollBar().valueChanged.connect(self.listPlayers.verticalScrollBar().setValue)

    def calculate_score(self):
        if self.comboTeam.currentIndex() <= 0 or self.comboMatch.currentIndex() <= 0:
            show_warning(self, "Please select a team and a match.")
            return
        try:
            team = database.get_team(self.comboTeam.currentText())
            if team is None:
                show_error(self, "The selected team was not found.")
                return
            players, _value = team
            match_name = self.comboMatch.currentText()
            self.listPlayers.clear()
            self.listPoints.clear()
            total = 0
            for player in players:
                points = scoring.player_points(database.get_match_record(match_name, player))
                total += points
                self.listPlayers.addItem(player)
                self.listPoints.addItem(str(points))
            self.labelTotal.setText(str(total))
        except sqlite3.Error as error:
            show_error(self, "Could not calculate the score:\n%s" % error)


def main():
    app = QtWidgets.QApplication(sys.argv)
    window = FantasyCricketWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
