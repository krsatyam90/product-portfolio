from pathlib import Path
import sqlite3
rows=sqlite3.connect(':memory:').execute(Path(__file__).with_name('metrics.sql').read_text()).fetchall()
assert rows==[('control',3,1,0,333.3),('variant',3,0,2,0.0)]
print(rows)
