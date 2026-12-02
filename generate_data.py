"""Generate SYNTHETIC raw data for the campaign analysis.

Every number here is randomly generated. The workbooks copy the *layout and
messiness* of the real campaign exports so the cleaning and analysis code can
be shared without sharing confidential data:

  - one sheet that holds two separate tables plus a totals row
  - player names buried inside free-text fields
  - creative and player combined in one column
  - placeholder values ("-", "Unknown", lowercase "unknown")
  - different platforms defining a "view" differently (3-second vs. 2-second)
  - a summary sheet with three small tables stacked on top of each other

Run:  python generate_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook

SEED = 2025
RAW = Path(__file__).parent / "data" / "raw"
rng = np.random.default_rng(SEED)

PLAYERS = [f"Player {i}" for i in range(1, 6)]
YOUTUBE_PLAYERS = ["Player 1", "Player 2", "Player 4", "Player 5"]   # one player had no YouTube episode
CREATIVES = ["Prospects Series", "Draft Call Moments", "Drafted Social Cutdown 1",
             "Drafted Social Cutdown 2", "Drafted Social Cutdown 3"]
AGES = ["13-17", "18-24", "25-34", "35-44", "45-54", "55-64", "65+"]
AGE_WEIGHT = dict(zip(AGES, [0.5, 1.6, 1.3, 0.8, 0.5, 0.3, 0.2]))

# Random strengths so each player and creative performs differently (randomly)
reach = dict(zip(PLAYERS, rng.uniform(0.6, 1.5, 5)))
hold = dict(zip(PLAYERS, rng.uniform(0.75, 1.3, 5)))
click = dict(zip(PLAYERS, rng.uniform(0.7, 1.4, 5)))
CREATIVE_FX = {  # view rate, completion, clicks
    "Prospects Series": (1.0, 1.0, 0.9),
    "Draft Call Moments": (1.15, 0.9, 1.0),
    "Drafted Social Cutdown 1": (1.3, 0.8, 1.3),
    "Drafted Social Cutdown 2": (0.95, 1.15, 0.95),
    "Drafted Social Cutdown 3": (0.85, 1.3, 0.85),
}
noise = lambda lo=0.8, hi=1.2: rng.uniform(lo, hi)


def write_blocks(path: Path, sheet: str, blocks: list[tuple[int, pd.DataFrame | list]]):
    """Write tables or text rows into one sheet at given (0-based) row positions."""
    wb = Workbook()
    ws = wb.active
    ws.title = sheet
    for start_row, content in blocks:
        if isinstance(content, pd.DataFrame):
            rows = [list(content.columns)] + content.astype(object).where(content.notna(), None).values.tolist()
        else:
            rows = [content]
        for r, values in enumerate(rows):
            for c, v in enumerate(values):
                ws.cell(row=start_row + r + 1, column=c + 1, value=v)
    wb.save(path)


# ------------------------------------------------------------------ Instagram (Meta export)
def instagram() -> pd.DataFrame:
    rows = []
    for p in PLAYERS:
        for cr in CREATIVES:
            vr, comp, clk = CREATIVE_FX[cr]
            for age in AGES + ["Unknown"]:
                for gender in ["female", "male", "unknown"]:
                    g = {"female": 0.7, "male": 1.3, "unknown": 0.08}[gender]
                    a = AGE_WEIGHT.get(age, 0.1)
                    imp = round(5200 * reach[p] * a * g * noise(0.7, 1.3))
                    reach_n = round(imp * noise(0.55, 0.8))
                    plays3 = round(imp * 0.28 * vr * noise())
                    plays100 = round(plays3 * 0.18 * comp * hold[p] * noise())
                    rows.append({
                        "Reporting starts": "2025-04-01", "Reporting ends": "2025-06-30",
                        "Ad Set Name": f"{cr} - {p}", "Talent": p, "Age": age, "Gender": gender,
                        "Reach": reach_n, "Impressions": imp,
                        "3-second video plays": plays3, "Video plays at 100%": plays100,
                        "Post engagements": round(plays3 * 0.09 * noise(0.6, 1.4)),
                        "Clicks (all)": round(imp * 0.004 * clk * click[p] * noise(0.6, 1.4)),
                    })
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ TikTok (TikTok Ads export)
def tiktok() -> pd.DataFrame:
    rows = []
    series_of = {"Prospects Series": "Prospects", "Draft Call Moments": "Draft Call",
                 "Drafted Social Cutdown 1": "Drafted", "Drafted Social Cutdown 2": "Drafted",
                 "Drafted Social Cutdown 3": "Drafted"}
    for p in PLAYERS:
        for cr in CREATIVES:
            vr, comp, clk = CREATIVE_FX[cr]
            for age in AGES[1:] + ["Unknown", "-"]:            # TikTok has no 13-17 ad delivery
                for gender in ["Female", "Male", "Unknown", "-"]:
                    g = {"Female": 0.8, "Male": 1.25, "Unknown": 0.06, "-": 0.03}[gender]
                    a = AGE_WEIGHT.get(age, 0.08)
                    imp = round(8800 * reach[p] * a * g * noise(0.7, 1.3))
                    views = round(imp * 0.42 * vr * noise())
                    v2 = round(views * noise(0.78, 0.86))
                    v6 = round(v2 * noise(0.45, 0.6))
                    v25 = round(v2 * noise(0.55, 0.65))
                    v50 = round(v25 * noise(0.55, 0.65))
                    v75 = round(v50 * noise(0.6, 0.7))
                    v100 = round(v75 * 0.55 * comp * hold[p] * noise(0.85, 1.15))
                    clicks = round(imp * 0.0045 * clk * click[p] * noise(0.6, 1.4))
                    rows.append({
                        "Ad group name": f"{p} - {series_of[cr]} - Athletes First",
                        "Ad name": cr, "Talent": p, "Age": age, "Gender": gender,
                        "Impressions": imp, "Reach": round(imp * noise(0.6, 0.8)),
                        "Video views": views, "2-second video views": v2, "6-second video views": v6,
                        "Video views at 25%": v25, "Video views at 50%": v50,
                        "Video views at 75%": v75, "Video views at 100%": min(v100, v75),
                        "Average play time per video view": round(4.5 * comp * hold[p] * noise(), 2),
                        "Earned views": round(views * noise(0.01, 0.04)),
                        "Clicks (all)": clicks,
                        "CTR (all)": round(clicks / imp, 4) if imp else 0,
                    })
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ YouTube (Google Ads audience report)
def youtube() -> pd.DataFrame:
    segments = {  # impression weight, CTR multiplier
        "Media & Entertainment": (1.6, 0.8), "Sports & Fitness": (1.4, 1.0),
        "Football Stats Fans": (0.45, 1.9), "Sports Fans": (1.1, 1.1),
        "Fashion & Style Enthusiasts": (0.7, 0.9), "Young Adults (18-24)": (0.9, 1.0),
        "People not in audiences": (0.5, 0.6),
    }
    rows = []
    for p in YOUTUBE_PLAYERS:
        for ad_group, w in [("Full Episode", 1.0), ("Highlights :30", 0.8), ("Bumper :06", 1.3)]:
            for seg, (sw, sc) in segments.items():
                imp = round(21000 * reach[p] * w * sw * noise(0.7, 1.3))
                clicks = round(imp * 0.0022 * sc * click[p] * noise(0.6, 1.4))
                rows.append({"Audience segment": seg,
                             "Campaign": f"Brand Draft 2025 | Drafted Series | {p} | Awareness",
                             "Ad group": ad_group, "Impr.": imp, "Clicks": clicks,
                             "CTR": round(clicks / imp, 4) if imp else 0})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ Boosting schedule (2 tables in 1 sheet)
def boosting_schedule(ig: pd.DataFrame, tt: pd.DataFrame, yt: pd.DataFrame):
    rows = []
    for platform, df, views_col in [("Instagram", ig, "3-second video plays"), ("TikTok", tt, "Video views")]:
        for (cr, p), g in df.assign(cr=df["Ad Set Name" if platform == "Instagram" else "Ad name"]
                                    .str.split(" - ").str[0]).groupby(["cr", "Talent"]):
            paid = int(g[views_col].sum() * noise(0.85, 0.95))
            rows.append({"Post Details by Talent": f"{p.upper() if rng.random() < 0.2 else p}: {cr} ({platform} Reel)"
                         if platform == "Instagram" else f"{p} — {cr} | TT in-feed",
                         "Platform": platform, "Planned Paid Delivery": int(paid * noise(0.9, 1.1)),
                         "Actual Paid Delivery": paid})
        for k in range(1, 7):     # group posts featuring several players
            delivered = rng.random() > 0.35
            rows.append({"Post Details by Talent": f"Multi Player: Draft Week Recap #{k} ({platform})",
                         "Platform": platform, "Planned Paid Delivery": int(rng.integers(20000, 60000)),
                         "Actual Paid Delivery": int(rng.integers(15000, 55000)) if delivered else "-"})
    social = pd.DataFrame(rows)
    numeric = pd.to_numeric(social["Actual Paid Delivery"], errors="coerce")
    total = {"Post Details by Talent": None, "Platform": None,
             "Planned Paid Delivery": int(social["Planned Paid Delivery"].sum()),
             "Actual Paid Delivery": int(numeric.sum())}
    social = pd.concat([social, pd.DataFrame([total])], ignore_index=True)      # 62 posts + totals row

    yt_rows = [{"Post Details by Talent": f"Drafted Series Ep. — {p} (YouTube :30 + full)", "Platform": "YouTube",
                "Planned Paid Delivery": None,
                "Actual Paid Delivery": int(yt[yt["Campaign"].str.contains(p)]["Impr."].sum() * noise(0.12, 0.2))}
               for p in YOUTUBE_PLAYERS]
    yt_tbl = pd.DataFrame(yt_rows)
    yt_tbl.loc[len(yt_tbl)] = [None, None, None, int(yt_tbl["Actual Paid Delivery"].sum())]   # totals row

    write_blocks(RAW / "boosting_schedule.xlsx", "Social Boosting Schedule", [
        (0, ["SOCIAL BOOSTING SCHEDULE — Brand x Rising Athletes (Draft 2025)"]),
        (1, ["Flight: Apr 1 – Jun 30, 2025"]),
        (2, ["Delivery = paid video views. '-' = post not boosted."]),
        (4, social),                     # header on row 4, 62 posts + totals = 63 rows
        (68, ["YOUTUBE"]),
        (69, yt_tbl),                    # header on row 69, 4 episodes + totals = 5 rows
    ])
    return social, yt_tbl


# ------------------------------------------------------------------ Final summary (3 tables stacked)
def final_summary(ig: pd.DataFrame, tt: pd.DataFrame, yt: pd.DataFrame, yt_paid: pd.DataFrame):
    def social_table(df, views, complete, label):
        g = df.groupby("Talent")[["Impressions", views, complete, "Clicks (all)"]].sum()
        return pd.DataFrame({
            "Talent": [f"{p} ({label})" for p in g.index],
            "Impressions": g["Impressions"].values,
            "Video Views": g[views].values,
            "VTR": (g[complete] / g["Impressions"]).round(4).values,
            "CTR": (g["Clicks (all)"] / g["Impressions"]).round(4).values,
            "Video View Rate": (g[views] / g["Impressions"]).round(4).values,
            "Video Completion Rate": (g[complete] / g[views]).round(4).values,
        })

    ig_tbl = social_table(ig, "3-second video plays", "Video plays at 100%", "IG")
    tt_tbl = social_table(tt, "Video views", "Video views at 100%", "TT")
    ytg = yt.assign(Talent=yt["Campaign"].str.extract(r"(Player \d)")[0]).groupby("Talent")[["Impr.", "Clicks"]].sum()
    paid = yt_paid.dropna(subset=["Post Details by Talent"]).assign(
        Talent=lambda d: d["Post Details by Talent"].str.extract(r"(Player \d)")[0]).set_index("Talent")["Actual Paid Delivery"]
    yt_tbl = pd.DataFrame({
        "Talent": [f"{p} - YouTube" for p in ytg.index],
        "Impressions": ytg["Impr."].values,
        "Video Views": paid.reindex(ytg.index).values,
        "VTR": (paid.reindex(ytg.index) / ytg["Impr."]).round(4).values,
        "CTR": (ytg["Clicks"] / ytg["Impr."]).round(4).values,
    })
    tt_tbl["Video Completion Rate"] = tt_tbl["Video Completion Rate"].astype(object)
    tt_tbl.loc[2, "Video Completion Rate"] = "-"          # a placeholder left in the summary

    write_blocks(RAW / "final_platform_summary.xlsx", "Summary", [
        (0, ig_tbl),      # rows 0-5
        (8, ["TIKTOK"]),
        (9, tt_tbl),      # rows 9-14
        (17, ["YOUTUBE"]),
        (18, yt_tbl),     # rows 18-22
    ])


def save_sheet(df: pd.DataFrame, name: str, sheet: str):
    with pd.ExcelWriter(RAW / name) as xw:
        df.to_excel(xw, sheet_name=sheet, index=False)


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    for old in RAW.glob("*.xlsx"):
        old.unlink()
    ig, tt, yt = instagram(), tiktok(), youtube()
    save_sheet(ig, "instagram_ads_export.xlsx", "Ads")
    save_sheet(tt, "tiktok_ads_export.xlsx", "Ad groups")
    save_sheet(yt, "youtube_audiences.xlsx", "Audiences")
    _, yt_paid = boosting_schedule(ig, tt, yt)
    final_summary(ig, tt, yt, yt_paid)
    print("Synthetic raw workbooks written to", RAW)
    for f in sorted(RAW.glob("*.xlsx")):
        print("  ", f.name)
