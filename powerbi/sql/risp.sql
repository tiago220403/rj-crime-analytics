SELECT RISP_NR_RISP AS risp, RISP_NM_RISP AS nome_risp,
CASE RISP_NR_RISP WHEN 1 THEN 'Centro, Rio de Janeiro, RJ, Brasil'
WHEN 2 THEN 'Campo Grande, Rio de Janeiro, RJ, Brasil'
WHEN 3 THEN 'Nova Iguaçu, RJ, Brasil'
WHEN 4 THEN 'Niterói, RJ, Brasil'
WHEN 5 THEN 'Volta Redonda, RJ, Brasil'
WHEN 6 THEN 'Campos dos Goytacazes, RJ, Brasil'
WHEN 7 THEN 'Petrópolis, RJ, Brasil' END AS ponto_mapa FROM SEG_RISP;
