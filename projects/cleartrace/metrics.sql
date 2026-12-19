-- SQLite. One row per eligible bill at first exposure. Times are minutes from exposure.
-- A posting is counted once per distinct attempt. Review outcome comes from independent adjudication.
WITH eligible(bill,arm,review) AS (VALUES
 ('A','control','unintended'),('B','control','planned split'),('C','control','single'),
 ('D','variant','unknown'),('E','variant','single'),('F','variant','unknown')),
events(bill,attempt,event_id,kind,minute) AS (VALUES
 ('A',1,'e1','posted',10),('A',1,'e1','posted',10),('A',2,'e2','posted',50),
 ('B',1,'e3','posted',20),('B',2,'e4','posted',100),
 ('C',1,'e5','posted',20),('C',1,'e6','posted',30),
 ('D',1,'e7','posted',12),('D',2,'e8','posted',70),
 ('E',1,'e9','posted',13),('E',2,'e10','posted',1500)),
dedup AS (SELECT DISTINCT * FROM events),
counts AS (SELECT bill, COUNT(DISTINCT attempt) AS n FROM dedup
 WHERE kind='posted' AND minute>=0 AND minute<1440 GROUP BY bill)
SELECT arm, COUNT(*) AS bills,
 SUM(CASE WHEN n>=2 AND review='unintended' THEN 1 ELSE 0 END) AS confirmed,
 SUM(CASE WHEN review='unknown' THEN 1 ELSE 0 END) AS unresolved,
 ROUND(1000.0 * SUM(CASE WHEN n>=2 AND review='unintended' THEN 1 ELSE 0 END)/COUNT(*),1) AS confirmed_per_1000
FROM eligible LEFT JOIN counts USING(bill) GROUP BY arm ORDER BY arm;
