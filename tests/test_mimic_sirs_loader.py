from datetime import datetime
from decimal import Decimal
from gzip import open as gzip_open

import duckdb
import pytest

from data.mimic_sirs import build_reference, load_raw_tables, read_sirs_stays, verify_demo_files


@pytest.fixture
def connection():
    with duckdb.connect(":memory:") as conn:
        yield conn


def test_load_raw_tables_reads_gzip_and_preserves_numeric_and_text_columns(connection, tmp_path):
    files = {
        "icu/icustays.csv.gz": (
            "subject_id,hadm_id,stay_id,intime\n1,10,20,2150-01-01 00:00:00\n"
        ),
        "icu/chartevents.csv.gz": (
            "subject_id,stay_id,itemid,charttime,valuenum,value\n"
            '1,20,220045,2150-01-01 00:00:00,102.5,"text, with comma"\n'
        ),
        "hosp/labevents.csv.gz": (
            "subject_id,specimen_id,itemid,charttime,valuenum,value\n"
            "1,1,52033,2150-01-01 00:00:00,,ART.\n"
        ),
    }
    for name, content in files.items():
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True)
        with gzip_open(path, "wt", encoding="utf-8") as handle:
            handle.write(content)

    load_raw_tables(connection, tmp_path)
    assert connection.execute("select stay_id, intime from mimiciv_icu.icustays").fetchall() == [
        (20, datetime(2150, 1, 1))
    ]
    assert connection.execute(
        "select valuenum, value from mimiciv_icu.chartevents"
    ).fetchall() == [(102.5, "text, with comma")]
    assert connection.execute("select valuenum, value from mimiciv_hosp.labevents").fetchall() == [
        (None, "ART.")
    ]


def test_read_sirs_stays_keeps_stay_vitals_and_subject_labs_separate(connection):
    connection.execute("""
        create schema mimiciv_icu;
        create schema mimiciv_derived;
        create table mimiciv_icu.icustays (subject_id int, stay_id int, intime timestamp);
        insert into mimiciv_icu.icustays values
          (1, 10, '2150-01-01'), (1, 11, '2150-01-02'), (2, 12, '2150-01-01');
        create table mimiciv_derived.vitalsign (
          stay_id int, charttime timestamp, temperature double, heart_rate double, resp_rate double
        );
        insert into mimiciv_derived.vitalsign values
          (10, '2150-01-02', 39.0, null, null), (10, '2150-01-01', 37.2, 104, null);
        create table mimiciv_derived.bg (subject_id int, charttime timestamp, pco2 double, specimen varchar);
        insert into mimiciv_derived.bg values
          (1, '2150-01-01', 30, 'ART.'), (1, '2150-01-01', 25, 'VEN.');
        create table mimiciv_derived.complete_blood_count (
          subject_id int, charttime timestamp, wbc double
        );
        insert into mimiciv_derived.complete_blood_count values (1, '2150-01-01', 8);
        create table mimiciv_derived.blood_differential (
          subject_id int, charttime timestamp, bands double
        );
        insert into mimiciv_derived.blood_differential values (1, '2150-01-01', 12);
    """)
    first, second, empty = read_sirs_stays(connection)
    assert [stay.stay for stay in (first, second, empty)] == ["10", "11", "12"]
    time = datetime(2150, 1, 1)
    assert first.series == {
        "temp": [(time, Decimal("37.2")), (datetime(2150, 1, 2), Decimal("39"))],
        "hr": [(time, Decimal("104"))],
        "paco2": [(time, Decimal("30"))], "wbc": [(time, Decimal("8"))],
        "bands": [(time, Decimal("12"))],
    }
    assert second.series == {name: first.series[name] for name in ("paco2", "wbc", "bands")}
    assert empty.series == {}
    assert second.anchors == {"icu_admission": datetime(2150, 1, 2)}


def test_build_reference_checks_cached_sql_before_executing(connection, tmp_path):
    source = tmp_path / "measurement" / "vitalsign.sql"
    source.parent.mkdir()
    source.write_text("create table modified_sql (id int);", encoding="utf-8")
    with pytest.raises(ValueError, match="checksum mismatch.*vitalsign.sql"):
        build_reference(connection, tmp_path)
    assert connection.execute(
        "select count(*) from information_schema.tables where table_name = 'modified_sql'"
    ).fetchone() == (0,)


def test_offline_demo_verification_rejects_a_reduced_stay_roster(tmp_path):
    source = tmp_path / "icu" / "icustays.csv.gz"
    source.parent.mkdir()
    with gzip_open(source, "wt", encoding="utf-8") as handle:
        handle.write("subject_id,hadm_id,stay_id,intime\n1,10,20,2150-01-01 00:00:00\n")
    with pytest.raises(ValueError, match="checksum mismatch.*icustays.csv.gz"):
        verify_demo_files(tmp_path)
