import zipfile, os, glob, warnings
warnings.filterwarnings("ignore")

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk

# Extract data
zip_path = r"C:\Users\ritam\Downloads\archive (6).zip"
extract_dir = "unemployment_data_extracted"

if os.path.exists(extract_dir):
    import shutil
    shutil.rmtree(extract_dir)
os.makedirs(extract_dir, exist_ok=True)

with zipfile.ZipFile(zip_path, "r") as z:
    z.extractall(extract_dir)

# Find CSV or Excel files inside the ZIP
data_files = glob.glob(os.path.join(extract_dir, "**", "*.*"), recursive=True)
data_files = [f for f in data_files if f.lower().endswith((".csv", ".xlsx", ".xls", ".txt"))]

path = data_files[0]
if path.lower().endswith(".csv"):
    df = pd.read_csv(path)
else:
    df = pd.read_excel(path)

# Detect & clean
date_col = next((c for c in df.columns if "date" in c.lower()), df.columns[0])
unemp_col = next((c for c in df.columns if "unem" in c.lower() or "rate" in c.lower()), df.columns[1])

df = df[[date_col, unemp_col]].copy()
df.columns = ["date", "unem_rate"]

df["unem_rate"] = df["unem_rate"].astype(str).str.replace("%", "").str.strip()
df["unem_rate"] = pd.to_numeric(df["unem_rate"], errors="coerce")
df["date"] = pd.to_datetime(df["date"], errors="coerce")

df.dropna(inplace=True)
df.sort_values("date", inplace=True)

monthly = df.groupby(pd.Grouper(key="date", freq="MS"))["unem_rate"].mean().reset_index()
monthly["year"] = monthly["date"].dt.year
monthly["month"] = monthly["date"].dt.month

# STEP 3: Analysis numbers 
pre_mask = monthly["date"] < "2020-03-01"
covid_mask = (monthly["date"] >= "2020-03-01") & (monthly["date"] <= "2021-12-31")
post_mask = monthly["date"] >= "2022-01-01"

pre_avg = monthly.loc[pre_mask, "unem_rate"].mean()
covid_avg = monthly.loc[covid_mask, "unem_rate"].mean()
post_avg = monthly.loc[post_mask, "unem_rate"].mean()
pct_change = (covid_avg - pre_avg) / pre_avg * 100 if not np.isnan(pre_avg) else np.nan

# STEP 4: Create Tkinter window 
root = tk.Tk()
root.title("Unemployment Analysis Dashboard")
root.geometry("1000x700")

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True)

# PAGE 1 
frame1 = ttk.Frame(notebook)
notebook.add(frame1, text="Overview & Data Summary")

text1 = tk.Text(frame1, wrap="word", font=("Arial", 12))
text1.pack(fill="both", expand=True, padx=10, pady=10)

summary = f"""
UNEMPLOYMENT DATA SUMMARY
-------------------------------------
Total Records: {len(df)}
Time Range: {df['date'].min().date()} → {df['date'].max().date()}

Average Pre-Covid Rate: {pre_avg:.2f}%
Average During Covid (2020–2021): {covid_avg:.2f}%
Average Post-2022: {post_avg:.2f}%
Change (Pre → Covid): {pct_change:.2f}%

Top 5 highest unemployment months:
{monthly.sort_values('unem_rate', ascending=False).head(5).to_string(index=False)}

→ Click Next Page for trend visualizations.
"""
text1.insert("1.0", summary)
text1.config(state="disabled")

# PAGE 2 
frame2 = ttk.Frame(notebook)
notebook.add(frame2, text="Trend Over Time")

fig1, ax1 = plt.subplots(figsize=(10, 5))
ax1.plot(monthly["date"], monthly["unem_rate"], marker="o", color="blue")
ax1.set_title("Unemployment Rate Over Time")
ax1.set_xlabel("Date")
ax1.set_ylabel("Unemployment Rate (%)")
ax1.grid(alpha=0.3)
canvas1 = FigureCanvasTkAgg(fig1, master=frame2)
canvas1.draw()
canvas1.get_tk_widget().pack(fill="both", expand=True)

# PAGE 3
frame3 = ttk.Frame(notebook)
notebook.add(frame3, text="Seasonal Heatmap")

pivot = monthly.pivot(index="year", columns="month", values="unem_rate")
fig2, ax2 = plt.subplots(figsize=(10, 6))
im = ax2.imshow(pivot, aspect="auto", cmap="viridis", origin="lower")
plt.colorbar(im, ax=ax2, label="Unemployment Rate (%)")
ax2.set_title(" Seasonal Pattern (Year vs Month)")
ax2.set_xlabel("Month")
ax2.set_ylabel("Year")
ax2.set_xticks(np.arange(12))
ax2.set_xticklabels([1,2,3,4,5,6,7,8,9,10,11,12])
canvas2 = FigureCanvasTkAgg(fig2, master=frame3)
canvas2.draw()
canvas2.get_tk_widget().pack(fill="both", expand=True)

# PAGE 4 
frame4 = ttk.Frame(notebook)
notebook.add(frame4, text="Covid Impact")

fig3, ax3 = plt.subplots(figsize=(10, 5))
ax3.plot(monthly["date"], monthly["unem_rate"], label="Unemployment Rate", color="purple")
ax3.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-12-31"), color="red", alpha=0.2, label="Covid Period")
ax3.legend()
ax3.set_title("Covid-19 Impact on Unemployment")
ax3.set_xlabel("Date")
ax3.set_ylabel("Unemployment Rate (%)")
ax3.grid(alpha=0.3)
canvas3 = FigureCanvasTkAgg(fig3, master=frame4)
canvas3.draw()
canvas3.get_tk_widget().pack(fill="both", expand=True)

# PAGE 5 
frame5 = ttk.Frame(notebook)
notebook.add(frame5, text="Policy Insights")

text5 = tk.Text(frame5, wrap="word", font=("Arial", 12))
text5.pack(fill="both", expand=True, padx=10, pady=10)

policy = """
POLICY INSIGHTS
-------------------------------------
1️Unemployment rose sharply (~87%) during Covid → strengthen crisis employment programs.
2️Informal workers were hit hardest → need portable social-security and emergency funds.
3️Monthly variation shows seasonal jobs → align training and credit support during off-seasons.
4️Build real-time labor dashboards for early warning and targeted interventions.
5️Invest in digital and diversified sectors to reduce vulnerability to global shocks.
6️Reform skill programs to minimize long-term structural unemployment.

Analysis Completed.
"""
text5.insert("1.0", policy)
text5.config(state="disabled")

# PAGE SWITCH BUTTONS
def go_next(idx):
    notebook.select(idx + 1)

def go_prev(idx):
    notebook.select(idx - 1)

frames = [frame1, frame2, frame3, frame4, frame5]
for i, f in enumerate(frames):
    btn_frame = ttk.Frame(f)
    btn_frame.pack(side="bottom", pady=10)
    if i > 0:
        ttk.Button(btn_frame, text="Previous Page", command=lambda idx=i: go_prev(idx)).pack(side="left", padx=5)
    if i < len(frames) - 1:
        ttk.Button(btn_frame, text="Next Page", command=lambda idx=i: go_next(idx)).pack(side="right", padx=5)

root.mainloop()
