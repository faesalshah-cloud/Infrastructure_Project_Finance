# Infrastructure_Project_Finance
Sector-specific infrastructure project finance models covering renewable energy, EPC construction, real estate, airports, data centres, metro rail and telecom infrastructure using Python, SQL and Streamlit.


## Eight infrastructure finance cases

Solar, hydro, EPC, commercial real estate, airport, data centre, metro and telecom towers. Shared annual financial engine with sector-specific synthetic assumptions, 24 scenario cases and 96 one-at-a-time sensitivity cases. Integrated income statement, balance sheet, cash flow and debt schedules; IRR, NPV, DSCR, LLCR and payback.

```bash
pip install -r requirements.txt
python run.py
python -m unittest discover -s tests -v
streamlit run app.py
```

CSV exports in outputs/ can be imported into Power BI. GitHub Actions runs eight tests and uploads results. See [methodology and limitations](MODEL_GUIDE.md). Not a bankable appraisal or actual market data.
