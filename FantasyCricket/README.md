# Fantasy Cricket (Python + PyQt5 + SQLite)

## Run
    pip install -r requirements.txt
    python create_database.py      # optional - rebuilds fantasy_cricket.db
    python fantasy_cricket.py

## Files
- fantasy_cricket.py  - main application (menu actions, selection rules, evaluate pop-up)
- fantasy_cricket.ui  - main window layout (Qt Designer format)
- evaluate_dialog.ui  - "Evaluate the Performance of your Fantasy Team" pop-up
- database.py / create_database.py / fantasy_cricket.db - tables `match`, `stats`, `teams`
- scoring.py          - batting / bowling / fielding point rules from the problem statement
- test_app.py         - headless self-test (`QT_QPA_PLATFORM=offscreen python test_app.py`)

## Game rules
- 1000 points to spend; exactly 11 players to save a team.
- Max: 5 BAT, 5 BOW, 3 AR, 1 WK. Min to save: 3 BAT, 3 BOW, 1 AR, 1 WK.
- Manage Teams: NEW (asks team name) / OPEN / SAVE / EVALUATE.
- Double-click a left-list player to add; double-click a right-list player to remove.

## Notes
- `match` has one extra leading column, `matchname`, so several matches can be stored.
  Match1 is the data given in the problem statement; Match2-Match6 are generated sample data.
- Player stats/values/categories are copied exactly from the problem statement.
