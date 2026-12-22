import csv
import duckdb
import pytest
from pipeline.ingest import load

def test_reconcile_and_set_aside(tmp_path):
	source = tmp_path / "source"
	source.mkdir()
	for i in range(12):
		(source / f"{i:02}.csv").write_text("a,b\nx,y\nbad\n", encoding="utf-8")
	db, log = tmp_path / "raw.duckdb", tmp_path / "log.csv"
	load(source, db, log)
	conn = duckdb.connect(str(db), read_only=True)
	assert conn.execute("SELECT count(*) FROM raw_transactions").fetchone()[0] == 12
	assert conn.execute("SELECT count(*) FROM raw_set_aside").fetchone()[0] == 12
	assert set(conn.execute("SELECT a, b FROM raw_transactions").fetchall()) == {("x", "y")}
	conn.close()
	with log.open(newline="", encoding="utf-8") as stream:
		rows = list(csv.DictReader(stream))
	assert len(rows) == 12
	assert all(r["difference"] == "0" for r in rows)
	assert all(r["sha256_before"] == r["sha256_after"] for r in rows)
	with pytest.raises(FileExistsError):
		load(source, db, log)
