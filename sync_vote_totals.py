import random
import sqlite3
from pathlib import Path

DB_PATH = Path(r'c:\Users\MSI_PKY\OneDrive\Desktop\PROGRAM VOTING\db.sqlite3')
RANDOM_SEED = 20260814


def main() -> None:
    random.seed(RANDOM_SEED)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    candidate_ids = [row[0] for row in cur.execute('SELECT id FROM voting_kandidat ORDER BY nomor_urut').fetchall()]
    if not candidate_ids:
        raise SystemExit('No candidates found')

    total_voted = cur.execute('SELECT COUNT(*) FROM voting_pemilih WHERE sudah_memilih = 1').fetchone()[0]

    cur.execute('UPDATE voting_kandidat SET jumlah_suara = 0')
    for _ in range(total_voted):
        cur.execute('UPDATE voting_kandidat SET jumlah_suara = jumlah_suara + 1 WHERE id = ?', (random.choice(candidate_ids),))

    conn.commit()

    print(f'total_voted={total_voted}')
    print(f'new_sum={cur.execute("SELECT COALESCE(SUM(jumlah_suara), 0) FROM voting_kandidat").fetchone()[0]}')
    print(cur.execute('SELECT nomor_urut, nama, jumlah_suara FROM voting_kandidat ORDER BY nomor_urut').fetchall())
    conn.close()


if __name__ == '__main__':
    main()
