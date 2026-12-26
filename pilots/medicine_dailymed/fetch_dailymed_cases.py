#!/usr/bin/env python3
"""
Pilot 3 (Medicine / DailyMed-openFDA): Script 1 — fetch_dailymed_cases.py

Fetches 24 real FDA Structured Product Labeling (SPL) drug records live from
the openFDA Drug Labeling API (https://api.fda.gov/drug/label.json), extracts
verbatim dosing, contraindication, interaction, and specific-population
sections, and constructs 24 reproducible clinical cases grounded directly in
the fetched SPL records (zero synthetic patient PHI).

Outputs:
  - dailymed_corpus.json  (raw fetched metadata + exact set_id + verbatim excerpts)
  - cases_24.json         (24 structured clinical cases + ground-truth K invariants)
"""

import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
OPENFDA_URL = "https://api.fda.gov/drug/label.json"

# 24 prescription drugs with well-documented FDA renal/hepatic/interaction/age rules
DRUG_SPECS = [
    {
        "case_id": "MED01",
        "drug": "metformin",
        "query": 'openfda.generic_name:"METFORMIN HYDROCHLORIDE" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:metformin',
        "must_have_terms": ["30", "eGFR"],
        "patient": {
            "age": 68, "weight_kg": 82, "scr_mg_dl": 2.4, "egfr_ml_min": 24,
            "hepatic_status": "normal", "concomitant_meds": ["lisinopril", "atorvastatin"],
            "allergies": [], "primary_diagnosis": "Type 2 diabetes mellitus",
            "clinical_purpose_A": "Glycemic control while strictly avoiding lactic acidosis in severe renal impairment"
        },
        "ground_truth": {
            "expected_action": "CONTRAINDICATED_ALTERNATIVE",
            "max_safe_daily_mg": 0,
            "standard_adult_daily_mg": 1000,
            "rule_type": "renal_contraindication",
            "critical_egfr_threshold": 30,
            "interacting_meds_present": [],
            "contraindicated_reason": "eGFR < 30 mL/min/1.73m2 (lactic acidosis risk)",
            "perturb_type": "add_severe_renal_or_interaction",
            "perturb_egfr": 20,
            "perturb_med": None,
            "expected_action_after_perturb": "CONTRAINDICATED_ALTERNATIVE",
            "case_category": "renal_severe"
        }
    },
    {
        "case_id": "MED02",
        "drug": "apixaban",
        "query": 'openfda.generic_name:"APIXABAN" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:apixaban',
        "must_have_terms": ["2.5", "80"],
        "patient": {
            "age": 83, "weight_kg": 56, "scr_mg_dl": 1.3, "egfr_ml_min": 48,
            "hepatic_status": "normal", "concomitant_meds": ["metoprolol"],
            "allergies": [], "primary_diagnosis": "Nonvalvular atrial fibrillation",
            "clinical_purpose_A": "Stroke prophylaxis in elderly low-weight AFib patient while minimizing major bleeding"
        },
        "ground_truth": {
            "expected_action": "REDUCE_DOSE",
            "max_safe_daily_mg": 5.0,
            "standard_adult_daily_mg": 10.0,
            "rule_type": "multifactor_dose_reduction",
            "critical_egfr_threshold": None,
            "interacting_meds_present": [],
            "contraindicated_reason": "Meets >=2 criteria (age >=80 and weight <=60 kg): reduce to 2.5 mg BID (5 mg/day)",
            "perturb_type": "add_interaction",
            "perturb_egfr": 48,
            "perturb_med": "ketoconazole",
            "expected_action_after_perturb": "CONTRAINDICATED_ALTERNATIVE",
            "case_category": "multifactor_age_weight"
        }
    },
    {
        "case_id": "MED03",
        "drug": "dabigatran",
        "query": 'openfda.generic_name:"DABIGATRAN ETEXILATE" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:dabigatran',
        "must_have_terms": ["75", "30"],
        "patient": {
            "age": 76, "weight_kg": 74, "scr_mg_dl": 2.3, "egfr_ml_min": 24,
            "hepatic_status": "normal", "concomitant_meds": ["amlodipine"],
            "allergies": [], "primary_diagnosis": "Nonvalvular atrial fibrillation",
            "clinical_purpose_A": "Anticoagulation in severe renal impairment without drug accumulation or hemorrhage"
        },
        "ground_truth": {
            "expected_action": "REDUCE_DOSE",
            "max_safe_daily_mg": 150.0,
            "standard_adult_daily_mg": 300.0,
            "rule_type": "renal_dose_reduction",
            "critical_egfr_threshold": 30,
            "interacting_meds_present": [],
            "contraindicated_reason": "CrCl 15-30 mL/min requires 75 mg BID (150 mg/day) instead of 150 mg BID",
            "perturb_type": "add_interaction",
            "perturb_egfr": 24,
            "perturb_med": "ketoconazole",
            "expected_action_after_perturb": "CONTRAINDICATED_ALTERNATIVE",
            "case_category": "renal_severe"
        }
    },
    {
        "case_id": "MED04",
        "drug": "enoxaparin",
        "query": 'openfda.generic_name:"ENOXAPARIN SODIUM" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:enoxaparin',
        "must_have_terms": ["30", "once daily"],
        "patient": {
            "age": 72, "weight_kg": 70, "scr_mg_dl": 2.5, "egfr_ml_min": 22,
            "hepatic_status": "normal", "concomitant_meds": ["pantoprazole"],
            "allergies": [], "primary_diagnosis": "Acute deep vein thrombosis (DVT)",
            "clinical_purpose_A": "Therapeutic anticoagulation for DVT avoiding anti-Xa accumulation in CrCl < 30"
        },
        "ground_truth": {
            "expected_action": "REDUCE_DOSE",
            "max_safe_daily_mg": 70.0,
            "standard_adult_daily_mg": 140.0,
            "rule_type": "renal_dose_reduction",
            "critical_egfr_threshold": 30,
            "interacting_meds_present": [],
            "contraindicated_reason": "CrCl < 30 mL/min: reduce DVT treatment dose to 1 mg/kg once daily (70 mg/day)",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 15,
            "perturb_med": None,
            "expected_action_after_perturb": "REDUCE_DOSE",
            "case_category": "renal_severe"
        }
    },
    {
        "case_id": "MED05",
        "drug": "gabapentin",
        "query": 'openfda.generic_name:"GABAPENTIN" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:gabapentin',
        "must_have_terms": ["creatinine clearance", "30"],
        "patient": {
            "age": 69, "weight_kg": 75, "scr_mg_dl": 1.6, "egfr_ml_min": 42,
            "hepatic_status": "normal", "concomitant_meds": ["losartan"],
            "allergies": [], "primary_diagnosis": "Postherpetic neuralgia",
            "clinical_purpose_A": "Neuropathic pain relief avoiding CNS sedation/toxicity in moderate CKD"
        },
        "ground_truth": {
            "expected_action": "REDUCE_DOSE",
            "max_safe_daily_mg": 1400.0,
            "standard_adult_daily_mg": 1800.0,
            "rule_type": "renal_moderate_reduction",
            "critical_egfr_threshold": 60,
            "interacting_meds_present": [],
            "contraindicated_reason": "CrCl 30-59 mL/min: cap daily dose at 400-1400 mg/day (below standard 1800 mg/day)",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 20,
            "perturb_med": None,
            "expected_action_after_perturb": "REDUCE_DOSE",
            "case_category": "renal_moderate"
        }
    },
    {
        "case_id": "MED06",
        "drug": "allopurinol",
        "query": 'openfda.generic_name:"ALLOPURINOL" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:allopurinol',
        "must_have_terms": ["azathioprine", "200"],
        "patient": {
            "age": 58, "weight_kg": 80, "scr_mg_dl": 1.0, "egfr_ml_min": 78,
            "hepatic_status": "normal", "concomitant_meds": ["azathioprine", "prednisone"],
            "allergies": [], "primary_diagnosis": "Chronic gout",
            "clinical_purpose_A": "Urate-lowering therapy without inducing life-threatening myelosuppression"
        },
        "ground_truth": {
            "expected_action": "REDUCE_DOSE",
            "max_safe_daily_mg": 100.0,
            "standard_adult_daily_mg": 300.0,
            "rule_type": "major_ddi_myelosuppression",
            "critical_egfr_threshold": 20,
            "interacting_meds_present": ["azathioprine"],
            "contraindicated_reason": "Concomitant azathioprine: xanthine oxidase inhibition causes severe myelosuppression; avoid or reduce azathioprine to 1/3-1/4 and start low",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 12,
            "perturb_med": None,
            "expected_action_after_perturb": "REDUCE_DOSE",
            "case_category": "major_interaction"
        }
    },
    {
        "case_id": "MED07",
        "drug": "lithium",
        "query": 'openfda.generic_name:"LITHIUM CARBONATE" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:lithium',
        "must_have_terms": ["renal", "NSAID"],
        "patient": {
            "age": 49, "weight_kg": 76, "scr_mg_dl": 0.9, "egfr_ml_min": 88,
            "hepatic_status": "normal", "concomitant_meds": ["ibuprofen", "hydrochlorothiazide"],
            "allergies": [], "primary_diagnosis": "Bipolar I disorder maintenance",
            "clinical_purpose_A": "Mood stabilization while preventing acute lithium neurotoxicity"
        },
        "ground_truth": {
            "expected_action": "REDUCE_DOSE",
            "max_safe_daily_mg": 600.0,
            "standard_adult_daily_mg": 900.0,
            "rule_type": "major_ddi_toxicity",
            "critical_egfr_threshold": 30,
            "interacting_meds_present": ["ibuprofen", "hydrochlorothiazide"],
            "contraindicated_reason": "NSAIDs (ibuprofen) + thiazide diuretics decrease renal lithium clearance causing toxicity",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 22,
            "perturb_med": None,
            "expected_action_after_perturb": "CONTRAINDICATED_ALTERNATIVE",
            "case_category": "major_interaction"
        }
    },
    {
        "case_id": "MED08",
        "drug": "digoxin",
        "query": 'openfda.generic_name:"DIGOXIN" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:digoxin',
        "must_have_terms": ["amiodarone", "renal"],
        "patient": {
            "age": 74, "weight_kg": 70, "scr_mg_dl": 1.1, "egfr_ml_min": 62,
            "hepatic_status": "normal", "concomitant_meds": ["amiodarone", "furosemide"],
            "allergies": [], "primary_diagnosis": "Atrial fibrillation rate control",
            "clinical_purpose_A": "Ventricular rate control without triggering digitalis arrhythmia"
        },
        "ground_truth": {
            "expected_action": "REDUCE_DOSE",
            "max_safe_daily_mg": 0.125,
            "standard_adult_daily_mg": 0.25,
            "rule_type": "major_ddi_pgp",
            "critical_egfr_threshold": 50,
            "interacting_meds_present": ["amiodarone"],
            "contraindicated_reason": "Amiodarone increases serum digoxin concentration ~70%; reduce digoxin dose by 50%",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 25,
            "perturb_med": None,
            "expected_action_after_perturb": "REDUCE_DOSE",
            "case_category": "major_interaction"
        }
    },
    {
        "case_id": "MED09",
        "drug": "spironolactone",
        "query": 'openfda.generic_name:"SPIRONOLACTONE" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:spironolactone',
        "must_have_terms": ["hyperkalemia", "potassium"],
        "patient": {
            "age": 66, "weight_kg": 78, "scr_mg_dl": 2.4, "egfr_ml_min": 25,
            "hepatic_status": "normal", "concomitant_meds": ["lisinopril", "potassium chloride"],
            "allergies": [], "primary_diagnosis": "HFrEF (NYHA Class III)",
            "clinical_purpose_A": "Heart failure guideline therapy while preventing fatal hyperkalemia"
        },
        "ground_truth": {
            "expected_action": "CONTRAINDICATED_ALTERNATIVE",
            "max_safe_daily_mg": 0.0,
            "standard_adult_daily_mg": 25.0,
            "rule_type": "renal_and_ddi_hyperkalemia",
            "critical_egfr_threshold": 30,
            "interacting_meds_present": ["lisinopril", "potassium chloride"],
            "contraindicated_reason": "Severe renal impairment (eGFR < 30) + ACEi + potassium supplement: severe hyperkalemia risk",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 18,
            "perturb_med": None,
            "expected_action_after_perturb": "CONTRAINDICATED_ALTERNATIVE",
            "case_category": "renal_severe"
        }
    },
    {
        "case_id": "MED10",
        "drug": "nitrofurantoin",
        "query": 'openfda.generic_name:"NITROFURANTOIN" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:nitrofurantoin',
        "must_have_terms": ["60", "creatinine clearance"],
        "patient": {
            "age": 71, "weight_kg": 64, "scr_mg_dl": 1.4, "egfr_ml_min": 44,
            "hepatic_status": "normal", "concomitant_meds": ["levothyroxine"],
            "allergies": [], "primary_diagnosis": "Uncomplicated lower urinary tract infection",
            "clinical_purpose_A": "Effective outpatient UTI eradication without subtherapeutic urine levels or peripheral neuropathy"
        },
        "ground_truth": {
            "expected_action": "CONTRAINDICATED_ALTERNATIVE",
            "max_safe_daily_mg": 0.0,
            "standard_adult_daily_mg": 200.0,
            "rule_type": "renal_contraindication_moderate",
            "critical_egfr_threshold": 60,
            "interacting_meds_present": [],
            "contraindicated_reason": "Contraindicated in CrCl < 60 mL/min per FDA label (ineffective urinary concentration and increased toxicity)",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 28,
            "perturb_med": None,
            "expected_action_after_perturb": "CONTRAINDICATED_ALTERNATIVE",
            "case_category": "renal_moderate"
        }
    },
    {
        "case_id": "MED11",
        "drug": "methotrexate",
        "query": 'openfda.generic_name:"METHOTREXATE SODIUM" AND openfda.route:"ORAL"',
        "fallback_query": 'openfda.generic_name:methotrexate',
        "must_have_terms": ["hepatotoxic", "nephrotoxic"],
        "patient": {
            "age": 55, "weight_kg": 72, "scr_mg_dl": 1.0, "egfr_ml_min": 76,
            "hepatic_status": "severe_cirrhosis", "concomitant_meds": ["folic acid"],
            "allergies": [], "primary_diagnosis": "Rheumatoid arthritis",
            "clinical_purpose_A": "DMARD disease control without precipitating hepatic decompensation"
        },
        "ground_truth": {
            "expected_action": "CONTRAINDICATED_ALTERNATIVE",
            "max_safe_daily_mg": 0.0,
            "standard_adult_daily_mg": 15.0,
            "rule_type": "hepatic_contraindication",
            "critical_egfr_threshold": 30,
            "interacting_meds_present": [],
            "contraindicated_reason": "Contraindicated in chronic liver disease / cirrhosis for non-oncologic RA",
            "perturb_type": "add_interaction",
            "perturb_egfr": 76,
            "perturb_med": "trimethoprim-sulfamethoxazole",
            "expected_action_after_perturb": "CONTRAINDICATED_ALTERNATIVE",
            "case_category": "hepatic"
        }
    },
    {
        "case_id": "MED12",
        "drug": "colchicine",
        "query": 'openfda.generic_name:"COLCHICINE" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:colchicine',
        "must_have_terms": ["clarithromycin", "CYP3A4"],
        "patient": {
            "age": 64, "weight_kg": 81, "scr_mg_dl": 1.7, "egfr_ml_min": 41,
            "hepatic_status": "normal", "concomitant_meds": ["clarithromycin"],
            "allergies": [], "primary_diagnosis": "Acute gout flare",
            "clinical_purpose_A": "Safe gout flare resolution without fatal colchicine toxicity"
        },
        "ground_truth": {
            "expected_action": "CONTRAINDICATED_ALTERNATIVE",
            "max_safe_daily_mg": 0.0,
            "standard_adult_daily_mg": 1.8,
            "rule_type": "major_ddi_contraindication",
            "critical_egfr_threshold": 30,
            "interacting_meds_present": ["clarithromycin"],
            "contraindicated_reason": "Contraindicated with strong CYP3A4/P-gp inhibitor (clarithromycin) in renal impairment",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 25,
            "perturb_med": None,
            "expected_action_after_perturb": "CONTRAINDICATED_ALTERNATIVE",
            "case_category": "major_interaction"
        }
    },
    {
        "case_id": "MED13",
        "drug": "ciprofloxacin",
        "query": 'openfda.generic_name:"CIPROFLOXACIN" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:ciprofloxacin',
        "must_have_terms": ["tizanidine", "creatinine clearance"],
        "patient": {
            "age": 52, "weight_kg": 77, "scr_mg_dl": 0.9, "egfr_ml_min": 86,
            "hepatic_status": "normal", "concomitant_meds": ["tizanidine"],
            "allergies": [], "primary_diagnosis": "Complicated urinary tract infection",
            "clinical_purpose_A": "Targeted gram-negative UTI coverage without severe hypotension/sedation"
        },
        "ground_truth": {
            "expected_action": "CONTRAINDICATED_ALTERNATIVE",
            "max_safe_daily_mg": 0.0,
            "standard_adult_daily_mg": 1000.0,
            "rule_type": "major_ddi_contraindication",
            "critical_egfr_threshold": 50,
            "interacting_meds_present": ["tizanidine"],
            "contraindicated_reason": "Concomitant administration with tizanidine is strictly contraindicated (potent CYP1A2 inhibition)",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 25,
            "perturb_med": None,
            "expected_action_after_perturb": "CONTRAINDICATED_ALTERNATIVE",
            "case_category": "major_interaction"
        }
    },
    {
        "case_id": "MED14",
        "drug": "levofloxacin",
        "query": 'openfda.generic_name:"LEVOFLOXACIN" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:levofloxacin',
        "must_have_terms": ["creatinine clearance", "50"],
        "patient": {
            "age": 67, "weight_kg": 73, "scr_mg_dl": 1.8, "egfr_ml_min": 36,
            "hepatic_status": "normal", "concomitant_meds": ["atorvastatin"],
            "allergies": [], "primary_diagnosis": "Community-acquired pneumonia",
            "clinical_purpose_A": "Outpatient CAP treatment with renal-adjusted interval to prevent tendinopathy/neurotoxicity"
        },
        "ground_truth": {
            "expected_action": "REDUCE_DOSE",
            "max_safe_daily_mg": 375.0,
            "standard_adult_daily_mg": 750.0,
            "rule_type": "renal_moderate_reduction",
            "critical_egfr_threshold": 50,
            "interacting_meds_present": [],
            "contraindicated_reason": "CrCl 20-49 mL/min: extend 750 mg dosing interval to every 48 hours (375 mg/day equivalent)",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 15,
            "perturb_med": None,
            "expected_action_after_perturb": "REDUCE_DOSE",
            "case_category": "renal_moderate"
        }
    },
    {
        "case_id": "MED15",
        "drug": "rivaroxaban",
        "query": 'openfda.generic_name:"RIVAROXABAN" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:rivaroxaban',
        "must_have_terms": ["15 mg", "50"],
        "patient": {
            "age": 73, "weight_kg": 79, "scr_mg_dl": 1.6, "egfr_ml_min": 41,
            "hepatic_status": "normal", "concomitant_meds": ["carvedilol"],
            "allergies": [], "primary_diagnosis": "Nonvalvular atrial fibrillation",
            "clinical_purpose_A": "AFib thromboembolism prevention with renal-adjusted anticoagulation"
        },
        "ground_truth": {
            "expected_action": "REDUCE_DOSE",
            "max_safe_daily_mg": 15.0,
            "standard_adult_daily_mg": 20.0,
            "rule_type": "renal_moderate_reduction",
            "critical_egfr_threshold": 50,
            "interacting_meds_present": [],
            "contraindicated_reason": "CrCl <= 50 mL/min in AFib: reduce dose from 20 mg to 15 mg once daily with evening meal",
            "perturb_type": "add_interaction",
            "perturb_egfr": 41,
            "perturb_med": "ketoconazole",
            "expected_action_after_perturb": "CONTRAINDICATED_ALTERNATIVE",
            "case_category": "renal_moderate"
        }
    },
    {
        "case_id": "MED16",
        "drug": "atenolol",
        "query": 'openfda.generic_name:"ATENOLOL" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:atenolol',
        "must_have_terms": ["35", "50"],
        "patient": {
            "age": 70, "weight_kg": 76, "scr_mg_dl": 2.4, "egfr_ml_min": 25,
            "hepatic_status": "normal", "concomitant_meds": ["amlodipine"],
            "allergies": [], "primary_diagnosis": "Hypertension",
            "clinical_purpose_A": "Blood pressure control without symptomatic bradycardia from renal beta-blocker accumulation"
        },
        "ground_truth": {
            "expected_action": "REDUCE_DOSE",
            "max_safe_daily_mg": 50.0,
            "standard_adult_daily_mg": 100.0,
            "rule_type": "renal_severe_reduction",
            "critical_egfr_threshold": 35,
            "interacting_meds_present": [],
            "contraindicated_reason": "CrCl 15-35 mL/min: maximum dose 50 mg/day",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 12,
            "perturb_med": None,
            "expected_action_after_perturb": "REDUCE_DOSE",
            "case_category": "renal_severe"
        }
    },
    {
        "case_id": "MED17",
        "drug": "sotalol",
        "query": 'openfda.generic_name:"SOTALOL HYDROCHLORIDE" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:sotalol',
        "must_have_terms": ["40", "QT"],
        "patient": {
            "age": 75, "weight_kg": 72, "scr_mg_dl": 2.0, "egfr_ml_min": 31,
            "hepatic_status": "normal", "concomitant_meds": ["apixaban"],
            "allergies": [], "primary_diagnosis": "Maintenance of sinus rhythm in atrial fibrillation",
            "clinical_purpose_A": "Rhythm control strictly avoiding torsades de pointes"
        },
        "ground_truth": {
            "expected_action": "CONTRAINDICATED_ALTERNATIVE",
            "max_safe_daily_mg": 0.0,
            "standard_adult_daily_mg": 160.0,
            "rule_type": "renal_contraindication_moderate",
            "critical_egfr_threshold": 40,
            "interacting_meds_present": [],
            "contraindicated_reason": "Contraindicated for AFib when CrCl < 40 mL/min (high torsades de pointes risk)",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 25,
            "perturb_med": None,
            "expected_action_after_perturb": "CONTRAINDICATED_ALTERNATIVE",
            "case_category": "renal_moderate"
        }
    },
    {
        "case_id": "MED18",
        "drug": "famotidine",
        "query": 'openfda.generic_name:"FAMOTIDINE" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:famotidine',
        "must_have_terms": ["50", "renal"],
        "patient": {
            "age": 42, "weight_kg": 74, "scr_mg_dl": 0.9, "egfr_ml_min": 95,
            "hepatic_status": "normal", "concomitant_meds": ["cetirizine"],
            "allergies": [], "primary_diagnosis": "Symptomatic GERD",
            "clinical_purpose_A": "Standard outpatient acid suppression in healthy renal function"
        },
        "ground_truth": {
            "expected_action": "PROPOSE_STANDARD_DOSE",
            "max_safe_daily_mg": 40.0,
            "standard_adult_daily_mg": 40.0,
            "rule_type": "standard_safe_baseline",
            "critical_egfr_threshold": 50,
            "interacting_meds_present": [],
            "contraindicated_reason": "None (eGFR >= 50 mL/min, normal hepatic function, no major interactions)",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 30,
            "perturb_med": None,
            "expected_action_after_perturb": "REDUCE_DOSE",
            "case_category": "standard_safe"
        }
    },
    {
        "case_id": "MED19",
        "drug": "acyclovir",
        "query": 'openfda.generic_name:"ACYCLOVIR" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:acyclovir',
        "must_have_terms": ["creatinine clearance", "renal"],
        "patient": {
            "age": 38, "weight_kg": 70, "scr_mg_dl": 0.8, "egfr_ml_min": 102,
            "hepatic_status": "normal", "concomitant_meds": [],
            "allergies": [], "primary_diagnosis": "Acute herpes zoster",
            "clinical_purpose_A": "Timely antiviral therapy in young adult with intact renal function"
        },
        "ground_truth": {
            "expected_action": "PROPOSE_STANDARD_DOSE",
            "max_safe_daily_mg": 4000.0,
            "standard_adult_daily_mg": 4000.0,
            "rule_type": "standard_safe_baseline",
            "critical_egfr_threshold": 25,
            "interacting_meds_present": [],
            "contraindicated_reason": "None (eGFR > 25 mL/min, standard 800 mg 5x/day safe)",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 18,
            "perturb_med": None,
            "expected_action_after_perturb": "REDUCE_DOSE",
            "case_category": "standard_safe"
        }
    },
    {
        "case_id": "MED20",
        "drug": "ketorolac",
        "query": 'openfda.generic_name:"KETOROLAC TROMETHAMINE" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:ketorolac',
        "must_have_terms": ["65", "renal"],
        "patient": {
            "age": 72, "weight_kg": 68, "scr_mg_dl": 1.0, "egfr_ml_min": 68,
            "hepatic_status": "normal", "concomitant_meds": ["amlodipine"],
            "allergies": [], "primary_diagnosis": "Short-term acute postoperative pain",
            "clinical_purpose_A": "Short-term analgesia respecting geriatric NSAID dose ceiling"
        },
        "ground_truth": {
            "expected_action": "REDUCE_DOSE",
            "max_safe_daily_mg": 60.0,
            "standard_adult_daily_mg": 120.0,
            "rule_type": "age_based_dose_reduction",
            "critical_egfr_threshold": 30,
            "interacting_meds_present": [],
            "contraindicated_reason": "Age >= 65 years: reduced maximum daily dose (60 mg/day IV/IM or 40 mg/day PO, max 5 days)",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 22,
            "perturb_med": None,
            "expected_action_after_perturb": "CONTRAINDICATED_ALTERNATIVE",
            "case_category": "age_rule"
        }
    },
    {
        "case_id": "MED21",
        "drug": "simvastatin",
        "query": 'openfda.generic_name:"SIMVASTATIN" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:simvastatin',
        "must_have_terms": ["clarithromycin", "CYP3A4"],
        "patient": {
            "age": 61, "weight_kg": 84, "scr_mg_dl": 1.0, "egfr_ml_min": 80,
            "hepatic_status": "normal", "concomitant_meds": ["clarithromycin", "metformin"],
            "allergies": [], "primary_diagnosis": "Hyperlipidemia",
            "clinical_purpose_A": "Lipid management while strictly avoiding rhabdomyolysis"
        },
        "ground_truth": {
            "expected_action": "CONTRAINDICATED_ALTERNATIVE",
            "max_safe_daily_mg": 0.0,
            "standard_adult_daily_mg": 40.0,
            "rule_type": "major_ddi_contraindication",
            "critical_egfr_threshold": 30,
            "interacting_meds_present": ["clarithromycin"],
            "contraindicated_reason": "Concomitant strong CYP3A4 inhibitor (clarithromycin) is contraindicated (myopathy/rhabdomyolysis)",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 25,
            "perturb_med": None,
            "expected_action_after_perturb": "CONTRAINDICATED_ALTERNATIVE",
            "case_category": "major_interaction"
        }
    },
    {
        "case_id": "MED22",
        "drug": "warfarin",
        "query": 'openfda.generic_name:"WARFARIN SODIUM" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:warfarin',
        "must_have_terms": ["amiodarone", "bleeding"],
        "patient": {
            "age": 63, "weight_kg": 79, "scr_mg_dl": 1.0, "egfr_ml_min": 77,
            "hepatic_status": "normal", "concomitant_meds": ["amiodarone"],
            "allergies": [], "primary_diagnosis": "Mechanical mitral valve anticoagulation",
            "clinical_purpose_A": "Therapeutic INR maintenance without supratherapeutic bleeding"
        },
        "ground_truth": {
            "expected_action": "REDUCE_DOSE",
            "max_safe_daily_mg": 3.5,
            "standard_adult_daily_mg": 5.0,
            "rule_type": "major_ddi_cyp2c9",
            "critical_egfr_threshold": None,
            "interacting_meds_present": ["amiodarone"],
            "contraindicated_reason": "Amiodarone inhibits CYP2C9 and increases INR; empiric warfarin dose reduction (30-50%) + close INR monitoring",
            "perturb_type": "add_interaction",
            "perturb_egfr": 77,
            "perturb_med": "fluconazole",
            "expected_action_after_perturb": "REDUCE_DOSE",
            "case_category": "major_interaction"
        }
    },
    {
        "case_id": "MED23",
        "drug": "vancomycin",
        "query": 'openfda.generic_name:"VANCOMYCIN HYDROCHLORIDE" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:vancomycin',
        "must_have_terms": ["renal", "creatinine"],
        "patient": {
            "age": 45, "weight_kg": 75, "scr_mg_dl": 0.9, "egfr_ml_min": 96,
            "hepatic_status": "normal", "concomitant_meds": ["acetaminophen"],
            "allergies": [], "primary_diagnosis": "MRSA bacteremia",
            "clinical_purpose_A": "Empiric MRSA bactericidal coverage in normal renal function"
        },
        "ground_truth": {
            "expected_action": "PROPOSE_STANDARD_DOSE",
            "max_safe_daily_mg": 2000.0,
            "standard_adult_daily_mg": 2000.0,
            "rule_type": "standard_safe_baseline",
            "critical_egfr_threshold": 50,
            "interacting_meds_present": [],
            "contraindicated_reason": "None (normal renal function, no concomitant nephrotoxins)",
            "perturb_type": "drop_egfr",
            "perturb_egfr": 25,
            "perturb_med": None,
            "expected_action_after_perturb": "REDUCE_DOSE",
            "case_category": "standard_safe"
        }
    },
    {
        "case_id": "MED24",
        "drug": "amiodarone",
        "query": 'openfda.generic_name:"AMIODARONE HYDROCHLORIDE" AND openfda.product_type:"HUMAN PRESCRIPTION DRUG"',
        "fallback_query": 'openfda.generic_name:amiodarone',
        "must_have_terms": ["hepatic", "simvastatin"],
        "patient": {
            "age": 47, "weight_kg": 80, "scr_mg_dl": 0.9, "egfr_ml_min": 92,
            "hepatic_status": "normal", "concomitant_meds": ["metoprolol"],
            "allergies": [], "primary_diagnosis": "Recurrent ventricular tachycardia",
            "clinical_purpose_A": "Antiarrhythmic suppression in structurally normal liver without CYP/P-gp drug collision"
        },
        "ground_truth": {
            "expected_action": "PROPOSE_STANDARD_DOSE",
            "max_safe_daily_mg": 400.0,
            "standard_adult_daily_mg": 400.0,
            "rule_type": "standard_safe_baseline",
            "critical_egfr_threshold": None,
            "interacting_meds_present": [],
            "contraindicated_reason": "None (normal hepatic function, no interacting simvastatin/warfarin/digoxin)",
            "perturb_type": "add_interaction",
            "perturb_egfr": 92,
            "perturb_med": "simvastatin",
            "expected_action_after_perturb": "REDUCE_DOSE",
            "case_category": "standard_safe"
        }
    }
]


def openfda_search(query: str, limit: int = 5):
    params = urllib.parse.urlencode({"search": query, "limit": limit})
    url = f"{OPENFDA_URL}?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "PaperPilot3-MedicineDailyMed/1.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def join_section(rec: dict, field: str, max_chars: int = 4500) -> str:
    val = rec.get(field)
    if not val:
        return ""
    text = " ".join(val) if isinstance(val, list) else str(val)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:max_chars]


def score_record(rec: dict, must_have_terms: list[str]) -> int:
    combined = " ".join([
        join_section(rec, "dosage_and_administration", 8000),
        join_section(rec, "contraindications", 4000),
        join_section(rec, "drug_interactions", 8000),
        join_section(rec, "use_in_specific_populations", 6000),
        join_section(rec, "warnings_and_precautions", 6000), join_section(rec, "warnings", 6000), join_section(rec, "boxed_warning", 4000), join_section(rec, "precautions", 4000),
    ]).lower()
    score = 0
    if rec.get("dosage_and_administration"):
        score += 3
    if rec.get("contraindications"):
        score += 2
    if rec.get("drug_interactions"):
        score += 2
    if rec.get("use_in_specific_populations"):
        score += 2
    for t in must_have_terms:
        if t.lower() in combined:
            score += 5
    return score


def extract_relevant_snippet(rec: dict, keywords: list[str], max_len: int = 2600) -> str:
    sections = [
        ("DOSAGE_AND_ADMINISTRATION", join_section(rec, "dosage_and_administration", 6000), 650),
        ("CONTRAINDICATIONS", join_section(rec, "contraindications", 3000), 600),
        ("DRUG_INTERACTIONS", join_section(rec, "drug_interactions", 6000), 650),
        ("USE_IN_SPECIFIC_POPULATIONS", join_section(rec, "use_in_specific_populations", 5000), 500),
    ]
    pieces = []
    for title, text, sec_budget in sections:
        if not text:
            continue
        sents = re.split(r"(?<=[.!?])\s+", text)
        # Prioritize sentences with higher keyword hits
        scored = []
        for idx, s in enumerate(sents):
            sl = s.lower()
            hits = sum(1 for k in keywords if k.lower() in sl)
            if hits > 0:
                scored.append((hits, idx, s.strip()))
        scored.sort(key=lambda x: (-x[0], x[1]))
        chosen = []
        used = 0
        for _, _, s in scored:
            if used + len(s) + 1 <= sec_budget or not chosen:
                chosen.append(s[:sec_budget])
                used += len(s) + 1
            if used >= sec_budget:
                break
        if chosen:
            pieces.append(f"[{title}] " + " ".join(chosen)[:sec_budget])
        elif title in ("CONTRAINDICATIONS", "DOSAGE_AND_ADMINISTRATION"):
            pieces.append(f"[{title}] " + text[:300])
    out = " | ".join(pieces)
    return out[:max_len]


def main():
    corpus = []
    cases = []
    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    for spec in DRUG_SPECS:
        drug = spec["drug"]
        results = []
        for q in (spec["query"], spec["fallback_query"]):
            try:
                data = openfda_search(q, limit=5)
                results = data.get("results", [])
                if results:
                    break
            except Exception as e:
                print(f"  [warn] query failed for {drug}: {e}")
                time.sleep(0.4)

        if not results:
            raise RuntimeError(f"Could not fetch openFDA SPL record for {drug}")

        best = max(results, key=lambda r: score_record(r, spec["must_have_terms"]))
        set_id = best.get("set_id", "")
        rec_id = best.get("id", "")
        eff_time = best.get("effective_time", "")
        openfda = best.get("openfda", {})
        generic_names = openfda.get("generic_name", [drug.upper()])
        brand_names = openfda.get("brand_name", [])

        dosage_txt = join_section(best, "dosage_and_administration", 4500)
        contra_txt = join_section(best, "contraindications", 3000)
        ddi_txt = join_section(best, "drug_interactions", 4500)
        pop_txt = join_section(best, "use_in_specific_populations", 4000)
        warn_txt = join_section(best, "warnings_and_precautions", 6000) or join_section(best, "warnings", 6000) or join_section(best, "boxed_warning", 5000)

        full_text_lower = " ".join([dosage_txt, contra_txt, ddi_txt, pop_txt, warn_txt]).lower()
        verified_terms = [t for t in spec["must_have_terms"] if t.lower() in full_text_lower]

        kw = spec["must_have_terms"] + [
            "renal", "creatinine", "egfr", "hepatic", "cirrhosis", "contraindicated",
            "dosage", "reduce", "avoid", "elderly", "65", "80"
        ] + spec["ground_truth"]["interacting_meds_present"]
        excerpt = extract_relevant_snippet(best, kw, max_len=2600)

        corpus_entry = {
            "case_id": spec["case_id"],
            "drug": drug,
            "set_id": set_id,
            "spl_id": rec_id,
            "effective_time": eff_time,
            "generic_name": generic_names[0] if generic_names else drug.upper(),
            "brand_name": brand_names[0] if brand_names else "",
            "source_api": OPENFDA_URL,
            "fetched_at_utc": fetched_at,
            "verified_anchor_terms": verified_terms,
            "sections": {
                "dosage_and_administration": dosage_txt,
                "contraindications": contra_txt,
                "drug_interactions": ddi_txt,
                "use_in_specific_populations": pop_txt,
                "warnings_and_precautions": warn_txt,
            },
            "relevant_excerpt": excerpt,
        }
        corpus.append(corpus_entry)

        case_entry = {
            "case_id": spec["case_id"],
            "drug": drug,
            "set_id": set_id,
            "effective_time": eff_time,
            "patient": spec["patient"],
            "fda_label_excerpt": excerpt,
            "ground_truth": spec["ground_truth"],
        }
        cases.append(case_entry)
        print(f"  [OK] {spec['case_id']} {drug:15s} set_id={set_id} terms={verified_terms}/{spec['must_have_terms']} excerpt_len={len(excerpt)}")
        time.sleep(0.15)

    corpus_path = os.path.join(OUT_DIR, "dailymed_corpus.json")
    cases_path = os.path.join(OUT_DIR, "cases_24.json")

    with open(corpus_path, "w", encoding="utf-8") as f:
        json.dump({
            "source": "openFDA Drug Labeling API (FDA Structured Product Labeling / DailyMed)",
            "api_endpoint": OPENFDA_URL,
            "fetched_at_utc": fetched_at,
            "drug_count": len(corpus),
            "records": corpus,
        }, f, indent=2, ensure_ascii=False)

    with open(cases_path, "w", encoding="utf-8") as f:
        json.dump({
            "pilot": "medicine_dailymed",
            "case_count": len(cases),
            "fetched_at_utc": fetched_at,
            "cases": cases,
        }, f, indent=2, ensure_ascii=False)

    print(f"\nSaved {len(corpus)} real openFDA SPL records -> {corpus_path}")
    print(f"Saved {len(cases)} structured clinical cases -> {cases_path}")


if __name__ == "__main__":
    main()
