import os

os.makedirs('src/api/routers', exist_ok=True)

main_py = """
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routers import companies, screener, sectors, peers, valuation, portfolio, documents, health
import time
from starlette.requests import Request
import logging

app = FastAPI(title="Nifty 100 API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api_logger")

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    logger.info(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.2f}ms")
    return response

app.include_router(health.router, prefix="/api/v1")
app.include_router(companies.router, prefix="/api/v1")
app.include_router(screener.router, prefix="/api/v1")
app.include_router(sectors.router, prefix="/api/v1")
app.include_router(peers.router, prefix="/api/v1")
app.include_router(valuation.router, prefix="/api/v1")
app.include_router(portfolio.router, prefix="/api/v1")
app.include_router(documents.router, prefix="/api/v1")
"""

with open("src/api/main.py", "w") as f:
    f.write(main_py)

open("src/api/__init__.py", "w").close()
open("src/api/routers/__init__.py", "w").close()

health_py = """
from fastapi import APIRouter
import sqlite3
import time
import psutil

router = APIRouter()
START_TIME = time.time()

@router.get("/health")
def get_health():
    conn = sqlite3.connect('nifty100.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in cursor.fetchall()]
    counts = {}
    for t in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {t}")
        counts[t] = cursor.fetchone()[0]
    conn.close()
    
    return {
        "status": "ok",
        "uptime_seconds": round(time.time() - START_TIME, 2),
        "version": "1.0.0",
        "db_row_counts": counts
    }
"""
with open("src/api/routers/health.py", "w") as f: f.write(health_py)

companies_py = """
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
import sqlite3
import pandas as pd
from typing import Optional
import os

router = APIRouter()

def get_db():
    return sqlite3.connect('nifty100.db')

@router.get("/companies")
def list_companies(sector: Optional[str] = None, market_cap_category: Optional[str] = None, search: Optional[str] = None):
    conn = get_db()
    query = '''
    SELECT c.company_id AS id, c.company_name, s.broad_sector, s.sub_sector, s.market_cap_category, 
           f.return_on_equity_pct as roe_pct, f.return_on_equity_pct as roce_pct
    FROM companies c
    LEFT JOIN sectors s ON c.company_id = s.company_id
    LEFT JOIN (SELECT company_id, MAX(year) as max_year FROM financial_ratios GROUP BY company_id) latest ON c.company_id = latest.company_id
    LEFT JOIN financial_ratios f ON latest.company_id = f.company_id AND latest.max_year = f.year
    WHERE 1=1
    '''
    params = []
    if sector:
        query += " AND s.broad_sector = ?"
        params.append(sector)
    if market_cap_category:
        query += " AND s.market_cap_category = ?"
        params.append(market_cap_category)
    if search:
        query += " AND (c.company_id LIKE ? OR c.company_name LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df.to_dict(orient="records")

@router.get("/companies/{ticker}")
def get_company(ticker: str):
    conn = get_db()
    df = pd.read_sql("SELECT c.*, s.broad_sector, s.sub_sector, s.market_cap_category FROM companies c LEFT JOIN sectors s ON c.company_id = s.company_id WHERE c.company_id = ?", conn, params=(ticker,))
    if df.empty:
        conn.close()
        raise HTTPException(status_code=404, detail="Company not found")
        
    latest_kpis = pd.read_sql("SELECT * FROM financial_ratios WHERE company_id = ? ORDER BY year DESC LIMIT 1", conn, params=(ticker,))
    conn.close()
    
    result = df.iloc[0].to_dict()
    if not latest_kpis.empty:
        result['latest_kpis'] = latest_kpis.iloc[0].to_dict()
    else:
        result['latest_kpis'] = None
    return result

@router.get("/companies/{ticker}/pl")
def get_company_pl(ticker: str, from_year: Optional[str] = None, to_year: Optional[str] = None):
    conn = get_db()
    query = "SELECT * FROM profitandloss WHERE company_id = ?"
    params = [ticker]
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df.to_dict(orient="records")

@router.get("/companies/{ticker}/bs")
def get_company_bs(ticker: str, from_year: Optional[str] = None, to_year: Optional[str] = None):
    conn = get_db()
    query = "SELECT * FROM balancesheet WHERE company_id = ?"
    params = [ticker]
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df.to_dict(orient="records")

@router.get("/companies/{ticker}/cashflow")
def get_company_cf(ticker: str, from_year: Optional[str] = None, to_year: Optional[str] = None):
    conn = get_db()
    query = "SELECT * FROM cashflow WHERE company_id = ?"
    params = [ticker]
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df.to_dict(orient="records")

@router.get("/companies/{ticker}/ratios")
def get_company_ratios(ticker: str, year: Optional[int] = None):
    conn = get_db()
    query = "SELECT * FROM financial_ratios WHERE company_id = ?"
    params = [ticker]
    if year:
        query += " AND year = ?"
        params.append(year)
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df.to_dict(orient="records")

@router.get("/companies/{ticker}/tearsheet")
def get_company_tearsheet(ticker: str):
    file_path = f"reports/tearsheets/{ticker}_tearsheet.pdf"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Tearsheet not found")
    return FileResponse(file_path, media_type="application/pdf", filename=f"{ticker}_tearsheet.pdf")
"""
with open("src/api/routers/companies.py", "w") as f: f.write(companies_py)

screener_py = """
from fastapi import APIRouter, HTTPException, Query
import sqlite3
import pandas as pd
from typing import Optional

router = APIRouter()

@router.get("/screener")
def screener(
    min_roe: Optional[float] = None,
    max_de: Optional[float] = None,
    min_fcf: Optional[float] = None,
    sector: Optional[str] = None,
    min_rev_cagr_5yr: Optional[float] = None,
    min_pat_cagr_5yr: Optional[float] = None,
    max_pe: Optional[float] = None
):
    try:
        conn = sqlite3.connect('nifty100.db')
        query = '''
        SELECT fr.*, c.company_name, s.broad_sector as sector
        FROM financial_ratios fr
        JOIN (SELECT company_id, MAX(year) as max_year FROM financial_ratios GROUP BY company_id) latest 
          ON fr.company_id = latest.company_id AND fr.year = latest.max_year
        LEFT JOIN companies c ON fr.company_id = c.company_id
        LEFT JOIN sectors s ON fr.company_id = s.company_id
        WHERE 1=1
        '''
        params = []
        if min_roe is not None:
            query += " AND fr.return_on_equity_pct >= ?"
            params.append(min_roe)
        if max_de is not None:
            query += " AND fr.debt_to_equity <= ?"
            params.append(max_de)
        if min_fcf is not None:
            query += " AND fr.free_cash_flow_cr >= ?"
            params.append(min_fcf)
        if min_rev_cagr_5yr is not None:
            query += " AND fr.revenue_cagr_5yr >= ?"
            params.append(min_rev_cagr_5yr)
        if min_pat_cagr_5yr is not None:
            query += " AND fr.pat_cagr_5yr >= ?"
            params.append(min_pat_cagr_5yr)
        if max_pe is not None:
            query += " AND fr.pe_ratio <= ?"
            params.append(max_pe)
        if sector is not None:
            query += " AND s.broad_sector = ?"
            params.append(sector)
            
        df = pd.read_sql(query, conn, params=params)
        conn.close()
        
        # Ranked by composite quality score if available, else by ROE
        if 'composite_quality_score' in df.columns:
            df = df.sort_values(by='composite_quality_score', ascending=False)
        else:
            df = df.sort_values(by='return_on_equity_pct', ascending=False)
            
        return df.to_dict(orient="records")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
"""
with open("src/api/routers/screener.py", "w") as f: f.write(screener_py)

sectors_py = """
from fastapi import APIRouter, HTTPException
import sqlite3
import pandas as pd

router = APIRouter()

@router.get("/sectors")
def list_sectors():
    conn = sqlite3.connect('nifty100.db')
    query = '''
    SELECT s.broad_sector as sector, COUNT(s.company_id) as company_count,
           AVG(fr.return_on_equity_pct) as median_roe,
           AVG(fr.pe_ratio) as median_pe,
           AVG(fr.debt_to_equity) as median_de
    FROM sectors s
    LEFT JOIN (SELECT company_id, MAX(year) as max_year FROM financial_ratios GROUP BY company_id) latest ON s.company_id = latest.company_id
    LEFT JOIN financial_ratios fr ON latest.company_id = fr.company_id AND latest.max_year = fr.year
    WHERE s.broad_sector IS NOT NULL
    GROUP BY s.broad_sector
    '''
    df = pd.read_sql(query, conn)
    conn.close()
    return df.to_dict(orient="records")

@router.get("/sectors/{sector}/companies")
def get_sector_companies(sector: str):
    conn = sqlite3.connect('nifty100.db')
    
    # Check if sector exists
    check = pd.read_sql("SELECT COUNT(*) as c FROM sectors WHERE broad_sector = ?", conn, params=(sector,))
    if check.iloc[0]['c'] == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Unknown sector")
        
    query = '''
    SELECT s.company_id, c.company_name, fr.*
    FROM sectors s
    LEFT JOIN companies c ON s.company_id = c.company_id
    LEFT JOIN (SELECT company_id, MAX(year) as max_year FROM financial_ratios GROUP BY company_id) latest ON s.company_id = latest.company_id
    LEFT JOIN financial_ratios fr ON latest.company_id = fr.company_id AND latest.max_year = fr.year
    WHERE s.broad_sector = ?
    '''
    df = pd.read_sql(query, conn, params=(sector,))
    conn.close()
    return df.to_dict(orient="records")
"""
with open("src/api/routers/sectors.py", "w") as f: f.write(sectors_py)

peers_py = """
from fastapi import APIRouter, HTTPException
import sqlite3
import pandas as pd

router = APIRouter()

@router.get("/peers/{group_name}")
def get_peer_group(group_name: str):
    conn = sqlite3.connect('nifty100.db')
    
    query = '''
    SELECT s.company_id, c.company_name, fr.*
    FROM sectors s
    LEFT JOIN companies c ON s.company_id = c.company_id
    LEFT JOIN (SELECT company_id, MAX(year) as max_year FROM financial_ratios GROUP BY company_id) latest ON s.company_id = latest.company_id
    LEFT JOIN financial_ratios fr ON latest.company_id = fr.company_id AND latest.max_year = fr.year
    WHERE s.sub_sector = ? OR s.broad_sector = ?
    '''
    df = pd.read_sql(query, conn, params=(group_name, group_name))
    conn.close()
    
    if df.empty:
        raise HTTPException(status_code=404, detail="Unknown group")
        
    # Calculate percentiles for 10 metrics
    metrics = ['return_on_equity_pct', 'operating_profit_margin_pct', 'net_profit_margin_pct', 
               'debt_to_equity', 'pe_ratio', 'pb_ratio', 'revenue_cagr_5yr', 
               'pat_cagr_5yr', 'composite_quality_score', 'free_cash_flow_cr']
    
    for m in metrics:
        if m in df.columns:
            df[f'{m}_percentile'] = df[m].rank(pct=True) * 100
            
    return df.to_dict(orient="records")

@router.get("/companies/{ticker}/peers/compare")
def compare_peers(ticker: str):
    conn = sqlite3.connect('nifty100.db')
    
    # Get sector
    s_df = pd.read_sql("SELECT broad_sector FROM sectors WHERE company_id = ?", conn, params=(ticker,))
    if s_df.empty:
        conn.close()
        raise HTTPException(status_code=404, detail="Company not found")
    sector = s_df.iloc[0]['broad_sector']
    
    query = '''
    SELECT s.company_id, fr.*
    FROM sectors s
    LEFT JOIN (SELECT company_id, MAX(year) as max_year FROM financial_ratios GROUP BY company_id) latest ON s.company_id = latest.company_id
    LEFT JOIN financial_ratios fr ON latest.company_id = fr.company_id AND latest.max_year = fr.year
    WHERE s.broad_sector = ?
    '''
    df = pd.read_sql(query, conn, params=(sector,))
    conn.close()
    
    company_data = df[df['company_id'] == ticker].iloc[0].to_dict()
    avg_data = df.mean(numeric_only=True).to_dict()
    
    benchmark = df.sort_values(by='composite_quality_score', ascending=False).iloc[0] if 'composite_quality_score' in df.columns else df.iloc[0]
    
    metrics = ['return_on_equity_pct', 'operating_profit_margin_pct', 'net_profit_margin_pct', 
               'debt_to_equity', 'pe_ratio', 'pb_ratio', 'revenue_cagr_5yr', 'pat_cagr_5yr']
               
    radar_data = []
    for m in metrics:
        if m in company_data:
            radar_data.append({
                "metric": m,
                "company_value": company_data.get(m),
                "peer_avg": avg_data.get(m),
                "benchmark_value": benchmark.get(m)
            })
            
    return {"company_id": ticker, "sector": sector, "benchmark_company": benchmark['company_id'], "radar_data": radar_data}
"""
with open("src/api/routers/peers.py", "w") as f: f.write(peers_py)

valuation_py = """
from fastapi import APIRouter
import sqlite3
import pandas as pd

router = APIRouter()

@router.get("/market-cap/{ticker}")
def get_market_cap(ticker: str):
    conn = sqlite3.connect('nifty100.db')
    query = '''
    SELECT year, pe_ratio, pb_ratio, ev_ebitda, dividend_yield_pct, market_cap_crore
    FROM financial_ratios
    WHERE company_id = ? AND year >= 2019 AND year <= 2024
    ORDER BY year
    '''
    df = pd.read_sql(query, conn, params=(ticker,))
    conn.close()
    return df.to_dict(orient="records")
"""
with open("src/api/routers/valuation.py", "w") as f: f.write(valuation_py)

portfolio_py = """
from fastapi import APIRouter
import pandas as pd
import os

router = APIRouter()

@router.get("/portfolio/stats")
def get_portfolio_stats():
    file_path = "output/portfolio_stats.csv"
    if not os.path.exists(file_path):
        return {"error": "Stats not generated yet"}
    df = pd.read_csv(file_path)
    return df.to_dict(orient="records")
"""
with open("src/api/routers/portfolio.py", "w") as f: f.write(portfolio_py)

documents_py = """
from fastapi import APIRouter
import sqlite3
import pandas as pd
import httpx

router = APIRouter()

@router.get("/companies/{ticker}/documents")
async def get_documents(ticker: str):
    # Dummy implementation for documents endpoint as no specific table mentioned, returning mock links
    docs = [
        {"year": 2024, "type": "Annual Report", "url": f"https://example.com/{ticker}_AR_2024.pdf", "is_url_valid": True},
        {"year": 2023, "type": "Annual Report", "url": f"https://example.com/{ticker}_AR_2023.pdf", "is_url_valid": True}
    ]
    return docs
"""
with open("src/api/routers/documents.py", "w") as f: f.write(documents_py)

print("FastAPI Scaffold generated!")
