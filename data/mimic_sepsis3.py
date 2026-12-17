"""Pinned source dependencies for the public MIMIC-IV demo Sepsis-3 comparison."""

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from duckdb import DuckDBPyConnection

from data import mimic_sirs
from engine.sepsis3 import InfectionEpisode, SofaHour


DEMO_FILES = {
    **mimic_sirs.DEMO_FILES,
    "hosp/microbiologyevents.csv.gz": "fa462443cc5777ebf9d833f71c67f2a89b4a074eb376320da70bed220e918ad4",
    "hosp/prescriptions.csv.gz": "33c392ba5b9299b08eca0a61911ba106f0aebdba26ed31b856bb9ffd49fe3654",
    "icu/inputevents.csv.gz": "69597dca47e554e16645ca505167e9f39b07c1724e915ba54ccfb40f5fa0078a",
    "icu/outputevents.csv.gz": "3bcf68adaa11070d6c24e13d4bfaaf718606cd33b0df7f28e0de240c357a869e",
}

SOFA_SQL = "score/sofa.sql"
CONCEPT_FILES = {
    path: mimic_sirs.CONCEPT_FILES[path]
    for path in (
        "measurement/bg.sql", "measurement/chemistry.sql",
        "measurement/complete_blood_count.sql", "measurement/enzyme.sql",
        "measurement/vitalsign.sql",
    )
}
CONCEPT_FILES.update({
    "medication/dobutamine.sql": "f514b7e2ade37032e98c51ba82bf592244d1f1d5384b63b541d455f957b33df0",
    "medication/dopamine.sql": "75284fe0209c7a19b0c859d11d2658e56385430bad38c9aaa75174667ea861ec",
    "medication/epinephrine.sql": "b021cd639961440438faa0e0573363b35be10f3c2b9c8da041b79e1431d470a0",
    "measurement/gcs.sql": "ebea0def4a33a76ce18ea172a2187e0f25a97dac47f65c744d0e8c8672e72c34",
    "demographics/icustay_times.sql": "8d13e38fac6cd0b106e025b0bedadd1069b2c6728b4b919e4a2ae8a21e783451",
    "demographics/icustay_hourly.sql": "81455a58f9a4b9abfee9bdeaa0b4bd5f8fbd9169e646027301d884ac29688df4",
    "medication/norepinephrine.sql": "4085001f87dcdeeccde5877eb0dd3cc9718c7a8aab2bb57c2a6ab41c063ffabd",
    "measurement/urine_output.sql": "9b9c5fd0fa1ae9cf676868bd7f1c6b248c57613e9874dc38dc2951f7db94231a",
    "demographics/weight_durations.sql": "b9c4cf351b3b8e7e671ffab70c3b163ffb6e23bee1ec45b252ac177c85812205",
    "measurement/urine_output_rate.sql": "70a70f6014ef701feed8e474ecae39e344511dcac621044daf3d8999febdb100",
    "measurement/oxygen_delivery.sql": "1711e59b7feebfab31647667cf79c4383fafaee02eaa6153ad8578cd54068165",
    "measurement/ventilator_setting.sql": "9528bc6180a9ef2a559298eb3be7b1e485db874711eafa5f25380d484b2e51a7",
    "treatment/ventilation.sql": "2100128a7e2613102ba8ef6dc628c4f52669911550327f378fc33cb169de3a9d",
    SOFA_SQL: "35543af4d55720e15e9da6e410f33fb1208a10b9c11879fc7e2a18f1f38af6f5",
    "medication/antibiotic.sql": "1b2f97d6069ceb650690ce64b3e88371ac8274e296f8785f36f77d1faf084034",
    "sepsis/suspicion_of_infection.sql": "4f0990791396624b4f6e70eaf1c59f1cf8ed194c3839cd3472c12d419cc97088",
    "sepsis/sepsis3.sql": "3ba6b0f7008faab62fddb2f4b2a73b818330ed7afa268b4e6480ab03335882cd",
})

_ADDITIONAL_TABLES = (
    ("mimiciv_hosp.microbiologyevents", "hosp/microbiologyevents.csv.gz",
     "{'subject_id': 'BIGINT', 'hadm_id': 'BIGINT', 'micro_specimen_id': 'BIGINT', "
     "'chartdate': 'DATE', 'charttime': 'TIMESTAMP'}"),
    ("mimiciv_hosp.prescriptions", "hosp/prescriptions.csv.gz",
     "{'subject_id': 'BIGINT', 'hadm_id': 'BIGINT', 'starttime': 'TIMESTAMP', 'stoptime': 'TIMESTAMP'}"),
    ("mimiciv_icu.inputevents", "icu/inputevents.csv.gz",
     "{'stay_id': 'BIGINT', 'itemid': 'BIGINT', 'starttime': 'TIMESTAMP', 'endtime': 'TIMESTAMP', "
     "'rate': 'DOUBLE', 'amount': 'DOUBLE'}"),
    ("mimiciv_icu.outputevents", "icu/outputevents.csv.gz",
     "{'stay_id': 'BIGINT', 'itemid': 'BIGINT', 'charttime': 'TIMESTAMP', 'value': 'DOUBLE'}"),
)


SOFA_COLUMNS = {
    "pf_supported": "pao2fio2ratio_vent",
    "pf_unsupported": "pao2fio2ratio_novent",
    "platelets": "platelet_min",
    "bilirubin": "bilirubin_max",
    "map_min": "meanbp_min",
    "dopamine": "rate_dopamine",
    "dobutamine": "rate_dobutamine",
    "epinephrine": "rate_epinephrine",
    "norepinephrine": "rate_norepinephrine",
    "gcs": "gcs_min",
    "creatinine": "creatinine_max",
    "urine_output": "uo_24hr",
}


@dataclass(frozen=True, slots=True)
class DemoStay:
    patient: str
    stay: str
    first_icu_hour: datetime
    hours: list[SofaHour]
    episodes: list[InfectionEpisode]


def prepare_reference(
    conn: DuckDBPyConnection, demo_root: Path, concept_root: Path, *, download: bool = False,
) -> None:
    """Verify the source files and execute the unmodified upstream SQL."""
    if download:
        mimic_sirs.download_inputs(demo_root, concept_root, demo_files=DEMO_FILES, concept_files=CONCEPT_FILES)
    mimic_sirs.verify_demo_files(demo_root, demo_files=DEMO_FILES)
    mimic_sirs.load_raw_tables(conn, demo_root, additional_tables=_ADDITIONAL_TABLES)
    mimic_sirs.build_reference(conn, concept_root, concept_files=CONCEPT_FILES)


def read_demo_stays(conn: DuckDBPyConnection, concept_root: Path) -> list[DemoStay]:
    """Read upstream hourly measurements and paired episodes before scoring."""
    path = concept_root / SOFA_SQL
    contents = path.read_bytes()
    mimic_sirs._check_digest(contents, path, CONCEPT_FILES[SOFA_SQL])
    _, _, with_clause = contents.decode("utf-8").partition("CREATE TABLE mimiciv_derived.sofa AS")
    upstream, boundary, _ = with_clause.partition("), scorecalc AS (")
    if not boundary:
        raise ValueError("could not locate the pinned SOFA measurement projection")

    columns = ", ".join(SOFA_COLUMNS.values())
    rows = conn.execute(f"{upstream}) SELECT stay_id, hr, endtime, {columns} FROM scorecomp")
    hours = defaultdict(list)
    first_hours = {}
    for stay, hour, end, *measurements in rows.fetchall():
        hours[stay].append(SofaHour(end, {
            name: None if value is None else Decimal(str(value))
            for name, value in zip(SOFA_COLUMNS, measurements, strict=True)
        }))
        if hour == 0:
            first_hours[stay] = end

    episodes = defaultdict(list)
    for stay, suspected, suspicion, antibiotic, culture in conn.execute(
        "select stay_id, cast(suspected_infection as boolean), suspected_infection_time, "
        "antibiotic_time, culture_time from mimiciv_derived.suspicion_of_infection "
        "where stay_id is not null"
    ).fetchall():
        episodes[stay].append(InfectionEpisode(suspected, suspicion, antibiotic, culture))

    cases = []
    for patient, stay in conn.execute(
        "select subject_id, stay_id from mimiciv_icu.icustays order by stay_id"
    ).fetchall():
        if stay not in first_hours:
            raise ValueError(f"demo stay {stay} has no hour-zero label")
        cases.append(DemoStay(str(patient), str(stay), first_hours[stay], hours[stay], episodes[stay]))
    return cases
