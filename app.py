import json
from pathlib import Path
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse

app = FastAPI(title="Vega Stock Lookup")
DATA_FILE = Path("data/inventory.json")

HTML_PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Vega Warehouse - Stock Lookup</title>
  <style>
    body { font-family: Arial, sans-serif; background: #f4f5f7; margin: 0; padding: 20px; }
    .box { max-width: 900px; margin: auto; background: #fff; padding: 20px; border-radius: 10px; }
    input { width: 100%; padding: 12px; font-size: 16px; box-sizing: border-box; }
    table { width: 100%; border-collapse: collapse; margin-top: 16px; }
    th, td { padding: 8px; border-bottom: 1px solid #e2e8f0; text-align: center; }
    th { background: #090d16; color: #fff; }
    td.name { text-align: left; font-weight: bold; }
  </style>
</head>
<body>
  <div class="box">
    <h2>Stock Lookup</h2>
    <input id="q" type="search" placeholder="Search product name..." oninput="loadData()" />
    <table>
      <thead>
        <tr><th>Name</th><th>XL</th><th>L</th><th>M</th><th>S</th><th>XS</th><th>Divoo</th><th>Clean</th></tr>
      </thead>
      <tbody id="rows"></tbody>
    </table>
  </div>
  <script>
    async function loadData() {
      const q = encodeURIComponent(document.getElementById('q').value.trim());
      const res = await fetch(`/api/products?q=${q}`);
      const data = await res.json();
      const tbody = document.getElementById('rows');
      tbody.innerHTML = data.map(p => `
        <tr>
          <td class="name">${p.name ?? ''}</td>
          <td>${p.XL ?? 0}</td><td>${p.L ?? 0}</td><td>${p.M ?? 0}</td>
          <td>${p.S ?? 0}</td><td>${p.XS ?? 0}</td>
          <td>${p.divoo ?? '-'}</td><td>${p.clean ?? '-'}</td>
        </tr>
      `).join('') || '<tr><td colspan="8">No products yet</td></tr>';
    }
    loadData();
  </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_PAGE

@app.get("/api/products")
def search_products(q: str = Query(default="")):
    if not DATA_FILE.exists():
        return []
    items = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    term = q.strip().lower()
    if not term:
        return items
    return [p for p in items if term in str(p.get("name", "")).lower()]
