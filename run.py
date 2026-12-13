from pathlib import Path
import pandas as pd
import sqlite3
from engine import model,metrics
ROOT=Path(__file__).resolve().parent
def run():
    projects=pd.read_csv(ROOT/'data/projects.csv')
    scenarios=pd.read_csv(ROOT/'data/scenarios.csv')
    frames=[]; summaries=[]; sensitivity=[]
    for p in projects.itertuples(index=False):
        for s in scenarios.itertuples(index=False):
            d=model(p,s)
            frames.append(d.assign(sector=p.sector,scenario=s.scenario))
            summaries.append(dict(sector=p.sector,scenario=s.scenario,**metrics(d,p,s)))
        base=next(s for s in scenarios.itertuples(index=False) if s.scenario=='base')
        for driver,shifts in [('demand',[-.1,0,.1]),('tariff',[-.1,0,.1]),('capex',[-.1,0,.1]),('rate_shift',[-.02,0,.02])]:
            for shift in shifts:
                s=base._replace(**{driver:getattr(base,driver)+shift})
                sensitivity.append(dict(sector=p.sector,driver=driver,shift=shift,**metrics(model(p,s),p,s)))
    results={'statements':pd.concat(frames,ignore_index=True),'summary':pd.DataFrame(summaries),'sensitivity':pd.DataFrame(sensitivity)}
    out=ROOT/'outputs'; out.mkdir(exist_ok=True)
    with sqlite3.connect(':memory:') as db:
        for name,d in results.items():
            d.to_csv(out/(name+'.csv'),index=False)
            d.to_sql(name,db,index=False)
        pd.read_sql_query((ROOT/'sql/portfolio.sql').read_text(),db).to_csv(out/'portfolio.csv',index=False)
    return results
if __name__=='__main__': run()
