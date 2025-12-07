# from flask import Flask, render_template_string, request, jsonify
# import pandas as pd
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.metrics.pairwise import cosine_similarity
# import docx, re

# try:
#     from PyPDF2 import PdfReader
# except ModuleNotFoundError:
#     PdfReader = None

# app = Flask(__name__)

# # ---------- Utility Functions ---------- #
# def extract_text(file):
#     if file.filename.endswith(".pdf") and PdfReader:
#         reader = PdfReader(file)
#         return " ".join([page.extract_text() for page in reader.pages if page.extract_text()])
#     elif file.filename.endswith(".docx"):
#         doc = docx.Document(file)
#         return " ".join([para.text for para in doc.paragraphs])
#     elif file.filename.endswith((".xls", ".xlsx")):
#         return pd.read_excel(file)
#     return ""

# def extract_experience(text):
#     match = re.findall(r'(\d+)\s*(?:years|yrs)', str(text).lower())
#     return max(map(int, match)) if match else 0

# def run_resume_screening_dataset(job_description, min_exp=0, uploaded_file=None, top_n_display=10, selected_category=None):
#     if uploaded_file:
#         if uploaded_file.filename.endswith((".xls", ".xlsx")):
#             df = pd.read_excel(uploaded_file)
#         else:
#             text = extract_text(uploaded_file)
#             df = pd.DataFrame([{
#                 'name': 'Uploaded Resume',
#                 'years_experience': extract_experience(text),
#                 'skills_list': '',
#                 'resume_text': text,
#                 'label_good_fit': '',
#                 'job_category': 'General'
#             }])
#     else:
#         # ✅ Updated to new dataset name
#         df = pd.read_excel("resume_dataset_500.xlsx")

#     required_cols = ['name', 'years_experience', 'skills_list', 'resume_text', 'label_good_fit', 'job_category']
#     for col in required_cols:
#         if col not in df.columns:
#             df[col] = ''

#     # Filter by selected category if provided
#     if selected_category and selected_category.lower() != "all":
#         df = df[df['job_category'].astype(str).str.lower() == selected_category.lower()]
#         if len(df) == 0:
#             return df, df, 0, 0

#     df['years_experience'] = df.apply(
#         lambda r: r['years_experience'] if pd.notnull(r['years_experience']) and r['years_experience'] > 0
#         else extract_experience(r['resume_text']), axis=1
#     )

#     # Calculate similarity
#     vectorizer = TfidfVectorizer(stop_words='english')
#     texts = df['resume_text'].astype(str).tolist()
#     vectors = vectorizer.fit_transform(texts + [job_description])
#     sim = cosine_similarity(vectors[-1], vectors[:-1])[0]
#     df['Similarity'] = (sim * 100).round(2)

#     total_candidates = len(df)
#     matched_candidates = df[df['years_experience'] >= min_exp].shape[0]

#     df = df[df['years_experience'] >= min_exp].copy()
#     if len(df) == 0:
#         return df, df, total_candidates, matched_candidates

#     max_exp = df['years_experience'].max() if df['years_experience'].max() > 0 else 1
#     df['WeightedScore'] = (df['Similarity'] * 0.7) + ((df['years_experience'] / max_exp) * 30)
#     df = df.sort_values(by='WeightedScore', ascending=False)
#     df['Rank'] = range(1, len(df) + 1)

#     top_fit = max(1, int(len(df) * 0.3))
#     df['label_good_fit'] = 'Not Fit'
#     df.iloc[:top_fit, df.columns.get_loc('label_good_fit')] = 'Good Fit'

#     top_n = df.head(top_n_display)
#     return df, top_n, total_candidates, matched_candidates

# # ---------- HTML Template ---------- #
# HTML_PAGE = """
# <!DOCTYPE html>
# <html lang="en">
# <head>
# <meta charset="UTF-8">
# <meta name="viewport" content="width=device-width, initial-scale=1.0">
# <title>AI Resume Screener</title>
# <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
# <style>
# body { background:#0E1B1A; color:#E3F6F5; font-family:'Segoe UI', sans-serif; margin:0; }
# header { background:#0E3A2F; padding:30px; text-align:center; font-size:2.4em; color:#9FE7C1; font-weight:600; letter-spacing:1px; }
# main { max-width:1200px; margin:40px auto; padding:30px; background:#122826; border-radius:16px; box-shadow:0 0 10px rgba(0,0,0,0.3); }
# h2,h3 { color:#9FE7C1; }
# label { color:#CDE8DD; display:block; margin-top:15px; font-size:1.1em; }
# input,textarea,button,select { width:100%; padding:14px; margin:10px 0; border:none; border-radius:8px; font-size:1em; }
# textarea,input[type=number],input[type=file],select { background:#1A3B39; color:#E3F6F5; }
# button { background:#4EC99B; color:#0B1C1C; font-weight:bold; cursor:pointer; transition:0.3s; }
# button:hover { background:#3CA681; }
# table { width:100%; border-collapse:collapse; margin-top:25px; border-radius:10px; overflow:hidden; }
# th,td { padding:12px; border:1px solid #1F3B3A; text-align:left; color:#E3F6F5; }
# th { background:#1A3B39; text-transform:uppercase; }
# tr.good-fit { background-color:rgba(78,201,155,0.15); }
# tr.not-fit { background-color:rgba(255,99,71,0.08); }
# tr:hover { background:#1E4541; }
# .metric-box { display:inline-block; width:30%; margin:15px; padding:20px; background:#1A3B39; border-radius:12px; text-align:center; box-shadow:0 0 6px rgba(0,0,0,0.4); }
# .metric-value { font-size:2.2em; color:#9FE7C1; }
# .chart-container { margin-top:40px; display:grid; grid-template-columns:1fr 1fr; gap:20px; }
# @media(max-width:900px){ .chart-container{grid-template-columns:1fr;} .metric-box{width:100%;} }
# </style>
# </head>
# <body>
# <header>AI Resume Screener Dashboard</header>
# <main>
# <h2>Upload & Match Resumes</h2>
# <form id="jobForm">
# <label>Upload Resume / Dataset (PDF, DOCX, XLSX)</label>
# <input type="file" id="resumeFile" name="resumeFile" accept=".pdf,.docx,.xlsx,.xls">

# <label>Job Category</label>
# <select id="jobCategory" name="jobCategory">
#   <option value="All">All</option>
#   <option value="Data Science">Data Science</option>
#   <option value="Software Development">Software Development</option>
#   <option value="HR">HR</option>
#   <option value="Management">Management</option>
#   <option value="Marketing">Marketing</option>
#   <option value="Finance">Finance</option>
# </select>

# <label>Job Description</label>
# <textarea id="jobDesc" rows="5" placeholder="Enter job description..." required></textarea>

# <label>Minimum Experience (Years)</label>
# <input type="number" id="minExp" min="0" max="20" value="0">

# <label>Number of Top Candidates to Display</label>
# <input type="number" id="topN" min="1" max="50" value="10">

# <button type="submit">Analyze Candidates</button>
# </form>

# <div id="metrics"></div>
# <div id="result"></div>

# <div class="chart-container">
#   <div id="barChart"></div>
#   <div id="pieChart"></div>
# </div>
# </main>

# <script>
# const form = document.getElementById("jobForm");
# form.addEventListener("submit", async (e) => {
#     e.preventDefault();
#     const jobDesc = document.getElementById("jobDesc").value;
#     const minExp = document.getElementById("minExp").value;
#     const topN = document.getElementById("topN").value;
#     const jobCategory = document.getElementById("jobCategory").value;
#     const file = document.getElementById("resumeFile").files[0];
#     if(!jobDesc.trim()) return alert("Please enter job description.");
#     const formData = new FormData();
#     formData.append("jobDesc", jobDesc);
#     formData.append("minExp", minExp);
#     formData.append("topN", topN);
#     formData.append("jobCategory", jobCategory);
#     if(file) formData.append("resumeFile", file);
#     document.getElementById("result").innerHTML = "<p style='color:#9FE7C1;'>Analyzing candidates... ⏳</p>";

#     const res = await fetch("/match", { method: "POST", body: formData });
#     const data = await res.json();

#     if(data.success){
#         const top = data.top;
#         if(top.length === 0){
#             document.getElementById("result").innerHTML = "<p style='color:red;'>No matching resumes found for this category.</p>";
#             return;
#         }
#         let html = "<h3>Top Ranked Candidates</h3><table><tr>";
#         Object.keys(top[0]).forEach(col => html += "<th>"+col+"</th>");
#         html += "</tr>";
#         top.forEach(row => {
#             const cls = row.label_good_fit === "Good Fit" ? "good-fit" : "not-fit";
#             html += `<tr class="${cls}">`;
#             Object.values(row).forEach(val => html += "<td>"+val+"</td>");
#             html += "</tr>";
#         });
#         html += "</table>";
#         document.getElementById("result").innerHTML = html;

#         const maxScore = Math.max(...top.map(r => r.WeightedScore));
#         const maxExp = Math.max(...top.map(r => r.years_experience));
#         document.getElementById("metrics").innerHTML = `
#             <h3>Key Metrics</h3>
#             <div class='metric-box'><p>Top Weighted Score</p><div class='metric-value'>${maxScore.toFixed(2)}</div></div>
#             <div class='metric-box'><p>Highest Experience</p><div class='metric-value'>${maxExp}</div></div>
#             <div class='metric-box'><p>Total Candidates</p><div class='metric-value'>${data.total}</div></div>
#         `;

#         const names = top.map(r => r.name);
#         const scores = top.map(r => r.WeightedScore);
#         Plotly.newPlot('barChart', [{
#             x: names,
#             y: scores,
#             type: 'bar',
#             marker: { color: '#4EC99B' },
#             text: scores.map(s => s.toFixed(1)),
#             textposition: 'auto'
#         }], {
#             title: 'Candidate Ranking by Weighted Score',
#             paper_bgcolor: '#122826',
#             plot_bgcolor: '#122826',
#             font: { color: '#E3F6F5' },
#             yaxis: { title: 'Weighted Score' }
#         });

#         const matched = data.matched;
#         const notMatched = data.total - matched;
#         Plotly.newPlot('pieChart', [{
#             labels: ['Matched with Specifications', 'Did Not Match'],
#             values: [matched, notMatched],
#             type: 'pie',
#             marker: { colors: ['#4EC99B', '#FF6347'] }
#         }], {
#             title: 'Matched vs Not Matched Candidates',
#             paper_bgcolor: '#122826',
#             plot_bgcolor: '#122826',
#             font: { color: '#E3F6F5' }
#         });
#     } else {
#         document.getElementById("result").innerHTML = "<p style='color:red;'>"+data.message+"</p>";
#     }
# });
# </script>
# </body>
# </html>
# """

# @app.route('/')
# def index():
#     return render_template_string(HTML_PAGE)

# @app.route('/match', methods=['POST'])
# def match_resumes():
#     try:
#         job_desc = request.form['jobDesc']
#         min_exp = int(request.form['minExp'])
#         top_n_display = int(request.form['topN'])
#         selected_category = request.form.get('jobCategory', 'All')
#         uploaded = request.files.get('resumeFile', None)
#         _, top_n, total, matched = run_resume_screening_dataset(job_desc, min_exp, uploaded, top_n_display, selected_category)
#         return jsonify({"success": True, "top": top_n.to_dict(orient='records'), "total": total, "matched": matched})
#     except Exception as e:
#         return jsonify({"success": False, "message": str(e)})

# if __name__ == "__main__":
#     app.run(debug=True)


from flask import Flask, render_template_string, request, jsonify
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import docx, re
from datetime import datetime # Import datetime for logging timestamps

try:
    from PyPDF2 import PdfReader
except ModuleNotFoundError:
    PdfReader = None

app = Flask(__name__)

# --- GLOBAL USER ACTIVITY LOG (In-memory storage) ---
USER_ACTIVITY_LOG = []

# --- ADMIN CREDENTIALS ---
ADMIN_USER = "admin_user"
ADMIN_PASSWORD = "admin123"

# --- USER CREDENTIALS for Main Dashboard (Multiple Users - Now supports self-registration) ---
USER_CREDENTIALS = {
    "user1": "pass123",
    "hr_manager": "hrpass",
    "recruiter": "recruit1",
    # New users will be added to this dictionary upon registration
}

# ---------- Utility Functions (Kept as originally defined) ---------- #
def extract_text(file):
    if file.filename.endswith(".pdf") and PdfReader:
        reader = PdfReader(file)
        return " ".join([page.extract_text() for page in reader.pages if page.extract_text()])
    elif file.filename.endswith(".docx"):
        doc = docx.Document(file)
        return " ".join([para.text for para in doc.paragraphs])
    elif file.filename.endswith((".xls", ".xlsx")):
        return pd.read_excel(file)
    return ""

def extract_experience(text):
    match = re.findall(r'(\d+)\s*(?:years|yrs)', str(text).lower())
    return max(map(int, match)) if match else 0

def run_resume_screening_dataset(job_description, min_exp=0, uploaded_file=None, top_n_display=10, selected_category=None):
    if uploaded_file:
        if uploaded_file.filename.endswith((".xls", ".xlsx")):
            df = pd.read_excel(uploaded_file)
        else:
            text = extract_text(uploaded_file)
            df = pd.DataFrame([{
                'name': 'Uploaded Resume',
                'years_experience': extract_experience(text),
                'skills_list': '',
                'resume_text': text,
                'label_good_fit': '',
                'job_category': 'General'
            }])
    else:
        try:
            # Assume dataset is present for large-scale analysis
            # NOTE: If you run this code, ensure 'resume_dataset_500.xlsx' is present or remove this section.
            df = pd.read_excel("resume_dataset_500.xlsx") 
        except FileNotFoundError:
            return pd.DataFrame(), pd.DataFrame(), 0, 0 

    required_cols = ['name', 'years_experience', 'skills_list', 'resume_text', 'label_good_fit', 'job_category']
    for col in required_cols:
        if col not in df.columns:
            df[col] = ''

    # Filter by selected category if provided
    if selected_category and selected_category.lower() != "all":
        df = df[df['job_category'].astype(str).str.lower() == selected_category.lower()]
        if len(df) == 0:
            return df, df, 0, 0

    df['years_experience'] = df.apply(
        lambda r: r['years_experience'] if pd.notnull(r['years_experience']) and r['years_experience'] > 0
        else extract_experience(r['resume_text']), axis=1
    )

    # Calculate similarity
    vectorizer = TfidfVectorizer(stop_words='english')
    texts = df['resume_text'].astype(str).tolist()
    vectors = vectorizer.fit_transform(texts + [job_description])
    sim = cosine_similarity(vectors[-1], vectors[:-1])[0]
    df['Similarity'] = (sim * 100).round(2)

    total_candidates = len(df)
    matched_candidates = df[df['years_experience'] >= min_exp].shape[0]

    df = df[df['years_experience'] >= min_exp].copy()
    if len(df) == 0:
        return df, df, total_candidates, matched_candidates

    max_exp = df['years_experience'].max() if df['years_experience'].max() > 0 else 1
    df['WeightedScore'] = (df['Similarity'] * 0.7) + ((df['years_experience'] / max_exp) * 30)
    df = df.sort_values(by='WeightedScore', ascending=False)
    df['Rank'] = range(1, len(df) + 1)

    top_fit = max(1, int(len(df) * 0.3))
    df['label_good_fit'] = 'Not Fit'
    df.iloc[:top_fit, df.columns.get_loc('label_good_fit')] = 'Good Fit'

    top_n = df.head(top_n_display)
    return df, top_n, total_candidates, matched_candidates

# -------------------- TEMPLATES -------------------- #

# --- MODIFIED LOGIN/REGISTER HTML ---
USER_HTML_PAGE_LOGIN = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>User Access</title>
<style>
body { background:#0E1B1A; color:#E3F6F5; font-family:'Segoe UI', sans-serif; margin:0; }
header { background:#0E3A2F; padding:30px; text-align:center; font-size:2.4em; color:#9FE7C1; font-weight:600; letter-spacing:1px; }
main { max-width:500px; margin:100px auto; padding:30px; background:#122826; border-radius:16px; box-shadow:0 0 10px rgba(0,0,0,0.5); }
h2 { color:#9FE7C1; text-align:center; }
.login-group { display: flex; flex-direction: column; margin-bottom: 20px; }
.login-group label { color:#CDE8DD; margin-bottom: 5px; font-size: 1em; }
.login-group input { padding: 10px; border-radius: 5px; background: #1A3B39; color: #E3F6F5; border: 1px solid #1F3B3A; }
.button-container { display: flex; justify-content: space-between; gap: 10px; }
.login-button, .register-button { padding: 10px 15px; font-weight: bold; cursor: pointer; border: none; border-radius: 5px; flex-grow: 1; }
.login-button { background:#4EC99B; color:#0B1C1C; }
.register-button { background:#1E4541; color:#9FE7C1; border: 1px solid #4EC99B; }
.error-message { color: #FF6347; text-align: center; margin-top: 15px; }
.success-message { color: #4EC99B; text-align: center; margin-top: 15px; }
</style>
</head>
<body>
<header>Resume Screener Access Required</header>
<main>
    <h2>Login or Register</h2>
    <form id="authForm" method="POST" action="/">
        <input type="hidden" id="action_type" name="action_type" value="login">
        
        <div class="login-group">
            <label for="username">Username</label>
            <input type="text" id="username" name="login_username" required>
        </div>
        <div class="login-group">
            <label for="password">Password</label>
            <input type="password" id="password" name="login_password" required>
        </div>
        
        <div class="button-container">
            <button type="submit" class="login-button" onclick="document.getElementById('action_type').value='login'">Login</button>
            <button type="submit" class="register-button" onclick="document.getElementById('action_type').value='register'">Register</button>
        </div>

        {% if error_message %}
            <p class="error-message">{{ error_message }}</p>
        {% endif %}
        {% if success_message %}
            <p class="success-message">{{ success_message }}</p>
        {% endif %}
    </form>
</main>
</body>
</html>
"""

# ---------- MAIN DASHBOARD HTML Template (UNCHANGED) ---------- #
HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI Resume Screener</title>
<script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
<style>
body { background:#0E1B1A; color:#E3F6F5; font-family:'Segoe UI', sans-serif; margin:0; }
header { background:#0E3A2F; padding:30px; text-align:center; font-size:2.4em; color:#9FE7C1; font-weight:600; letter-spacing:1px; }
main { max-width:1200px; margin:40px auto; padding:30px; background:#122826; border-radius:16px; box-shadow:0 0 10px rgba(0,0,0,0.3); }
h2,h3 { color:#9FE7C1; }
label { color:#CDE8DD; display:block; margin-top:15px; font-size:1.1em; }
input,textarea,button,select { width:100%; padding:14px; margin:10px 0; border:none; border-radius:8px; font-size:1em; }
textarea,input[type=number],input[type=file],select { background:#1A3B39; color:#E3F6F5; }
button { background:#4EC99B; color:#0B1C1C; font-weight:bold; cursor:pointer; transition:0.3s; }
button:hover { background:#3CA681; }
table { width:100%; border-collapse:collapse; margin-top:25px; border-radius:10px; overflow:hidden; }
th,td { padding:12px; border:1px solid #1F3B3A; text-align:left; color:#E3F6F5; }
th { background:#1A3B39; text-transform:uppercase; }
tr.good-fit { background-color:rgba(78,201,155,0.15); }
tr.not-fit { background-color:rgba(255,99,71,0.08); }
tr:hover { background:#1E4541; }
.metric-box { display:inline-block; width:30%; margin:15px; padding:20px; background:#1A3B39; border-radius:12px; text-align:center; box-shadow:0 0 6px rgba(0,0,0,0.4); }
.metric-value { font-size:2.2em; color:#9FE7C1; }
.chart-container { margin-top:40px; display:grid; grid-template-columns:1fr 1fr; gap:20px; }
@media(max-width:900px){ .chart-container{grid-template-columns:1fr;} .metric-box{width:100%;} }
</style>
</head>
<body>
<header>AI Resume Screener Dashboard</header>
<main>
<h2>Upload & Match Resumes</h2>
<p id="user-display" style="color:#9FE7C1; font-weight:bold;">{{ user_name_display }}</p> 
<form id="jobForm">
<label>Your Name (for Analysis Tracking)</label>
<input type="text" id="userName" name="userName" placeholder="Enter your name" required>

<label>Upload Resume / Dataset (PDF, DOCX, XLSX)</label>
<input type="file" id="resumeFile" name="resumeFile" accept=".pdf,.docx,.xlsx,.xls">

<label>Job Category</label>
<select id="jobCategory" name="jobCategory">
  <option value="All">All</option>
  <option value="Data Science">Data Science</option>
  <option value="Software Development">Software Development</option>
  <option value="HR">HR</option>
  <option value="Management">Management</option>
  <option value="Marketing">Marketing</option>
  <option value="Finance">Finance</option>
</select>

<label>Job Description</label>
<textarea id="jobDesc" rows="5" placeholder="Enter job description..." required></textarea>

<label>Minimum Experience (Years)</label>
<input type="number" id="minExp" min="0" max="20" value="0">

<label>Number of Top Candidates to Display</label>
<input type="number" id="topN" min="1" max="50" value="10">

<button type="submit">Analyze Candidates</button>
</form>

<div id="metrics"></div>
<div id="result"></div>

<div class="chart-container">
  <div id="barChart"></div>
  <div id="pieChart"></div>
</div>
</main>

<script>
const form = document.getElementById("jobForm");
form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const userName = document.getElementById("userName").value;
    if(!userName.trim()) return alert("Please enter your name for tracking.");
    
    const jobDesc = document.getElementById("jobDesc").value;
    const minExp = document.getElementById("minExp").value;
    const topN = document.getElementById("topN").value;
    const jobCategory = document.getElementById("jobCategory").value;
    const file = document.getElementById("resumeFile").files[0];
    
    if(!jobDesc.trim()) return alert("Please enter job description.");
    
    const formData = new FormData();
    formData.append("userName", userName);
    formData.append("jobDesc", jobDesc);
    formData.append("minExp", minExp);
    formData.append("topN", topN);
    formData.append("jobCategory", jobCategory);
    if(file) formData.append("resumeFile", file);
    
    document.getElementById("result").innerHTML = "<p style='color:#9FE7C1;'>Analyzing candidates... ⏳</p>";

    const res = await fetch("/match", { method: "POST", body: formData });
    const data = await res.json();

    if(data.success){
        document.getElementById("user-display").innerHTML = "Logged in as: " + (data.user_name || 'User');
        
        const top = data.top;
        if(top.length === 0){
            document.getElementById("result").innerHTML = "<p style='color:red;'>No matching resumes found for this category.</p>";
            return;
        }
        let html = "<h3>Top Ranked Candidates</h3><table><tr>";
        Object.keys(top[0]).forEach(col => html += "<th>"+col+"</th>");
        html += "</tr>";
        top.forEach(row => {
            const cls = row.label_good_fit === "Good Fit" ? "good-fit" : "not-fit";
            html += `<tr class="${cls}">`;
            Object.values(row).forEach(val => html += "<td>"+val+"</td>");
            html += "</tr>";
        });
        html += "</table>";
        document.getElementById("result").innerHTML = html;

        const maxScore = Math.max(...top.map(r => r.WeightedScore));
        const maxExp = Math.max(...top.map(r => r.years_experience));
        document.getElementById("metrics").innerHTML = `
            <h3>Key Metrics</h3>
            <div class='metric-box'><p>Top Weighted Score</p><div class='metric-value'>${maxScore.toFixed(2)}</div></div>
            <div class='metric-box'><p>Highest Experience</p><div class='metric-value'>${maxExp}</div></div>
            <div class='metric-box'><p>Total Candidates</p><div class='metric-value'>${data.total}</div></div>
        `;

        const names = top.map(r => r.name);
        const scores = top.map(r => r.WeightedScore);
        Plotly.newPlot('barChart', [{
            x: names,
            y: scores,
            type: 'bar',
            marker: { color: '#4EC99B' },
            text: scores.map(s => s.toFixed(1)),
            textposition: 'auto'
        }], {
            title: 'Candidate Ranking by Weighted Score',
            paper_bgcolor: '#122826',
            plot_bgcolor: '#122826',
            font: { color: '#E3F6F5' },
            yaxis: { title: 'Weighted Score' }
        });

        const matched = data.matched;
        const notMatched = data.total - matched;
        Plotly.newPlot('pieChart', [{
            labels: ['Matched with Specifications', 'Did Not Match'],
            values: [matched, notMatched],
            type: 'pie',
            marker: { colors: ['#4EC99B', '#FF6347'] }
        }], {
            title: 'Matched vs Not Matched Candidates',
            paper_bgcolor: '#122826',
            plot_bgcolor: '#122826',
            font: { color: '#E3F6F5' }
        });
    } else {
        document.getElementById("result").innerHTML = "<p style='color:red;'>"+data.message+"</p>";
    }
});
</script>
</body>
</html>
"""

# -------------------- FLASK ROUTES (UPDATED INDEX ROUTE) -------------------- #

@app.route('/', methods=['GET', 'POST'])
def index():
    global USER_CREDENTIALS # Need to access and modify the global dictionary
    
    if request.method == 'POST':
        username = request.form.get('login_username')
        password = request.form.get('login_password')
        action_type = request.form.get('action_type')
        
        if not (username and password):
            return render_template_string(
                USER_HTML_PAGE_LOGIN, 
                error_message="Username and password are required."
            )

        if action_type == 'register':
            if username in USER_CREDENTIALS:
                return render_template_string(
                    USER_HTML_PAGE_LOGIN, 
                    error_message=f"Username '{username}' already exists. Please login."
                )
            
            # --- Successful Registration ---
            USER_CREDENTIALS[username] = password # Add new user to the global dictionary
            
            # Immediately log the new user in
            return render_template_string(
                HTML_PAGE, 
                user_name_display=f"Logged in as: {username} (New User)"
            )

        elif action_type == 'login':
            if username in USER_CREDENTIALS and USER_CREDENTIALS[username] == password:
                # Login successful, render the main page
                return render_template_string(
                    HTML_PAGE, 
                    user_name_display=f"Logged in as: {username}" 
                )
            else:
                # Login failed, re-render the login page with an error
                return render_template_string(
                    USER_HTML_PAGE_LOGIN, 
                    error_message="Invalid username or password. Please try again."
                )
        
        # Fallback for unexpected action type
        return render_template_string(
            USER_HTML_PAGE_LOGIN, 
            error_message="Invalid request."
        )

    # Initial GET request
    return render_template_string(USER_HTML_PAGE_LOGIN)


@app.route('/match', methods=['POST'])
def match_resumes():
    global USER_ACTIVITY_LOG # Access the global log
    try:
        # Use the name provided in the form for tracking purposes
        user_name = request.form.get('userName', 'Authenticated User')
        
        job_desc = request.form['jobDesc']
        min_exp = int(request.form['minExp'])
        top_n_display = int(request.form['topN'])
        selected_category = request.form.get('jobCategory', 'All')
        uploaded = request.files.get('resumeFile', None)
        
        # --- LOG THE ACTIVITY HERE ---
        USER_ACTIVITY_LOG.append({
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'user_name': user_name,
            'job_category': selected_category,
            'min_experience': min_exp,
            'job_description': job_desc[:50] + '...' if len(job_desc) > 50 else job_desc,
            'file_uploaded': uploaded.filename if uploaded else 'No File',
        })
        # ---------------------------
        
        _, top_n, total, matched = run_resume_screening_dataset(job_desc, min_exp, uploaded, top_n_display, selected_category)
        
        return jsonify({"success": True, "top": top_n.to_dict(orient='records'), "total": total, "matched": matched, "user_name": user_name})
    except Exception as e:
        return jsonify({"success": False, "message": str(e), "user_name": request.form.get('userName', 'Guest')})


# -------------------- ADMIN PAGE IMPLEMENTATION (Log Display) -------------------- #

ADMIN_HTML_PAGE_LOGIN = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Admin Login</title>
<style>
body { background:#0E1B1A; color:#E3F6F5; font-family:'Segoe UI', sans-serif; margin:0; }
header { background:#0E3A2F; padding:30px; text-align:center; font-size:2.4em; color:#9FE7C1; font-weight:600; letter-spacing:1px; }
main { max-width:500px; margin:100px auto; padding:30px; background:#122826; border-radius:16px; box-shadow:0 0 10px rgba(0,0,0,0.5); }
h2 { color:#9FE7C1; text-align:center; }
.login-group { display: flex; flex-direction: column; margin-bottom: 20px; }
.login-group label { color:#CDE8DD; margin-bottom: 5px; font-size: 1em; }
.login-group input { padding: 10px; border-radius: 5px; background: #1A3B39; color: #E3F6F5; border: 1px solid #1F3B3A; }
.login-button { padding: 10px 15px; background:#4EC99B; color:#0B1C1C; font-weight: bold; cursor: pointer; border: none; border-radius: 5px; width: 100%; }
.error-message { color: #FF6347; text-align: center; margin-top: 15px; }
</style>
</head>
<body>
<header>Admin Login Required</header>
<main>
    <h2>Access Admin Dashboard</h2>
    <p style="color:#CDE8DD; text-align:center;">Hint: admin_user/admin123</p>
    <form method="POST" action="/admin">
        <div class="login-group">
            <label for="username">Admin Username</label>
            <input type="text" id="username" name="username" required>
        </div>
        <div class="login-group">
            <label for="password">Password</label>
            <input type="password" id="password" name="password" required>
        </div>
        <button type="submit" class="login-button">Login</button>
        {% if error_message %}
            <p class="error-message">{{ error_message }}</p>
        {% endif %}
    </form>
</main>
</body>
</html>
"""

ADMIN_HTML_PAGE_DASHBOARD = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Admin - Activity Log</title>
<style>
body { background:#0E1B1A; color:#E3F6F5; font-family:'Segoe UI', sans-serif; margin:0; }
header { background:#0E3A2F; padding:30px; text-align:center; font-size:2.4em; color:#9FE7C1; font-weight:600; letter-spacing:1px; }
main { max-width:1400px; margin:40px auto; padding:30px; background:#122826; border-radius:16px; box-shadow:0 0 10px rgba(0,0,0,0.3); }
h2 { color:#9FE7C1; }
.user-info { margin-bottom: 15px; font-size: 1.1em; color: #9FE7C1; }

table { width:100%; border-collapse:collapse; margin-top:25px; border-radius:10px; overflow:hidden; font-size:0.9em; }
th,td { padding:10px; border:1px solid #1F3B3A; text-align:left; color:#E3F6F5; vertical-align:top; }
th { background:#1A3B39; text-transform:uppercase; position:sticky; top:0; }
tr:nth-child(even) { background: #1A3B39; }
tr:hover { background:#1E4541; }
</style>
</head>
<body>
<header>Admin Dashboard - User Activity Log</header>
<main>
    <div class="user-info">Logged in as: {{ logged_in_user }}</div>
    <h2>Screening History</h2>
    
    <p>Showing {{ num_records }} activity records.</p>

    {{ table_html | safe }}
</main>
</body>
</html>
"""


@app.route('/admin', methods=['GET', 'POST'])
def admin_page():
    global USER_ACTIVITY_LOG
    
    is_authenticated = False
    error_message = None
    logged_in_user = ''
    
    # Check Authentication (Login via POST or already logged in via GET params)
    username = request.form.get('username') or request.args.get('logged_in_user')
    password = request.form.get('password') or request.args.get('logged_in_password')

    if username == ADMIN_USER and password == ADMIN_PASSWORD:
        is_authenticated = True
        logged_in_user = ADMIN_USER
    elif (username or password) and request.method == 'POST':
        error_message = "Invalid username or password."
        
    if not is_authenticated:
        return render_template_string(
            ADMIN_HTML_PAGE_LOGIN, 
            error_message=error_message
        )

    # --- Authenticated: Display Activity Log ---
    if not USER_ACTIVITY_LOG:
        table_html = "<p style='color:#FF6347; font-size:1.2em; text-align:center;'>No user activity has been recorded yet.</p>"
        num_records = 0
    else:
        # Create DataFrame from log for easy HTML rendering and sorting
        log_df = pd.DataFrame(USER_ACTIVITY_LOG)
        
        # Sort by timestamp (most recent first)
        log_df = log_df.sort_values(by='timestamp', ascending=False)
        
        log_df.columns = [
            'Time', 'User Name', 'Category', 'Min Experience (Yrs)', 
            'Job Description Snippet', 'File Uploaded'
        ]

        table_rows = "".join([
            f'<tr>' + "".join([f'<td>{val}</td>' for val in row]) + '</tr>' 
            for row in log_df.values
        ])
        
        table_header = "".join([f'<th>{col}</th>' for col in log_df.columns])
        table_html = f'<table><thead><tr>{table_header}</tr></thead><tbody>{table_rows}</tbody></table>'
        num_records = len(log_df)

    return render_template_string(
        ADMIN_HTML_PAGE_DASHBOARD, 
        table_html=table_html, 
        logged_in_user=logged_in_user,
        num_records=num_records
    )


if __name__ == "__main__":
    # Use threaded=False to ensure the global log list is safe in development
    app.run(debug=True, threaded=False)