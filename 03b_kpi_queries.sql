-- Week 8 | Manufacturing Line Productivity | KPI queries (MySQL 8.0 / standard SQL)
-- Efficiency = SUM(standard) / SUM(actual) * 100  (never reversed, never an average of batch %)
-- Downtime is NOT added to actual time: elapsed time already includes it.

-- Q1 Overall KPIs
SELECT COUNT(*) AS total_batches,
       SUM(Actual_Min) AS total_actual_min,
       SUM(Min_Batch_Min) AS total_standard_min,
       SUM(Excess_Min) AS total_excess_min,
       ROUND(100.0 * SUM(Min_Batch_Min) / SUM(Actual_Min), 1) AS efficiency_pct,
       SUM(Recorded_Downtime_Min) AS total_recorded_downtime_min
FROM fact_batch;

-- Q2 Downtime by factor: minutes, frequency, % of total, cumulative % (Pareto)
SELECT d.Factor_Description, d.Operator_Error,
       SUM(d.Downtime_Min) AS minutes,
       COUNT(*) AS batches_affected,
       ROUND(AVG(d.Downtime_Min), 1) AS avg_min_per_event,
       ROUND(100.0 * SUM(d.Downtime_Min) / SUM(SUM(d.Downtime_Min)) OVER (), 1) AS pct_of_total,
       ROUND(100.0 * SUM(SUM(d.Downtime_Min)) OVER (ORDER BY SUM(d.Downtime_Min) DESC)
             / SUM(SUM(d.Downtime_Min)) OVER (), 1) AS cumulative_pct
FROM fact_downtime_long d
GROUP BY d.Factor_Description, d.Operator_Error
ORDER BY minutes DESC;

-- Q3 Operator-related vs non-operator-related downtime
SELECT Operator_Error, SUM(Downtime_Min) AS minutes, COUNT(*) AS events,
       ROUND(100.0 * SUM(Downtime_Min) / SUM(SUM(Downtime_Min)) OVER (), 1) AS pct_of_total
FROM fact_downtime_long GROUP BY Operator_Error;

-- Q4 Operator performance (read with batch counts and product mix, see Q5)
SELECT b.Operator,
       COUNT(*) AS batches,
       ROUND(AVG(b.Actual_Min), 1) AS avg_actual_min,
       ROUND(AVG(b.Excess_Min), 1) AS avg_excess_min,
       ROUND(100.0 * SUM(b.Min_Batch_Min) / SUM(b.Actual_Min), 1) AS efficiency_pct,
       SUM(b.Recorded_Downtime_Min) AS total_downtime_min,
       COALESCE(SUM(o.op_err_min), 0) AS operator_related_min
FROM fact_batch b
LEFT JOIN (SELECT Batch, SUM(Downtime_Min) AS op_err_min
           FROM fact_downtime_long WHERE Operator_Error = 'Yes' GROUP BY Batch) o ON o.Batch = b.Batch
GROUP BY b.Operator ORDER BY efficiency_pct DESC;

-- Q5 Operator x product mix (batches) - context for any operator comparison
SELECT Operator, Product, COUNT(*) AS batches
FROM fact_batch GROUP BY Operator, Product ORDER BY Operator, Product;

-- Q6 Operator x operator-error category (minutes and events)
SELECT Operator, Factor_Description, SUM(Downtime_Min) AS minutes, COUNT(*) AS events
FROM fact_downtime_long WHERE Operator_Error = 'Yes'
GROUP BY Operator, Factor_Description ORDER BY Operator, minutes DESC;

-- Q7 Product performance
SELECT b.Product, b.Flavor, b.Size, b.Min_Batch_Min,
       COUNT(*) AS batches,
       ROUND(AVG(b.Actual_Min), 1) AS avg_actual_min,
       ROUND(AVG(b.Excess_Min), 1) AS avg_excess_min,
       ROUND(100.0 * SUM(b.Min_Batch_Min) / SUM(b.Actual_Min), 1) AS efficiency_pct,
       SUM(b.Recorded_Downtime_Min) AS total_downtime_min
FROM fact_batch b
GROUP BY b.Product, b.Flavor, b.Size, b.Min_Batch_Min ORDER BY efficiency_pct;

-- Q8 Product x downtime factor (minutes)
SELECT Product, Factor_Description, SUM(Downtime_Min) AS minutes
FROM fact_downtime_long GROUP BY Product, Factor_Description ORDER BY Product, minutes DESC;

-- Q9 Reconciliation: recorded downtime vs calculated excess time (expect 0 mismatches)
SELECT COUNT(*) AS batches,
       SUM(CASE WHEN Recorded_Downtime_Min = Excess_Min THEN 1 ELSE 0 END) AS matching,
       SUM(CASE WHEN Recorded_Downtime_Min <> Excess_Min THEN 1 ELSE 0 END) AS mismatched
FROM fact_batch;

-- Q10 Batches that ran 50%+ over their minimum time (flagged "significantly longer")
SELECT Batch, Date, Product, Operator, Actual_Min, Min_Batch_Min, Excess_Min,
       ROUND(100.0 * Excess_Min / Min_Batch_Min, 0) AS pct_over_min
FROM fact_batch WHERE Excess_Min >= 0.5 * Min_Batch_Min ORDER BY Excess_Min DESC;

-- Q11 Daily trend
SELECT Date, COUNT(*) AS batches,
       ROUND(100.0 * SUM(Min_Batch_Min) / SUM(Actual_Min), 1) AS efficiency_pct,
       SUM(Recorded_Downtime_Min) AS downtime_min
FROM fact_batch GROUP BY Date ORDER BY Date;
