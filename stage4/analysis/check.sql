-- Independent SQL calculation, grouped first, using all six peer histories.
WITH windows AS (
 SELECT Make, quarter, 'Quarter' AS Window, Cars AS V, UKCars AS U FROM src
 UNION ALL
 SELECT Make, quarter, 'Rolling year', SUM(Cars) OVER w, SUM(UKCars) OVER w
 FROM src WINDOW w AS (PARTITION BY Make ORDER BY quarter ROWS BETWEEN 3 PRECEDING AND CURRENT ROW)
), usable AS (
 SELECT * FROM windows WHERE Window='Quarter' OR quarter>='2019 Q4'
), lagged AS (
 SELECT *, LAG(V,4) OVER t AS PriorV, LAG(U,4) OVER t AS PriorU FROM usable
 WINDOW t AS (PARTITION BY Make, Window ORDER BY quarter)
)
SELECT Make,quarter,Window,V,U,V-PriorV AS Chg,
       PriorV*1.0/PriorU*(U-PriorU) AS Mkt,
       (V*1.0/U-PriorV*1.0/PriorU)*U AS ShareEffect
FROM lagged;
