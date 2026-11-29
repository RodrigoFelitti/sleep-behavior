import argparse
import json
from pathlib import Path

import pandas as pd
from fhir.resources.bundle import Bundle, BundleEntry
from fhir.resources.observation import Observation
from fhir.resources.patient import Patient
from fhir.resources.questionnaireresponse import (
    QuestionnaireResponse,
    QuestionnaireResponseItem,
    QuestionnaireResponseItemAnswer,
)

ROOT = Path(__file__).resolve().parent.parent
PATIENT_ID = "patient-1"
PATIENT_REF = f"Patient/{PATIENT_ID}"

LOINC = "http://loinc.org"
UCUM = "http://unitsofmeasure.org"
QUESTIONNAIRE_URL = "http://sleep-behavior-tracker/Questionnaire/daily-self-report"

#one Observation per watch feature: (csv column, LOINC code, display, unit, UCUM code)
OBSERVATIONS = [
    ("Sleep Duration", "93832-4", "Sleep duration", "h", "h"),
    ("Heart Rate", "8867-4", "Heart rate", "beats/min", "/min"),
    ("Daily Steps", "55423-8", "Number of steps in 24 hour", "steps", "{steps}"),
]

#self-report fields that become questionnaire items: (column, text, answer type)
QUESTIONNAIRE_ITEMS = [
    ("caffeine_cups", "Caffeinated drinks", "integer"),
    ("alcohol_drinks", "Alcoholic drinks", "integer"),
    ("last_meal_time", "Time of last meal", "string"),
    ("screen_time_before_bed_min", "Screen time before bed (min)", "integer"),
    ("physical_activity_min", "Physical activity (min)", "integer"),
    ("stress_1_5", "Perceived stress (1-5)", "integer"),
    ("planned_bedtime", "Planned bedtime", "string"),
    ("actual_bedtime", "Actual bedtime", "string"),
    ("subjective_sleep_1_5", "Subjective sleep quality (1-5)", "integer"),
]


def build_patient():
    return Patient(id=PATIENT_ID, active=True)


def build_observation(date, value, loinc_code, text, unit, ucum_code):
    return Observation(
        status="final",
        code={"coding": [{"system": LOINC, "code": loinc_code, "display": text}]},
        subject={"reference": PATIENT_REF},
        effectiveDateTime=date,
        valueQuantity={"value": float(value), "unit": unit, "system": UCUM, "code": ucum_code},
    )


def build_answer(raw_value, answer_type):
    if answer_type == "integer":
        return QuestionnaireResponseItemAnswer(valueInteger=int(raw_value))
    return QuestionnaireResponseItemAnswer(valueString=str(raw_value))


def build_questionnaire_response(row):
    items = []
    for column, text, answer_type in QUESTIONNAIRE_ITEMS:
        value = row[column]
        if pd.isna(value):
            continue
        items.append(QuestionnaireResponseItem(
            linkId=column,
            text=text,
            answer=[build_answer(value, answer_type)],
        ))
    #FHIR dateTime needs a timezone offset and the self-report stores local time without one
    authored = str(row["filled_at"])
    if "T" in authored and "+" not in authored:
        authored = f"{authored}-03:00"
    return QuestionnaireResponse(
        status="completed",
        questionnaire=QUESTIONNAIRE_URL,
        subject={"reference": PATIENT_REF},
        authored=authored,
        item=items,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wearable", "-w", type=Path, default=ROOT / "data" / "personal" / "wearable_nights.csv")
    ap.add_argument("--self-report", "-s", type=Path, default=ROOT / "data" / "personal" / "self_report.csv")
    ap.add_argument("--out", "-o", type=Path, default=ROOT / "fhir" / "bundle.json")
    args = ap.parse_args()

    wearable = pd.read_csv(args.wearable)
    self_report = pd.read_csv(args.self_report)

    resources = [build_patient()]

    for _, night in wearable.iterrows():
        for column, loinc_code, text, unit, ucum_code in OBSERVATIONS:
            value = night[column]
            if pd.isna(value):
                continue
            resources.append(build_observation(
                night["date"], value, loinc_code, text, unit, ucum_code))

    for _, day in self_report.iterrows():
        resources.append(build_questionnaire_response(day))

    bundle = Bundle(
        type="collection",
        entry=[BundleEntry(resource=r) for r in resources],
    )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(bundle.model_dump_json(indent=2), encoding="utf-8")

    observations = sum(1 for r in resources if r.__class__.__name__ == "Observation")
    responses = sum(1 for r in resources if r.__class__.__name__ == "QuestionnaireResponse")
    print(f"{observations} observations, {responses} questionnaire responses")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()