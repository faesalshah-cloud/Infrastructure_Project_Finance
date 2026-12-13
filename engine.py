import numpy as np
import numpy_financial as nf
import pandas as pd

def model(p,s):
    capex=p.capex*s.capex
    rate=p.rate+s.rate_shift
    grant=min(p.grant,capex)
    debt_target=(capex-grant)*p.debt_fraction
    equity_target=capex-grant-debt_target
    debt=cash=ppe=equity=retained=0.
    rows=[]
    for y in range(1,p.construction+p.years+1):
        build=y<=p.construction
        k=y-p.construction
        investment=capex/p.construction if build else 0.
        draw=debt_target/p.construction if build else 0.
        contribution=equity_target/p.construction if build else 0.
        subsidy=grant/p.construction if build else 0.
        opening_debt=debt
        debt+=draw
        interest=(opening_debt+draw/2)*rate
        volume=0 if build else p.capacity*p.utilisation*s.demand*(1+p.growth)**(k-1)
        if p.sector in ('solar','hydro','real_estate','data_centre','airport','metro'):
            volume=min(volume,p.capacity)
        tariff=p.tariff*s.tariff*(1+p.escalation)**max(0,k-1)
        revenue=0 if build else volume*tariff+p.other_revenue*(1+p.escalation)**(k-1)
        opex=0 if build else (p.fixed_cost+volume*p.variable_cost)*1.03**(k-1)
        ebitda=revenue-opex
        depreciation=0 if build else (capex-grant)/p.years
        # Construction interest is expensed and funded by additional equity.
        ebit=ebitda-depreciation
        tax=max(0,ebit-interest)*p.tax
        profit=ebit-interest-tax
        principal=0 if build or k>p.tenor else min(debt,debt_target/p.tenor)
        debt-=principal
        cfads=ebitda-tax
        operating_cf=profit+depreciation
        investing_cf=-investment
        extra_equity=max(0,-(cash+operating_cf+investing_cf+draw+contribution+subsidy-principal))
        contribution+=extra_equity
        financing_cf=draw+contribution+subsidy-principal
        available=cash+operating_cf+investing_cf+financing_cf
        dividend=max(0,available) if not build else 0.
        financing_cf-=dividend
        cash+=operating_cf+investing_cf+financing_cf
        ppe+=investment-subsidy-depreciation
        equity+=contribution
        retained+=profit-dividend
        unlevered_tax=max(0,ebit)*p.tax
        project_cf=ebitda-unlevered_tax-investment+subsidy
        exit_value=max(0,ebitda*p.exit_multiple) if k==p.years else 0.
        rows.append(dict(year=y,operating_year=max(0,k),volume=volume,tariff=tariff,revenue=revenue,opex=opex,ebitda=ebitda,depreciation=depreciation,ebit=ebit,interest=interest,tax=tax,net_income=profit,capex=investment,grant=subsidy,debt_draw=draw,principal=principal,debt_service=interest+principal,closing_debt=debt,cfads=cfads,dscr=cfads/(interest+principal) if not build and interest+principal>1e-8 else np.nan,operating_cf=operating_cf,investing_cf=investing_cf,financing_cf=financing_cf,cash=cash,ppe=ppe,assets=cash+ppe,paid_in_equity=equity,retained_earnings=retained,liabilities_equity=debt+equity+retained,balance_check=cash+ppe-debt-equity-retained,project_cf=project_cf+exit_value,equity_cf=dividend-contribution+exit_value,exit_value=exit_value))
    return pd.DataFrame(rows)

def metrics(d,p,s):
    project=d.project_cf.to_numpy()
    equity=d.equity_cf.to_numpy()
    # First annual cash flow occurs at end of year one.
    npv=nf.npv(p.discount,np.r_[0,project])
    cumulative=np.cumsum(project)
    payback=next((i+1 for i,v in enumerate(cumulative) if v>=0),np.nan)
    debt=d.loc[d.operating_year==0,'closing_debt'].iloc[-1]
    loan=d[(d.operating_year>0)&(d.operating_year<=p.tenor)]
    llcr=sum(v/(1+p.rate+s.rate_shift)**i for i,v in enumerate(loan.cfads,1))/debt if debt else np.nan
    return dict(project_irr=nf.irr(np.r_[0,project]),equity_irr=nf.irr(np.r_[0,equity]),npv=npv,payback_year=payback,min_dscr=d.dscr.min(),llcr=llcr,total_capex=d.capex.sum(),peak_debt=d.closing_debt.max())
