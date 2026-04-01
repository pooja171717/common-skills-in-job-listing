"""
================================================================================
UNIFIED DASHBOARD LAUNCHER
================================================================================
This script automatically:
1. Starts the interactive Flask dashboard server
2. Opens Microsoft Edge browser to http://127.0.0.1:5000
3. Shows detailed terminal output with data analysis
4. Displays 8 interactive Plotly charts that update with your data
================================================================================
"""

import os
import sys
import time
import subprocess
import webbrowser
import threading
import pandas as pd
import plotly.graph_objects as go
from collections import Counter
from flask import Flask, render_template, jsonify

app = Flask(__name__)

# =====================================================
# DATA LOADING AND PROCESSING
# =====================================================

def load_and_process_data():
    """Load CSV and prepare all data for visualizations"""
    filename = "all_job_post (1).csv"
    
    print("\n" + "="*80)
    print("📂 LOADING DATA")
    print("="*80)
    
    try:
        df = pd.read_csv(filename, encoding='latin1')
        print(f"✓ Loaded CSV: {filename}")
        print(f"  Total rows: {len(df)}")
        print(f"  Total columns: {len(df.columns)}")
    except FileNotFoundError:
        raise Exception(f"CSV file '{filename}' not found in current directory")
    
    # Find skill column
    skill_col = None
    for col in df.columns:
        if "skill" in col.lower():
            skill_col = col
            break
    
    if not skill_col:
        raise Exception("No column containing 'skill' found")
    
    print(f"✓ Found skill column: '{skill_col}'")
    
    # Clean and process skills
    df[skill_col] = df[skill_col].fillna("").astype(str).str.lower()
    df['skill_list'] = df[skill_col].str.replace(r'[^a-z, ]', '', regex=True).str.split(',')
    
    # Count skills
    skill_counter = Counter()
    for skills in df['skill_list']:
        skill_counter.update([s.strip() for s in skills if s.strip()])
    
    skill_df = pd.DataFrame(skill_counter.items(), columns=['Skill', 'Count']).sort_values(by='Count', ascending=False)
    skill_df = skill_df[skill_df['Skill'] != ""]
    skill_df["Length"] = skill_df["Skill"].apply(len)
    skill_df = skill_df.reset_index(drop=True)
    
    print(f"✓ Processed {len(skill_df)} unique skills")
    
    return df, skill_df, skill_col


# =====================================================
# CHART GENERATION WITH LOGGING
# =====================================================

def create_all_charts(df, skill_df, skill_col):
    """Create 8 charts with proper data handling and terminal logging"""
    charts = {}
    print("\n" + "="*80)
    print("📊 GENERATING INTERACTIVE DASHBOARD CHARTS")
    print("="*80)
    
    # ===== Chart 1: Pie Chart - Skill Demand Distribution =====
    try:
        top_8 = skill_df.head(8).reset_index(drop=True)
        labels_list = top_8['Skill'].tolist()
        values_list = top_8['Count'].tolist()
        
        fig1 = go.Figure(data=[
            go.Pie(
                labels=labels_list,
                values=values_list,
                marker=dict(colors=['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E2']),
                textposition='inside',
                textinfo='label+percent',
                hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>'
            )
        ])
        fig1.update_layout(
            title="1️⃣ Skill Demand Distribution (Top 8 Skills)",
            height=550,
            font=dict(size=11)
        )
        charts['chart1'] = fig1.to_html(include_plotlyjs=False, div_id="chart1")
        print(f"✓ Chart 1 (Pie Chart): Top 8 Skills | Total: {sum(values_list)} occurrences")
        for i, (skill, count) in enumerate(zip(labels_list, values_list), 1):
            print(f"  {i}. {skill}: {count}")
    except Exception as e:
        print(f"✗ Error in chart1: {e}")
        charts['chart1'] = "<p>Error generating chart 1</p>"
    
    # ===== Chart 2: Bar Chart - Top 15 Most Required Skills =====
    try:
        top_15 = skill_df.head(15).reset_index(drop=True)
        fig2 = go.Figure(data=[
            go.Bar(
                x=top_15['Count'].tolist(),
                y=top_15['Skill'].tolist(),
                orientation='h',
                marker_color='steelblue',
                hovertemplate='<b>%{y}</b><br>Count: %{x}<extra></extra>'
            )
        ])
        fig2.update_layout(
            title="2️⃣ Top 15 Most Required Skills in Job Listing",
            xaxis_title="Count",
            yaxis_title="Skill",
            height=550,
            showlegend=False
        )
        charts['chart2'] = fig2.to_html(include_plotlyjs=False, div_id="chart2")
        print(f"\n✓ Chart 2 (Bar Chart): Top 15 Skills | Range: {top_15['Count'].min()} - {top_15['Count'].max()}")
    except Exception as e:
        print(f"✗ Error in chart2: {e}")
        charts['chart2'] = "<p>Error generating chart 2</p>"
    
    # ===== Chart 3: Line Chart - Skill Demand Trend =====
    try:
        top_15_line = skill_df.head(15).reset_index(drop=True)
        x_data = top_15_line['Skill'].tolist()
        y_data = top_15_line['Count'].tolist()
        
        fig3 = go.Figure()
        fig3.add_trace(go.Scatter(
            x=x_data,
            y=y_data,
            mode='lines+markers',
            name='Skill Demand',
            line=dict(color='#2E86AB', width=4),
            marker=dict(size=10, color='#A23B72', line=dict(color='white', width=2)),
            fill='tozeroy',
            fillcolor='rgba(46, 134, 171, 0.2)',
            hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>'
        ))
        fig3.update_layout(
            title="3️⃣ Skill Demand Trend (Top 15)",
            xaxis_title="Skill",
            yaxis_title="Count",
            height=550,
            xaxis_tickangle=-45,
            hovermode='x unified',
            plot_bgcolor='rgba(240, 240, 240, 0.5)',
            xaxis=dict(showgrid=True, gridwidth=1, gridcolor='rgba(200, 200, 200, 0.3)'),
            yaxis=dict(showgrid=True, gridwidth=1, gridcolor='rgba(200, 200, 200, 0.3)')
        )
        charts['chart3'] = fig3.to_html(include_plotlyjs=False, div_id="chart3")
        print(f"✓ Chart 3 (Line Chart): Skill Demand Trend | Peak: {max(y_data)} | Min: {min(y_data)}")
    except Exception as e:
        print(f"✗ Error in chart3: {e}")
        charts['chart3'] = "<p>Error generating chart 3</p>"
    
    # ===== Chart 4: Bar Chart - Skill Comparison =====
    try:
        top_15 = skill_df.head(15).reset_index(drop=True)
        fig4 = go.Figure(data=[
            go.Bar(
                x=top_15['Skill'].tolist(),
                y=top_15['Count'].tolist(),
                marker_color='coral',
                hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>'
            )
        ])
        fig4.update_layout(
            title="4️⃣ Skill Comparison Chart",
            xaxis_title="Skill",
            yaxis_title="Count",
            height=550,
            xaxis_tickangle=-45,
            showlegend=False
        )
        charts['chart4'] = fig4.to_html(include_plotlyjs=False, div_id="chart4")
        print(f"✓ Chart 4 (Bar Chart): Skill Comparison | Total unique skills in view: 15")
    except Exception as e:
        print(f"✗ Error in chart4: {e}")
        charts['chart4'] = "<p>Error generating chart 4</p>"
    
    # ===== Chart 5: Scatter Plot - Skill Length vs Frequency =====
    try:
        scatter_df = skill_df[skill_df['Count'] > 0].copy().reset_index(drop=True)
        
        x_scatter = scatter_df['Length'].tolist()
        y_scatter = scatter_df['Count'].tolist()
        skill_names = scatter_df['Skill'].tolist()
        
        fig5 = go.Figure()
        fig5.add_trace(go.Scatter(
            x=x_scatter,
            y=y_scatter,
            mode='markers',
            marker=dict(
                size=8,
                color=y_scatter,
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="Count", thickness=15, len=0.7),
                line=dict(color='white', width=0.5),
                opacity=0.8
            ),
            text=skill_names,
            hovertemplate='<b>%{text}</b><br>Length: %{x} chars<br>Count: %{y}<extra></extra>'
        ))
        fig5.update_layout(
            title="5️⃣ Skill Length vs Frequency (Scatter Plot)",
            xaxis_title="Skill Name Length (characters)",
            yaxis_title="Frequency (Count)",
            height=550,
            hovermode='closest',
            plot_bgcolor='rgba(240, 240, 240, 0.5)',
            xaxis=dict(showgrid=True, gridwidth=1, gridcolor='rgba(200, 200, 200, 0.3)'),
            yaxis=dict(showgrid=True, gridwidth=1, gridcolor='rgba(200, 200, 200, 0.3)')
        )
        charts['chart5'] = fig5.to_html(include_plotlyjs=False, div_id="chart5")
        print(f"\n✓ Chart 5 (Scatter Plot): Skill Length vs Frequency")
        print(f"  Total data points: {len(scatter_df)} | Length range: {min(x_scatter)}-{max(x_scatter)} chars")
        print(f"  Count range: {min(y_scatter)}-{max(y_scatter)}")
    except Exception as e:
        print(f"✗ Error in chart5: {e}")
        charts['chart5'] = "<p>Error generating chart 5</p>"
    
    # ===== Chart 6: Bar Chart - Technical vs Soft Skills =====
    try:
        technical_keywords = [
            "python", "java", "sql", "excel", "power bi", "ml", "ai",
            "cloud", "linux", "aws", "c++", "network", "testing", "javascript"
        ]
        
        soft_keywords = [
            "communication", "leadership", "teamwork", "management",
            "presentation", "problem solving", "customer service", "time management"
        ]
        
        df['technical_count'] = df['skill_list'].apply(
            lambda x: sum(1 for s in x if s.strip() in technical_keywords)
        )
        df['soft_count'] = df['skill_list'].apply(
            lambda x: sum(1 for s in x if s.strip() in soft_keywords)
        )
        
        tech_total = int(df['technical_count'].sum())
        soft_total = int(df['soft_count'].sum())
        
        fig6 = go.Figure(data=[
            go.Bar(
                x=["Technical Skills", "Soft Skills"],
                y=[tech_total, soft_total],
                marker_color=['#1f77b4', '#ff7f0e'],
                text=[tech_total, soft_total],
                textposition='outside'
            )
        ])
        fig6.update_layout(
            title="6️⃣ Technical Skills vs Soft Skills Frequency",
            yaxis_title="Total Count",
            height=550,
            showlegend=False
        )
        charts['chart6'] = fig6.to_html(include_plotlyjs=False, div_id="chart6")
        print(f"✓ Chart 6 (Bar Chart): Technical vs Soft Skills | Technical: {tech_total} | Soft: {soft_total}")
    except Exception as e:
        print(f"✗ Error in chart6: {e}")
        charts['chart6'] = "<p>Error generating chart 6</p>"
    
    # ===== Chart 7: Bar Chart - Most Common Skills for Top Job Titles =====
    try:
        if "job_title" in df.columns:
            top_titles = df["job_title"].astype(str).value_counts().head(5).index.tolist()
            
            all_skills = Counter()
            title_skill_counts = {}
            for title in top_titles:
                skills = df[df["job_title"].astype(str) == title]["skill_list"].explode()
                skills = skills.dropna().str.strip()
                counts = skills.value_counts()
                title_skill_counts[title] = counts
                all_skills.update(counts.to_dict())
            
            top_skills = [s for s, _ in all_skills.most_common(8)]
            
            bar_data = []
            for title in top_titles:
                counts = [title_skill_counts.get(title, pd.Series()).get(skill, 0) for skill in top_skills]
                bar_data.append(go.Bar(x=top_skills, y=counts, name=str(title)))
            
            fig7 = go.Figure(data=bar_data)
            fig7.update_layout(
                title="7️⃣ Most Common Skills for Top Job Titles",
                xaxis_title="Skill",
                yaxis_title="Frequency",
                height=550,
                barmode='group',
                xaxis_tickangle=-45
            )
        else:
            top_15 = skill_df.head(15)
            fig7 = go.Figure(data=[go.Bar(x=top_15['Skill'].tolist()[:5], y=top_15['Count'].tolist()[:5], marker_color='purple')])
            fig7.update_layout(title="7️⃣ Top Skills", height=550, xaxis_tickangle=-45, showlegend=False)
        
        charts['chart7'] = fig7.to_html(include_plotlyjs=False, div_id="chart7")
        if "job_title" in df.columns:
            print(f"\n✓ Chart 7 (Grouped Bar Chart): Most Common Skills for Top Job Titles")
            print(f"  Job titles analyzed: {len(top_titles)} | Top skills shown: {len(top_skills)}")
            for title in top_titles:
                print(f"    - {title}")
        else:
            print(f"\n✓ Chart 7 (Bar Chart): Top Skills (job_title column not found)")
    except Exception as e:
        print(f"✗ Error in chart7: {e}")
        charts['chart7'] = "<p>Error generating chart 7</p>"
    
    # ===== Chart 8: Heatmap - Skill Statistical Relations =====
    try:
        corr_df = skill_df.copy()
        corr_df["Rank"] = corr_df["Count"].rank(ascending=False)
        
        # Calculate correlation matrix for the entire dataset
        corr_matrix = corr_df[["Count", "Length", "Rank"]].corr()
        
        print(f"\n✓ Chart 8 (Heatmap): Skill Statistical Relations")
        print(f"  Total unique skills: {len(corr_df)}")
        print(f"  Correlation Matrix (for {len(corr_df)} skills):")
        print(f"    Count vs Length: {corr_matrix.loc['Count', 'Length']:.4f}")
        print(f"    Count vs Rank: {corr_matrix.loc['Count', 'Rank']:.4f}")
        print(f"    Length vs Rank: {corr_matrix.loc['Length', 'Rank']:.4f}")
        
        # Create heatmap with correlation values
        fig8 = go.Figure(data=go.Heatmap(
            z=corr_matrix.values.tolist(),
            x=["Count (Frequency)", "Length (Char)", "Rank (Position)"],
            y=["Count (Frequency)", "Length (Char)", "Rank (Position)"],
            colorscale='RdBu',
            zmid=0,
            zmin=-1,
            zmax=1,
            text=corr_matrix.values.round(4),
            texttemplate='%{text:.4f}',
            textfont={"size": 13, "color": "black"},
            colorbar=dict(title="Correlation", tickvals=[-1, -0.5, 0, 0.5, 1]),
            hovertemplate='%{x} vs %{y}<br>Correlation: %{z:.4f}<extra></extra>'
        ))
        fig8.update_layout(
            title="8️⃣ Skill Statistical Relations (Correlation Heatmap)",
            height=550,
            font=dict(size=12),
            xaxis=dict(tickangle=0),
            yaxis=dict(tickangle=0)
        )
        charts['chart8'] = fig8.to_html(include_plotlyjs=False, div_id="chart8")
    except Exception as e:
        print(f"✗ Error in chart8: {e}")
        charts['chart8'] = "<p>Error generating chart 8</p>"
    
    print("\n" + "="*80)
    print("✅ ALL CHARTS GENERATED SUCCESSFULLY")
    print("="*80 + "\n")
    
    return charts


# =====================================================
# FLASK ROUTES
# =====================================================

@app.route('/')
def index():
    """Main dashboard page"""
    try:
        df, skill_df, skill_col = load_and_process_data()
        charts = create_all_charts(df, skill_df, skill_col)
        
        stats = {
            'total_jobs': len(df),
            'unique_skills': len(skill_df),
            'top_skill': skill_df.iloc[0]['Skill'] if len(skill_df) > 0 else 'N/A',
            'top_skill_count': int(skill_df.iloc[0]['Count']) if len(skill_df) > 0 else 0
        }
        
        return render_template('dashboard.html', charts=charts, stats=stats)
    except Exception as e:
        return f"<h1>Error</h1><p>{str(e)}</p>", 500


@app.route('/api/stats')
def get_stats():
    """API endpoint for statistics"""
    try:
        df, skill_df, _ = load_and_process_data()
        return jsonify({
            'total_jobs': len(df),
            'unique_skills': len(skill_df),
            'top_skill': skill_df.iloc[0]['Skill'] if len(skill_df) > 0 else 'N/A',
            'top_skill_count': int(skill_df.iloc[0]['Count']) if len(skill_df) > 0 else 0
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# =====================================================
# BROWSER LAUNCH
# =====================================================

def _open_edge_or_default(host, port, delay=1.0):
    """Try to open Microsoft Edge; if not found, open default browser."""
    time.sleep(delay)
    url = f"http://{host}:{port}"
    if sys.platform.startswith('win'):
        edge_paths = [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
        ]
        for p in edge_paths:
            try:
                if os.path.exists(p):
                    subprocess.Popen([p, url])
                    print(f"✓ Opening dashboard in Microsoft Edge: {url}")
                    return
            except Exception:
                continue
    
    try:
        webbrowser.open(url)
        print(f"✓ Opening dashboard in default browser: {url}")
    except Exception:
        print(f"Please open your browser and navigate to: {url}")


# =====================================================
# MAIN EXECUTION
# =====================================================

if __name__ == '__main__':
    HOST = '127.0.0.1'
    PORT = 5000
    
    print("\n" + "="*80)
    print("🚀 STARTING JOB SKILLS ANALYSIS DASHBOARD")
    print("="*80)
    print(f"Server URL: http://{HOST}:{PORT}")
    print("="*80)
    
    # Start browser in background thread
    t = threading.Thread(target=_open_edge_or_default, args=(HOST, PORT, 1.0), daemon=True)
    t.start()
    
    print(f"Starting Flask server on {HOST}:{PORT}...")
    print("Opening browser in a moment...\n")
    
    # Run Flask without reloader to avoid duplicate browser opens
    app.run(debug=False, use_reloader=False, host=HOST, port=PORT)
