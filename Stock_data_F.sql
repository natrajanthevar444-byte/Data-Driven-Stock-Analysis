describe table sector_info
select * from sector_info
select * from stock_data with unique Sector
SELECT DISTINCT Sector
FROM sector_info;
INSERT INTO sector_info (Ticker, COMPANY, Sector, Symbol)
VALUES
('BHARTIARTL', 'BHARTI AIRTEL', 'TELECOM', 'BHARTIARTL'),
('BRITANNIA', 'BRITANNIA INDUSTRIES', 'FMCG', 'BRITANNIA'),
('TATACONSUM', 'TATA CONSUMER PRODUCTS', 'FMCG', 'TATACONSUM');
select * from stock_data