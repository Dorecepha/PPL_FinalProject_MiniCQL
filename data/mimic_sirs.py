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

# Hash the raw DuckDB concept files at MIMIC_CODE_REVISION in dependency order.
CONCEPT_FILES = {
    "measurement/vitalsign.sql": "0d28672f3a1081cd81a5e7f1a7d0413fc8e4ecc8cac9146e93222789ef0d8900",
    "measurement/bg.sql": "4b577c08f5c7d72d45da08a5ef16c7aa07fba4b13af5af14e665be6ae2511f52",
    "measurement/complete_blood_count.sql": "d5de5c0f8df5d58a726526811240bb13bf775f1319acf1da24df14368995001a",
    "measurement/blood_differential.sql": "8ba701be5d2d751e8b911c11542a3042622eeeb94ad42d9dbb9c1b93c6789f2a",
    "measurement/chemistry.sql": "b3702e5b85ec1116e0013e0ba646291ae7d9e5a95e94125ef407c80895d0a513",
    "measurement/coagulation.sql": "cfba9feeb2619e17dd73ddba46d584b34ed27ef6948e77be17ec11311dd57ee7",
    "measurement/enzyme.sql": "19372275662b2330963902cc19dd96b295d61d4db7145de52f7ee36ac9fdd927",
    "firstday/first_day_vitalsign.sql": "432b55a76286843cdcccc50efbf18e6af2f40bdc8ea49f293ec36f0f4b18f46e",
    "firstday/first_day_bg_art.sql": "f02c45c374a47a5517e53b9ad6f934f74de6ac1fe30769f4d7a565258265027f",
    "firstday/first_day_lab.sql": "1166d567e3773389136bf95bb2951a6cdce8a65f69adc7260ae2b2d9098561d0",
    "score/sirs.sql": "56254d4b480b4209b4caa60c1b5d174e081406ddbd2fc389a34ace694245632b",
}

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


def _check_digest(contents: bytes, path: Path, digest: str) -> None:
    if sha256(contents).hexdigest() != digest:
        raise ValueError(f"checksum mismatch for {path}")


def _fetch_file(url: str, destination: Path, digest: str) -> None:
    if destination.is_file():
        _check_digest(destination.read_bytes(), destination, digest)
        return
    with urlopen(url, timeout=60) as response:
        contents = response.read()
    _check_digest(contents, destination, digest)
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


def download_inputs(
    demo_root: Path, concept_root: Path, *, demo_files=DEMO_FILES, concept_files=CONCEPT_FILES,
) -> None:
    """Cache public CSVs and their pinned reference SQL."""
    for relative, digest in demo_files.items():
        _fetch_file(DEMO_URL + relative, demo_root / relative, digest)
    for relative, digest in concept_files.items():
        _fetch_file(CONCEPT_URL + relative, concept_root / relative, digest)


def verify_demo_files(demo_root: Path, *, demo_files=DEMO_FILES) -> None:
    """Verify the exact demo release before reporting certified evidence."""
    for relative, digest in demo_files.items():
        path = demo_root / relative
        _check_digest(path.read_bytes(), path, digest)


def load_raw_tables(conn: DuckDBPyConnection, demo_root: Path, *, additional_tables=()) -> None:
    """Load the shared source tables and any additional concept dependencies."""
    tables = (*_RAW_TABLES, *additional_tables)
    for _, relative, _ in tables:
        path = demo_root / relative
        if not path.is_file():
            raise FileNotFoundError(path)
    conn.execute("begin transaction")
    try:
        conn.execute("create schema if not exists mimiciv_icu")
        conn.execute("create schema if not exists mimiciv_hosp")
        for table, relative, types in tables:
            conn.execute(
                f"create or replace table {table} as "
                f"select * from read_csv(?, header=true, types={types})",
                [str(demo_root / relative)],
            )
        conn.execute("commit")
    except BaseException:
        conn.execute("rollback")
        raise


def build_reference(conn: DuckDBPyConnection, concept_root: Path, *, concept_files=CONCEPT_FILES) -> None:
    """Run the upstream DuckDB concept files in dependency order."""
    queries = []
    for relative, digest in concept_files.items():
        path = concept_root / relative
        contents = path.read_bytes()
        _check_digest(contents, path, digest)
        queries.append(contents.decode("utf-8"))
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

    for series in (*vitals.values(), *labs.values()):
        for points in series.values():
            points.sort(key=lambda point: point[0])

    return [
        Stay(str(subject), str(stay), {}, series={**vitals[stay], **labs[subject]},
             anchors={"icu_admission": time} if time is not None else {})
        for subject, stay, time in conn.execute(
            "select subject_id, stay_id, intime from mimiciv_icu.icustays order by stay_id"
        ).fetchall()
    ]
