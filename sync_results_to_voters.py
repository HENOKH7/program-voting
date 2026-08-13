import random
import sqlite3
from pathlib import Path

DB_PATH = Path(r'c:\Users\MSI_PKY\OneDrive\Desktop\PROGRAM VOTING\db.sqlite3')
SEED = 20260814


def main() -> None:
    random.seed(SEED)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    candidate_rows = cur.execute(
        'SELECT id, nomor_urut, nama FROM voting_kandidat ORDER BY nomor_urut'
    ).fetchall()
    if not candidate_rows:
        raise SystemExit('Tidak ada kandidat yang ditemukan.')

    candidate_ids = [row[0] for row in candidate_rows]
    total_voters = cur.execute(
        'SELECT COUNT(*) FROM voting_pemilih WHERE sudah_memilih = 1'
    ).fetchone()[0]

    cur.execute('UPDATE voting_kandidat SET jumlah_suara = 0')
    for _ in range(total_voters):
        chosen_id = random.choice(candidate_ids)
        cur.execute(
            'UPDATE voting_kandidat SET jumlah_suara = jumlah_suara + 1 WHERE id = ?',
            (chosen_id,)
        )

    conn.commit()

    totals = cur.execute(
        'SELECT nomor_urut, nama, jumlah_suara FROM voting_kandidat ORDER BY nomor_urut'
    ).fetchall()
    total_votes = cur.execute(
        'SELECT COALESCE(SUM(jumlah_suara), 0) FROM voting_kandidat'
    ).fetchone()[0]

    print(f'total_voters={total_voters}')
    print(f'total_votes={total_votes}')
    print(f'candidate_totals={totals}')
    conn.close()


if __name__ == '__main__':
    main()
