import streamlit as st
from run import run
st.set_page_config(page_title='Infrastructure Project Finance',layout='wide')
st.title('Infrastructure Project Finance')
st.caption('Illustrative projects | INR million | annual periods')
@st.cache_data
def load(): return run()
r=load()
sector=st.sidebar.selectbox('Sector',r['summary'].sector.unique())
scenario=st.sidebar.selectbox('Scenario',['base','downside','upside'])
d=r['statements'].query('sector == @sector and scenario == @scenario')
m=r['summary'].query('sector == @sector and scenario == @scenario').iloc[0]
cols=st.columns(4)
for c,label,value in zip(cols,['Project IRR','Equity IRR','NPV (INR m)','Minimum DSCR'],[f'{m.project_irr:.1%}',f'{m.equity_irr:.1%}',f'{m.npv:,.1f}',f'{m.min_dscr:.2f}x']): c.metric(label,value)
tabs=st.tabs(['Operations','Statements','Debt','Sensitivity','Scenarios'])
with tabs[0]: st.line_chart(d.set_index('year')[['revenue','ebitda','net_income']])
with tabs[1]: st.dataframe(d)
with tabs[2]: st.line_chart(d.set_index('year')[['closing_debt','debt_service']]); st.line_chart(d.set_index('year')['dscr'])
with tabs[3]: st.dataframe(r['sensitivity'].query('sector == @sector'))
with tabs[4]: st.dataframe(r['summary'].query('sector == @sector'))
st.download_button('Download statements CSV',d.to_csv(index=False),'statements.csv')
