"""Load a private CSV batch into a fresh DuckDB and reconcile it."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import duckdb

def sha256(path):
	return hashlib.sha256(path.read_bytes()).hexdigest()

def load(source, database, log):
	files = sorted(source.glob("*.csv"))
	if len(files) != 12:
		raise ValueError("Expected exactly 12 CSV files")
	if database.exists() or log.exists():
		raise FileExistsError("Use new database and log paths")
	before = {p.name: sha256(p) for p in files}
	with files[0].open(encoding="utf-8-sig", newline="") as stream:
		header = next(csv.reader(stream, strict=True))
	if not header or len(set(h.lower() for h in header)) != len(header):
		raise ValueError("Empty or duplicate headers")
	if {"source_file", "source_row"} & {h.lower() for h in header}:
		raise ValueError("Header conflicts with provenance columns")
	columns = ", ".join('"' + h.replace('"', '""') + '" VARCHAR' for h in header)
	placeholders = ",".join("?" for _ in range(len(header) + 2))
	conn = duckdb.connect(str(database))
	results = []
	try:
		conn.execute("BEGIN TRANSACTION")
		conn.execute("CREATE TABLE raw_transactions (source_file VARCHAR, source_row BIGINT, " + columns + ")")
		conn.execute("CREATE TABLE raw_set_aside (source_file VARCHAR, source_row BIGINT, fields_json VARCHAR)")
		for path in files:
			with path.open(encoding="utf-8-sig", newline="") as stream:
				rows = list(csv.reader(stream, strict=True))
			if not rows or rows[0] != header:
				raise ValueError("Header mismatch")
			good = [(path.name, i, *r) for i, r in enumerate(rows[1:], 1) if len(r) == len(header)]
			bad = [(path.name, i, json.dumps(r, ensure_ascii=False)) for i, r in enumerate(rows[1:], 1) if len(r) != len(header)]
			if good:
				conn.executemany("INSERT INTO raw_transactions VALUES (" + placeholders + ")", good)
			if bad:
				conn.executemany("INSERT INTO raw_set_aside VALUES (?, ?, ?)", bad)
			loaded = conn.execute("SELECT count(*) FROM raw_transactions WHERE source_file = ?", [path.name]).fetchone()[0]
			aside = conn.execute("SELECT count(*) FROM raw_set_aside WHERE source_file = ?", [path.name]).fetchone()[0]
			difference = len(rows) - 1 - loaded - aside
			after = sha256(path)
			if difference or after != before[path.name]:
				raise RuntimeError("Reconciliation failed")
			results.append([path.name, len(rows)-1, loaded, aside, difference, before[path.name], after])
		if any(sha256(p) != before[p.name] for p in files):
			raise RuntimeError("Source changed during load")
		conn.execute("COMMIT")
	except BaseException:
		conn.execute("ROLLBACK")
		raise
	finally:
		conn.close()
	with log.open("x", encoding="utf-8", newline="") as out:
		writer = csv.writer(out)
		writer.writerow(["source_file", "source_count", "raw_count", "set_aside_count", "difference", "sha256_before", "sha256_after"])
		writer.writerows(results)

if __name__ == "__main__":
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("source", type=Path)
	parser.add_argument("database", type=Path)
	parser.add_argument("log", type=Path)
	args = parser.parse_args()
	if args.database.resolve() == args.log.resolve():
		parser.error("Database and log paths must be different")
	load(args.source, args.database, args.log)
