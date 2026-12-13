SELECT sector, scenario, project_irr, equity_irr, npv, min_dscr, llcr, CASE WHEN min_dscr < 1 THEN 'Review' ELSE 'Monitor' END AS debt_flag FROM summary ORDER BY sector, scenario;
