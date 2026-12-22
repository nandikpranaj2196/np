import os, glob

for p in glob.glob("src/api/routers/*.py"):
    with open(p, "r") as f: content = f.read()
    if 'import numpy as np' not in content:
        content = "import numpy as np\n" + content
    content = content.replace('.to_dict(orient="records")', ".replace({np.nan: None}).to_dict(orient='records')")
    with open(p, "w") as f: f.write(content)

with open("src/api/routers/companies.py", "r") as f: content = f.read()
content = content.replace("result = df.iloc[0].to_dict()", "result = df.iloc[0].replace({np.nan: None}).to_dict()")
content = content.replace("result['latest_kpis'] = latest_kpis.iloc[0].to_dict()", "result['latest_kpis'] = latest_kpis.iloc[0].replace({np.nan: None}).to_dict()")
with open("src/api/routers/companies.py", "w") as f: f.write(content)
