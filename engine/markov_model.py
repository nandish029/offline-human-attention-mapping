from database.queries import execute_write, execute_read
from config.settings import STATES

class MarkovModel:
    def __init__(self, user_id, mode):
        self.user_id = user_id
        self.mode = mode
        self.matrix = {frm: {to: 0 for to in STATES} for frm in STATES}
        self.load_historical()

    def load_historical(self):
        rows = execute_read("SELECT from_state, to_state, count FROM transitions WHERE user_id=? AND mode=?", 
                            (self.user_id, self.mode))
        for r in rows:
            if r["from_state"] in STATES and r["to_state"] in STATES:
                self.matrix[r["from_state"]][r["to_state"]] += r["count"]

    def update_transition(self, from_state, to_state):
        if not from_state or not to_state: return
        self.matrix[from_state][to_state] += 1
        
        # Upsert in DB
        existing = execute_read("SELECT id FROM transitions WHERE user_id=? AND mode=? AND from_state=? AND to_state=?",
                                (self.user_id, self.mode, from_state, to_state), True)
        if existing:
            execute_write("UPDATE transitions SET count = count + 1 WHERE id=?", (existing["id"],))
        else:
            execute_write("INSERT INTO transitions (user_id, mode, from_state, to_state, count) VALUES (?, ?, ?, ?, ?)",
                          (self.user_id, self.mode, from_state, to_state, 1))

    def get_probability(self, from_state, to_state):
        total = sum(self.matrix[from_state].values())
        if total == 0: return 0.0
        return self.matrix[from_state][to_state] / total