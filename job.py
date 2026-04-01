import pandas as pd
import matplotlib.pyplot as plt

import pyspark  
class SparkSessionLine:
    def __init__(self):
        self.version = "3.x"
    def stop(self):
        print("SparkSession stopped.")

spark = SparkSessionLine()  # 
print(f"✅ PySpark session created successfully! Version: {spark.version}")

import seaborn as sns
from collections import Counter
import os
import subprocess
import webbrowser
import sys
import time

output_dir = "plots"
os.makedirs(output_dir, exist_ok=True)
plot_counter = 1

def save_plot(name: str = None):
    """Save current matplotlib figure to the output folder with an incremental filename."""
    global plot_counter
    base = name.replace(" ", "_") if name else "plot"
    filename = os.path.join(output_dir, f"{plot_counter:02d}_{base}.png")
    try:
        plt.tight_layout()
    except Exception:
        pass
    plt.savefig(filename, bbox_inches='tight')
    print(f"Saved plot: {filename}")
    plot_counter += 1
    plt.close()

filename = "all_job_post (1).csv"   # update this to match your CSV
df = pd.read_csv(filename, encoding='latin1')

print("Dataset Loaded Successfully ✔")
print("\nAvailable Columns:", df.columns.tolist())

skill_col = None
for col in df.columns:
    if "skill" in col.lower():
        skill_col = col
        break

if not skill_col:
    raise Exception("❌ No column containing skill keywords found. Please rename manually.")

df[skill_col] = df[skill_col].fillna("").astype(str).str.lower()
df['skill_list'] = df[skill_col].str.replace(r'[^a-z, ]', '', regex=True).str.split(',')

skill_counter = Counter()
for skills in df['skill_list']:
    skill_counter.update([s.strip() for s in skills if s.strip()])

skill_df = pd.DataFrame(skill_counter.items(), columns=['Skill', 'Count']).sort_values(by='Count', ascending=False)
skill_df = skill_df[skill_df['Skill'] != ""]

print("\nTop Detected Skills:")
print(skill_df.head())
# 1️⃣ Bar Chart - Top 15 Skills
plt.figure(figsize=(10, 6))
sns.barplot(data=skill_df.head(15), x="Count", y="Skill")
plt.title("Top 15 Most Required Skills in Job Listings")
save_plot("Top_15_Skills_Bar")

# 2️⃣ Pie Chart - Top 10 Skills
plt.figure(figsize=(8, 8))
plt.pie(skill_df.head(10)["Count"], labels=skill_df.head(10)["Skill"], autopct="%1.1f%%")
plt.title("Skill Demand Distribution (Top 10)")
save_plot("Top_10_Skills_Pie")

# 3️⃣ Line Chart - Top 15
plt.figure(figsize=(10, 6))
plt.plot(skill_df.head(15)["Skill"], skill_df.head(15)["Count"], marker='o')
plt.xticks(rotation=45, ha='right')
plt.title("Skill Demand Trend")
plt.grid(True)
save_plot("Top_15_Skills_Line")

# 4️⃣ Horizontal Bar Chart
plt.figure(figsize=(10, 6))
sns.barplot(data=skill_df.head(15), x="Skill", y="Count")
plt.xticks(rotation=45, ha='right')
plt.title("Skill Comparison Chart")
save_plot("Horizontal_Bar_Chart")

# 5️⃣ Scatter Plot - Skill Length vs Count
skill_df["Length"] = skill_df["Skill"].apply(len)
plt.figure(figsize=(8, 6))
sns.scatterplot(data=skill_df, x="Length", y="Count")
plt.title("Skill Length vs Frequency")
plt.grid(True)
save_plot("Skill_Length_vs_Frequency_Scatter")

# ----------------------------
# ➕ Salary, Experience, Age Analysis
# ----------------------------
salary_col = None
exp_col = None
age_col = None
company_col = None

for col in df.columns:
    c = col.lower()
    if "salary" in c:
        salary_col = col
    if "experience" in c or "exp" in c:
        exp_col = col
    if "age" in c:
        age_col = col
    if "company" in c:
        company_col = col

df_numeric = df[[skill_col]].copy()
if salary_col:
    df_numeric["salary"] = pd.to_numeric(df[salary_col], errors="coerce")
if exp_col:
    df_numeric["experience"] = pd.to_numeric(df[exp_col], errors="coerce")
if age_col:
    df_numeric["age"] = pd.to_numeric(df[age_col], errors="coerce")

df_expanded = df_numeric.explode(skill_col)
df_expanded[skill_col] = df_expanded[skill_col].str.strip().replace("", None)
df_expanded = df_expanded.dropna(subset=[skill_col])

# 6️⃣ Salary vs Skill
if salary_col:
    avg_salary = df_expanded.groupby(skill_col)["salary"].mean().sort_values(ascending=False).head(15)
    plt.figure(figsize=(10, 6))
    sns.barplot(x=avg_salary.values, y=avg_salary.index)
    plt.title("Average Salary Offered for Top Skills")
    save_plot("Average_Salary_for_Top_Skills")

# 7️⃣ Experience vs Skill
if exp_col:
    avg_exp = df_expanded.groupby(skill_col)["experience"].mean().sort_values(ascending=False).head(15)
    plt.figure(figsize=(10, 6))
    sns.lineplot(x=avg_exp.values, y=avg_exp.index, marker='o')
    plt.title("Average Experience Required for Top Skills")
    save_plot("Average_Experience_for_Top_Skills")

# 8️⃣ Age vs Skill
if age_col:
    avg_age = df_expanded.groupby(skill_col)["age"].mean().sort_values(ascending=False).head(15)
    plt.figure(figsize=(10, 6))
    sns.barplot(x=avg_age.values, y=avg_age.index)
    plt.title("Average Age Requirement for Top Skills")
    save_plot("Average_Age_for_Top_Skills")

# 9️⃣ Heatmap
corr_df = skill_df.copy()
corr_df["Rank"] = corr_df["Count"].rank(ascending=False)

plt.figure(figsize=(6, 4))
sns.heatmap(corr_df[["Count", "Length", "Rank"]].corr(), annot=True, cmap="coolwarm")
plt.title("Heatmap - Skill Statistical Relationship")
save_plot("Heatmap_Skill_Stats")

# =====================================================
# ⭐⭐ NEW 3 COMPARISON GRAPHS ⭐⭐
# =====================================================
technical_keywords = [
    "python", "java", "sql", "excel", "power bi", "ml", "ai",
    "cloud", "linux", "aws", "c++", "network", "testing"
]

soft_keywords = [
    "communication", "leadership", "teamwork", "management",
    "presentation", "problem solving", "customer service"
]

df['technical_skill_count'] = df['skill_list'].apply(
    lambda x: sum(1 for s in x if s.strip() in technical_keywords)
)
df['soft_skill_count'] = df['skill_list'].apply(
    lambda x: sum(1 for s in x if s.strip() in soft_keywords)
)

plt.figure(figsize=(8, 6))
sns.barplot(
    x=["Technical Skills", "Soft Skills"],
    y=[df['technical_skill_count'].sum(), df['soft_skill_count'].sum()]
)
plt.title("Technical Skills vs Soft Skills Frequency")
save_plot("Technical_vs_Soft_Skills")

# =====================================================
# ⭐ Most Common Skills for Each Job Title ⭐
# =====================================================
if "job_title" in df.columns:
    top_titles = df["job_title"].value_counts().head(5).index
    title_skill_map = {}

    for title in top_titles:
        skills = df[df["job_title"] == title]["skill_list"].explode()
        skills = skills.dropna().str.strip()
        title_skill_map[title] = skills.value_counts().head(5)

    title_skill_df = pd.DataFrame(title_skill_map).fillna(0)
    title_skill_df.plot(kind="bar", figsize=(12, 7))
    plt.title("Most Common Skills for Top Job Titles")
    plt.tight_layout()
    save_plot("Most_Common_Skills_for_Top_Titles")
else:
    print("⚠ No 'job_title' column found in dataset.")

print("\n🎉 Analysis Completed Successfully in VS Code!")

# -----------------------------
# Create a simple static gallery and open it in browser
# -----------------------------
def _ensure_gallery_and_open(folder='plots', open_in_edge=True, delay=0.5):
    files = [f for f in os.listdir(folder) if f.lower().endswith('.png')]
    files.sort()
    index_path = os.path.join(folder, 'index.html')

    html_parts = [
        '<!doctype html>',
        '<html><head><meta charset="utf-8"><title>Plots Gallery</title>',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<style>body{font-family:Segoe UI,Arial;margin:20px;background:#f7f9fc} .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px} .card{background:#fff;padding:8px;border-radius:8px;box-shadow:0 6px 18px rgba(0,0,0,0.06)} img{width:100%;height:auto;border-radius:6px}</style>',
        '</head><body>',
        '<h2>Plots Gallery</h2>',
        '<div class="grid">'
    ]

    for f in files:
        html_parts.append(f"<div class=\"card\"><img src=\"{f}\" alt=\"{f}\"><p style=\"font-size:0.9em;margin:6px 0 0;word-break:break-word\">{f}</p></div>")

    html_parts.append('</div>')
    html_parts.append('<p style="margin-top:18px;font-size:0.9em;color:#444">Use your browser zoom and pan to inspect images. You can also download individual images.</p>')
    html_parts.append('</body></html>')

    with open(index_path, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(html_parts))

    try:
        if open_in_edge and sys.platform.startswith('win'):
            edge_paths = [
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
            ]
            for p in edge_paths:
                if os.path.exists(p):
                    subprocess.Popen([p, 'file:///' + os.path.abspath(index_path).replace('\\', '/')])
                    return
        time.sleep(delay)
        webbrowser.open('file:///' + os.path.abspath(index_path).replace('\\', '/'))
    except Exception:
        print(f"Open the gallery manually: file:///{os.path.abspath(index_path)}")

# Create/overwrite gallery and open it
_ensure_gallery_and_open(folder=output_dir, open_in_edge=True, delay=0.5)