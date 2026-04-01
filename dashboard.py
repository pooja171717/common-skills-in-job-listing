# ============================
# B) DASHBOARD ONLY (COLORFUL + INTERACTIVE VIEWER)
# Title Updated: "COMMON SKILLS IN JOB LISTING"
# ============================

import os, subprocess, webbrowser, time

def create_interactive_dashboard(image_folder="plots", output_file="dashboard.html"):

    if not os.path.exists(image_folder):
        raise Exception("❌ 'plots/' folder not found!")

    images = [f for f in os.listdir(image_folder) if f.lower().endswith(".png")]
    images.sort()

    if not images:
        raise Exception("❌ No PNG images found inside 'plots/' folder.")

    def clean_title(filename):
        name = os.path.splitext(filename)[0]
        name = "".join([c for c in name if not c.isdigit()])
        name = name.replace("_", " ").strip()
        return " ".join(w.capitalize() for w in name.split())

    # HTML Structure
    html = [
        "<!doctype html><html><head><meta charset='utf-8'><title>Common Skills In Job Listing</title>",
        "<meta name='viewport' content='width=device-width, initial-scale=1'>",

        "<style>",
        "body{font-family:Segoe UI,Arial;margin:0;background:#eef2f7}",
        "header{background:#2b2f6b;color:#fff;padding:22px;text-align:center;font-size:26px;font-weight:700;}",

        ".grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:18px;padding:24px;}",
        ".card{background:#fff;border-radius:12px;padding:8px;box-shadow:0 6px 20px rgba(0,0,0,0.12);cursor:pointer;transition:transform .18s}",
        ".card:hover{transform:translateY(-6px)}",

        "img{width:100%;border-radius:8px;border:1px solid #eee}",
        ".title{padding:10px;text-align:center;font-weight:600;color:#333;background:linear-gradient(90deg,#fafbff,#fff)}",

        "#viewer{display:none;position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.88);",
        "justify-content:center;align-items:center;flex-direction:column;z-index:9999}",

        "#viewer img{max-width:92%;max-height:80%;border-radius:10px;transition:transform .25s}",

        ".controls{margin-top:14px;display:flex;gap:12px}",
        "button{padding:10px 18px;border:none;border-radius:8px;font-weight:700;cursor:pointer;font-size:15px}",

        "#prev{background:#ffb86b}",
        "#next{background:#5ee7a2}",
        "#close{background:#ff6b6b;color:#fff;position:absolute;top:18px;right:18px}",

        "</style>",

        "<script>",
        "let images=[];let titles=[];let idx=0;",
        "function openViewer(i){idx=i;document.getElementById('viewer').style.display='flex';update();}",
        "function update(){document.getElementById('viewImage').src=images[idx];document.getElementById('viewTitle').innerText=titles[idx];}",
        "function nextImage(){idx=(idx+1)%images.length;update()}",
        "function prevImage(){idx=(idx-1+images.length)%images.length;update()}",
        "function closeViewer(){document.getElementById('viewer').style.display='none'}",
        "</script></head><body>",

        "<header>COMMON SKILLS IN JOB LISTING</header>",   # <<< TITLE UPDATED HERE

        "<div class='grid'>"
    ]

    # Image Cards
    for i, img in enumerate(images):
        title = clean_title(img)
        html.append(
            f"<div class='card' onclick='openViewer({i})'>"
            f"<img src='{img}' alt='{img}'><div class='title'>{title}</div></div>"
        )

    html.append("</div>")

    # Fullscreen Viewer
    html.append("""
    <div id="viewer">
      <button id="close" onclick="closeViewer()">✖ Close</button>
      <h2 id="viewTitle" style="color:#fff;margin-bottom:12px"></h2>
      <img id="viewImage">
      <div class="controls">
        <button id="prev" onclick="prevImage()">⟨ Previous</button>
        <button id="next" onclick="nextImage()">Next ⟩</button>
      </div>
    </div>
    """)

    # JS arrays for image & title
    html.append("<script>images=[")
    html.append(",".join([f"'{img}'" for img in images]))
    html.append("];titles=[")
    html.append(",".join([f"'{clean_title(img)}'" for img in images]))
    html.append("];</script></body></html>")

    out = os.path.join(image_folder, output_file)

    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(html))

    print("Interactive dashboard created:", out)

    # Open in Microsoft Edge
    url = 'file:///' + os.path.abspath(out).replace("\\", "/")

    edge_paths = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
    ]

    for p in edge_paths:
        if os.path.exists(p):
            subprocess.Popen([p, url])
            return

    time.sleep(0.5)
    webbrowser.open(url)


# Run it
create_interactive_dashboard()



