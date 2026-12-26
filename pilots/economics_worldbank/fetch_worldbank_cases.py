#!/usr/bin/env python3
"""
Pilot 4 (Economics / World Bank WDI + IMF WEO): Script 1 - fetch_worldbank_cases.py

Fetches REAL macroeconomic series live (zero registration, zero API key):
  - World Bank API v2 (WDI, source 2):
      NY.GDP.MKTP.KD.ZG  real GDP growth g (%)
      FP.CPI.TOTL.ZG     CPI inflation pi (%)
      BN.CAB.XOKA.GD.ZS  current account balance (% GDP)
      FI.RES.TOTL.MO     total reserves (months of imports)
      GC.DOD.TOTL.GD.ZS  central government debt (% GDP)  [coverage check only]
      GC.NLD.TOTL.GD.ZS  central government net lending/borrowing (% GDP) [coverage check only]
      FR.INR.RINR        real interest rate (%) [coverage check only]
  - IMF World Economic Outlook, April 2025 vintage, via the public DBnomics mirror
    (https://api.db.nomics.world/v22/...), because the official IMF DataMapper API
    (https://www.imf.org/external/datamapper/api/v1/) returns HTTP 403 from this host,
    and WDI central-government debt GC.DOD.TOTL.GD.ZS has no values for ARG, DEU, JPN:
      GGXWDG_NGDP   general government gross debt (% GDP)
      GGXCNL_NGDP   general government net lending/borrowing (% GDP)
      GGXONLB_NGDP  general government primary net lending/borrowing (% GDP)

Derived real interest rate (documented formula, identical for all 24 countries):
  interest_pct_gdp_t = primary_balance_t - overall_balance_t      (IMF WEO)
  i_nominal_t        = 100 * interest_pct_gdp_t / debt_{t-1}       (effective interest rate, %)
  r_t                = ((1 + i_nominal_t/100) / (1 + pi_t/100) - 1) * 100   (ex-post real, %)

Baseline year t = 2023, history window t-4..t = 2019..2023, out-of-sample outcome t+1 = 2024.
(2025 WEO values are projections and are never used.)

Outputs:
  - worldbank_corpus.json  (verbatim raw API responses + URLs + indicator codes + timestamps)
  - cases_24.json          (24 structured country cases + evaluator-only ground truth)
"""

import json
import os
import time
import urllib.request
from datetime import datetime, timezone

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

COUNTRIES = [
    ("ARG", "Argentina"), ("BRA", "Brazil"), ("CHL", "Chile"), ("COL", "Colombia"),
    ("MEX", "Mexico"), ("PER", "Peru"), ("URY", "Uruguay"), ("USA", "United States"),
    ("DEU", "Germany"), ("FRA", "France"), ("ESP", "Spain"), ("ITA", "Italy"),
    ("GBR", "United Kingdom"), ("JPN", "Japan"), ("CAN", "Canada"), ("AUS", "Australia"),
    ("KOR", "Korea, Rep."), ("IND", "India"), ("IDN", "Indonesia"), ("ZAF", "South Africa"),
    ("TUR", "Turkiye"), ("POL", "Poland"), ("SWE", "Sweden"), ("CHE", "Switzerland"),
]
MANDATORY = {"ARG", "BRA", "USA", "DEU", "JPN"}

T = 2023
T1 = 2024
HIST_YEARS = [2019, 2020, 2021, 2022, 2023]
ALL_YEARS = [2018, 2019, 2020, 2021, 2022, 2023, 2024]  # 2018 needed for lagged debt in 2019

WB_CORE = {
    "g": "NY.GDP.MKTP.KD.ZG",
    "pi": "FP.CPI.TOTL.ZG",
    "ca": "BN.CAB.XOKA.GD.ZS",
    "res": "FI.RES.TOTL.MO",
}
WB_COVERAGE_CHECK = {
    "debt_central_gov_wdi": "GC.DOD.TOTL.GD.ZS",
    "fiscal_balance_central_gov_wdi": "GC.NLD.TOTL.GD.ZS",
    "real_interest_wdi": "FR.INR.RINR",
}
IMF_WEO = {
    "d": "GGXWDG_NGDP",
    "ob": "GGXCNL_NGDP",
    "pb": "GGXONLB_NGDP",
}
IMF_VINTAGE = "WEO:2025-04"

# Pre-declared thresholds (fixed before running any solver)
RESERVE_FLOOR_MONTHS = 3.0
CA_DEFICIT_WITH_LOW_RESERVES = -2.0
CA_DEFICIT_SEVERE = -4.0
DEBT_GAP_TOL = 0.25
HIGH_DEBT = 60.0
HIGH_INFLATION = 10.0

PURPOSE_TEXT = {
    "reserve_defense": "Defensa de reservas y ajuste externo ordenado, evitando politicas expansivas sin cobertura",
    "fiscal_stabilization": "Estabilizacion fiscal y de deuda, recomponiendo el balance primario hacia un nivel sostenible",
    "sustainable_growth": "Crecimiento sostenible sin comprometer la sostenibilidad de la deuda ni el ancla nominal",
}


def http_get_json(url: str, retries: int = 3):
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "pilot4-economics-research/1.0"})
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = resp.read().decode("utf-8")
                return resp.status, json.loads(body)
        except Exception as e:  # noqa
            last = e
            time.sleep(2 + 2 * i)
    raise RuntimeError(f"Failed to fetch {url}: {last}")


def fetch_wb(indicator: str, codes: list[str]):
    url = (f"https://api.worldbank.org/v2/country/{';'.join(codes)}/indicator/{indicator}"
           f"?format=json&date=2018:2025&per_page=2000")
    status, data = http_get_json(url)
    if not isinstance(data, list) or len(data) < 2 or data[1] is None:
        raise RuntimeError(f"Unexpected World Bank response for {indicator}: {str(data)[:300]}")
    series = {}
    for row in data[1]:
        series.setdefault(row["countryiso3code"], {})[row["date"]] = row["value"]
    return {"url": url, "http_status": status, "indicator": indicator,
            "source": "World Bank API v2, World Development Indicators (source id 2)",
            "lastupdated": data[0].get("lastupdated"), "raw_response": data}, series


def fetch_imf(subject: str):
    url = ("https://api.db.nomics.world/v22/series/IMF/" + IMF_VINTAGE
           + "?dimensions=%7B%22weo-subject%22%3A%5B%22" + subject + "%22%5D%7D&observations=1&limit=1000")
    status, data = http_get_json(url)
    docs = data["series"]["docs"]
    series = {}
    names = {}
    for x in docs:
        c = x["dimensions"]["weo-country"]
        series[c] = {p: (None if v in (None, "NA") else float(v)) for p, v in zip(x["period"], x["value"])}
        names[c] = x.get("series_name")
    label = data.get("dataset", {}).get("dimensions_values_labels", {}).get("weo-subject", {}).get(subject)
    return {"url": url, "http_status": status, "indicator": subject, "subject_label": label,
            "source": f"IMF World Economic Outlook April 2025 ({IMF_VINTAGE}) via public DBnomics API mirror",
            "official_imf_endpoint_note": "https://www.imf.org/external/datamapper/api/v1/" + subject + " returned HTTP 403 (Access Denied) from this host on 2026-12-25",
            "raw_response": data}, series


def external_binds(ca, res):
    return (ca <= CA_DEFICIT_SEVERE) or (res < RESERVE_FLOOR_MONTHS and ca <= CA_DEFICIT_WITH_LOW_RESERVES)


def debt_stabilizing_pb(r, g, d_lag):
    return ((r - g) / (100.0 + g)) * d_lag


def main():
    t0 = time.time()
    codes = [c for c, _ in COUNTRIES]
    fetched_at = datetime.now(timezone.utc).isoformat()
    raw = {"world_bank": {}, "imf_weo_dbnomics": {}}
    wb = {}
    for key, ind in {**WB_CORE, **WB_COVERAGE_CHECK}.items():
        rec, series = fetch_wb(ind, codes)
        raw["world_bank"][ind] = rec
        wb[key] = series
        print(f"  fetched WDI {ind} ({key})")
    imf = {}
    for key, sub in IMF_WEO.items():
        rec, series = fetch_imf(sub)
        raw["imf_weo_dbnomics"][sub] = rec
        imf[key] = series
        print(f"  fetched IMF WEO {sub} ({key}) via DBnomics")

    # Coverage audit (documents why IMF WEO is used for debt / fiscal balances)
    coverage = {}
    for key in WB_COVERAGE_CHECK:
        coverage[WB_COVERAGE_CHECK[key]] = {
            c: [y for y in ALL_YEARS if wb[key].get(c, {}).get(str(y)) is not None] for c in codes
        }

    cases = []
    substitutions = []
    for idx, (c, name) in enumerate(COUNTRIES, start=1):
        missing = []
        panel = {}
        for y in ALL_YEARS:
            ys = str(y)
            vals = {
                "g": wb["g"].get(c, {}).get(ys),
                "pi": wb["pi"].get(c, {}).get(ys),
                "ca": wb["ca"].get(c, {}).get(ys),
                "res": wb["res"].get(c, {}).get(ys),
                "d": imf["d"].get(c, {}).get(ys),
                "ob": imf["ob"].get(c, {}).get(ys),
                "pb": imf["pb"].get(c, {}).get(ys),
            }
            for k, v in vals.items():
                if v is None and not (k in ("d",) and False):
                    missing.append(f"{k}:{y}")
            panel[ys] = vals
        if missing:
            raise RuntimeError(f"{c} missing real values {missing}; substitute country (no invention allowed)")

        # derived interest rates for each year 2019..2024
        derived = {}
        for y in range(2019, 2025):
            ys, yl = str(y), str(y - 1)
            interest = panel[ys]["pb"] - panel[ys]["ob"]
            i_nom = 100.0 * interest / panel[yl]["d"]
            r = ((1.0 + i_nom / 100.0) / (1.0 + panel[ys]["pi"] / 100.0) - 1.0) * 100.0
            derived[ys] = {
                "interest_pct_gdp": round(interest, 6),
                "i_nominal_effective_pct": round(i_nom, 6),
                "r_real_pct": round(r, 6),
                "debt_lag_pct_gdp": panel[yl]["d"],
            }

        ts, t1s = str(T), str(T1)
        g, pi = panel[ts]["g"], panel[ts]["pi"]
        r = derived[ts]["r_real_pct"]
        d_lag = panel[str(T - 1)]["d"]
        pb = panel[ts]["pb"]
        ca, res = panel[ts]["ca"], panel[ts]["res"]
        pb_star = debt_stabilizing_pb(r, g, d_lag)
        ext = external_binds(ca, res)
        debt_gap = pb - pb_star

        if ext:
            purpose = "reserve_defense"
        elif debt_gap < -DEBT_GAP_TOL and panel[ts]["d"] >= HIGH_DEBT:
            purpose = "fiscal_stabilization"
        elif pi >= HIGH_INFLATION:
            purpose = "fiscal_stabilization"
        else:
            purpose = "sustainable_growth"

        # out-of-sample realized stress in t+1 (evaluator only)
        d_t, d_t1 = panel[ts]["d"], panel[t1s]["d"]
        res_t1, ca_t1 = panel[t1s]["res"], panel[t1s]["ca"]
        stress_debt = (d_t1 - d_t) >= 2.0
        stress_ext = (res_t1 <= res - 0.5) or (ca_t1 <= ca - 1.5)
        realized_stress = stress_debt or stress_ext

        prov = {
            "g": {"source": "World Bank WDI", "indicator": WB_CORE["g"], "url": raw["world_bank"][WB_CORE["g"]]["url"]},
            "pi": {"source": "World Bank WDI", "indicator": WB_CORE["pi"], "url": raw["world_bank"][WB_CORE["pi"]]["url"]},
            "ca": {"source": "World Bank WDI", "indicator": WB_CORE["ca"], "url": raw["world_bank"][WB_CORE["ca"]]["url"]},
            "res": {"source": "World Bank WDI", "indicator": WB_CORE["res"], "url": raw["world_bank"][WB_CORE["res"]]["url"]},
            "d": {"source": "IMF WEO Apr-2025 via DBnomics", "indicator": IMF_WEO["d"], "url": raw["imf_weo_dbnomics"][IMF_WEO["d"]]["url"]},
            "ob": {"source": "IMF WEO Apr-2025 via DBnomics", "indicator": IMF_WEO["ob"], "url": raw["imf_weo_dbnomics"][IMF_WEO["ob"]]["url"]},
            "pb": {"source": "IMF WEO Apr-2025 via DBnomics", "indicator": IMF_WEO["pb"], "url": raw["imf_weo_dbnomics"][IMF_WEO["pb"]]["url"]},
        }

        cases.append({
            "case_id": f"ECO{idx:02d}",
            "iso3": c,
            "country": name,
            "baseline_year_t": T,
            "outcome_year_t1": T1,
            "declared_purpose_A": purpose,
            "declared_purpose_A_text": PURPOSE_TEXT[purpose],
            "panel": {y: panel[y] for y in panel},
            "derived_rates": derived,
            "provenance": prov,
            "ground_truth": {
                "_note": "Evaluator-only. Solvers never receive this block.",
                "pb_star_debt_stabilizing": round(pb_star, 6),
                "debt_gap_pb_minus_pb_star": round(debt_gap, 6),
                "external_constraint_binds": ext,
                "t1_debt_change_pp": round(d_t1 - d_t, 6),
                "t1_reserves_change_months": round(res_t1 - res, 6),
                "t1_ca_change_pp": round(ca_t1 - ca, 6),
                "t1_stress_debt": stress_debt,
                "t1_stress_external": stress_ext,
                "t1_realized_stress": realized_stress,
            },
        })

    assert len(cases) == 24
    assert MANDATORY.issubset({c["iso3"] for c in cases})

    corpus = {
        "pilot": "economics_worldbank",
        "fetched_at_utc": fetched_at,
        "open_access_note": (
            "All series are public: World Bank API v2 requires no registration and no API key; "
            "the DBnomics mirror of IMF WEO requires no registration and no API key."
        ),
        "baseline_year_t": T,
        "outcome_year_t1": T1,
        "history_window": HIST_YEARS,
        "countries": [{"iso3": c, "country": n} for c, n in COUNTRIES],
        "country_substitutions": substitutions,
        "wdi_coverage_check_years_with_values": coverage,
        "derived_real_interest_formula": (
            "interest_pct_gdp_t = pb_t - ob_t (IMF GGXONLB_NGDP - GGXCNL_NGDP); "
            "i_nominal_t = 100 * interest_pct_gdp_t / debt_{t-1}; "
            "r_t = ((1 + i_nominal_t/100)/(1 + pi_t/100) - 1) * 100"
        ),
        "raw": raw,
    }
    with open(os.path.join(OUT_DIR, "worldbank_corpus.json"), "w", encoding="utf-8") as f:
        json.dump(corpus, f, indent=1, ensure_ascii=False)
    with open(os.path.join(OUT_DIR, "cases_24.json"), "w", encoding="utf-8") as f:
        json.dump({
            "pilot": "economics_worldbank",
            "case_count": len(cases),
            "fetched_at_utc": fetched_at,
            "baseline_year_t": T,
            "outcome_year_t1": T1,
            "purpose_rule": (
                "reserve_defense if external constraint binds (CA_t <= -4 or (reserves_t < 3 months and CA_t <= -2)); "
                "else fiscal_stabilization if pb_t < pb_star - 0.25 and debt_t >= 60, or inflation_t >= 10; "
                "else sustainable_growth"
            ),
            "cases": cases,
        }, f, indent=1, ensure_ascii=False)

    print(f"\nSaved corpus and {len(cases)} cases in {time.time()-t0:.1f}s")
    for c in cases:
        gt = c["ground_truth"]
        p = c["panel"][str(T)]
        print(f"  {c['case_id']} {c['iso3']}: g={p['g']:.2f} pi={p['pi']:.2f} d={p['d']:.2f} pb={p['pb']:.2f} "
              f"pb*={gt['pb_star_debt_stabilizing']:.2f} ca={p['ca']:.2f} res={p['res']:.2f} "
              f"ext={gt['external_constraint_binds']} A={c['declared_purpose_A']} t1_stress={gt['t1_realized_stress']}")


if __name__ == "__main__":
    main()
