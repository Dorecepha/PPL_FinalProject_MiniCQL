"""MIMIC-IV demo inputs and pinned DuckDB concepts needed for SIRS."""

from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

from duckdb import DuckDBPyConnection

from engine import Stay
from engine.windows import TimedValue


MIMIC_CODE_REVISION = "e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2"
DEMO_URL = "https://physionet.org/files/mimic-iv-demo/2.2/"
CONCEPT_URL = (
    "https://raw.githubusercontent.com/MIT-LCP/mimic-code/"
    f"{MIMIC_CODE_REVISION}/mimic-iv/concepts_duckdb/"
)

# SHA-256 digests from the PhysioNet 2.2 release manifest.
DEMO_FILES = {
    "icu/icustays.csv.gz": "e05e81aa52a3022e522b6832a898101a69b84e64c17bb344d819e458d5bc21b3",
    "icu/chartevents.csv.gz": "90f096ad3db847ed1aaec073f8d86053c51fea7b616d3b046410e030f083d560",
    "hosp/labevents.csv.gz": "d51a4cf1ea63245abe7d544b0d50a928e9ee2ec5eb9a5ce85500aed0bd6c6dfc",
}

CONCEPT_FILES = (
    "measurement/vitalsign.sql",
    "measurement/bg.sql",
    "measurement/complete_blood_count.sql",
    "measurement/blood_differential.sql",
    "measurement/chemistry.sql",
    "measurement/coagulation.sql",
    "measurement/enzyme.sql",
    "firstday/first_day_vitalsign.sql",
    "firstday/first_day_bg_art.sql",
    "firstday/first_day_lab.sql",
    "score/sirs.sql",
)

_RAW_TABLES = (
    ("mimiciv_icu.icustays", "icu/icustays.csv.gz",
     "{'subject_id': 'BIGINT', 'hadm_id': 'BIGINT', 'stay_id': 'BIGINT', 'intime': 'TIMESTAMP'}"),
    ("mimiciv_icu.chartevents", "icu/chartevents.csv.gz",
     "{'subject_id': 'BIGINT', 'stay_id': 'BIGINT', 'itemid': 'BIGINT', "
     "'charttime': 'TIMESTAMP', 'valuenum': 'DOUBLE', 'value': 'VARCHAR'}"),
    ("mimiciv_hosp.labevents", "hosp/labevents.csv.gz",
     "{'subject_id': 'BIGINT', 'specimen_id': 'BIGINT', 'itemid': 'BIGINT', "
     "'charttime': 'TIMESTAMP', 'valuenum': 'DOUBLE', 'value': 'VARCHAR'}"),
)


def _fetch_file(url: str, destination: Path, digest: str | None = None) -> None:
    if destination.is_file():
        if digest and sha256(destination.read_bytes()).hexdigest() != digest:
            raise ValueError(f"checksum mismatch for existing file {destination}")
        return
    with urlopen(url, timeout=60) as response:
        contents = response.read()
    if digest and sha256(contents).hexdigest() != digest:
        raise ValueError(f"checksum mismatch for {url}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=destination.parent, delete=False) as temporary:
        temp_path = Path(temporary.name)
        try:
            temporary.write(contents)
        except BaseException:
            temporary.close()
            temp_path.unlink(missing_ok=True)
            raise
    try:
        temp_path.replace(destination)
    finally:
        temp_path.unlink(missing_ok=True)


def download_inputs(demo_root: Path, concept_root: Path) -> None:
    """Cache the three public CSVs and their pinned reference SQL."""
    for relative, digest in DEMO_FILES.items():
        _fetch_file(DEMO_URL + relative, demo_root / relative, digest)
    for relative in CONCEPT_FILES:
        _fetch_file(CONCEPT_URL + relative, concept_root / relative)


def load_raw_tables(conn: DuckDBPyConnection, demo_root: Path) -> None:
    """Load the SIRS source tables after checking that all paths exist."""
    for _, relative, _ in _RAW_TABLES:
        path = demo_root / relative
        if not path.is_file():
            raise FileNotFoundError(path)
    conn.execute("begin transaction")
    try:
        conn.execute("create schema if not exists mimiciv_icu")
        conn.execute("create schema if not exists mimiciv_hosp")
        for table, relative, types in _RAW_TABLES:
            conn.execute(
                f"create or replace table {table} as "
                f"select * from read_csv(?, header=true, types={types})",
                [str(demo_root / relative)],
            )
        conn.execute("commit")
    except BaseException:
        conn.execute("rollback")
        raise


def build_reference(conn: DuckDBPyConnection, concept_root: Path) -> None:
    """Run the upstream DuckDB concept files in dependency order."""
    queries = [(concept_root / relative).read_text(encoding="utf-8") for relative in CONCEPT_FILES]
    conn.execute("begin transaction")
    try:
        conn.execute("create schema if not exists mimiciv_derived")
        for query in queries:
            conn.execute(query)
        conn.execute("commit")
    except BaseException:
        conn.execute("rollback")
        raise


def read_sirs_stays(conn: DuckDBPyConnection) -> list[Stay]:
    """Read normalized timed measurements, before upstream windowing or scoring."""
    vitals: dict[int, dict[str, list[TimedValue]]] = defaultdict(lambda: defaultdict(list))
    labs: dict[int, dict[str, list[TimedValue]]] = defaultdict(lambda: defaultdict(list))
    for stay, time, temp, hr, resp in conn.execute(
        "select stay_id, charttime, temperature, heart_rate, resp_rate from mimiciv_derived.vitalsign"
    ).fetchall():
        for name, value in (("temp", temp), ("hr", hr), ("resp", resp)):
            if time is not None and value is not None:
                vitals[stay][name].append((time, Decimal(str(value))))

    sources = (
        ("paco2", "select subject_id, charttime, pco2 from mimiciv_derived.bg where specimen = 'ART.'"),
        ("wbc", "select subject_id, charttime, wbc from mimiciv_derived.complete_blood_count"),
        ("bands", "select subject_id, charttime, bands from mimiciv_derived.blood_differential"),
    )
    for name, query in sources:
        for subject, time, value in conn.execute(query).fetchall():
            if time is not None and value is not None:
                labs[subject][name].append((time, Decimal(str(value))))

    return [
        Stay(str(subject), str(stay), {}, series={**vitals[stay], **labs[subject]},
             anchors={"icu_admission": time} if time is not None else {})
        for subject, stay, time in conn.execute(
            "select subject_id, stay_id, intime from mimiciv_icu.icustays order by stay_id"
        ).fetchall()
    ]
