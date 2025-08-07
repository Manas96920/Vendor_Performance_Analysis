import sqlite3
import pandas as pd
import logging
from ingest_db import ingest_db

logging.basicConfig(
    filename="logs/get_vendor_summary.log",
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode="a"
)

def create_vendor_summary(conn):
    '''this function will merge the different tables to get overall vendor summary and adding new columns in the resultant data.'''
    vendor_sales_summary = pd.read_sql_query("""WITH FreightSummary AS
    (SELECT 
    	VendorNumber, 
    	SUM(Freight) FreightCost
    FROM vendor_invoice
    GROUP BY 
    	VendorNumber),
    
    PurchaseSummary AS
    (SELECT
        p.VendorNumber,
        p.VendorName,
        p.Brand,
    	p.Description,
        p.PurchasePrice,
        pp.Volume,
        pp.Price ActualPrice,
        SUM(p.Quantity) AS TotalPurchaseQuantity,
        SUM(p.Dollars) AS TotalPurchaseDollars
    FROM purchases p
    INNER JOIN purchase_prices pp ON p.Brand = pp.Brand
    GROUP BY 
    	p.VendorNumber,
        p.VendorName,
        p.Brand,
    	p.Description,
        p.PurchasePrice,
    	pp.Volume,
    	pp.Price),
    
    SalesSummary AS
    (SELECT
        VendorNo,
        Brand,
        SUM(SalesDollars) AS TotalSalesDollars,
        SUM(SalesPrice) AS TotalSalesPrice,
        SUM(SalesQuantity) AS TotalSalesQuantity,
        SUM(ExciseTax) AS TotalExciseTax
    FROM sales
    GROUP BY 
    	VendorNo, 
    	Brand)
    	
    SELECT
    	ps.VendorNumber,
    	ps.VendorName,
    	ps.Brand,
    	ps.Description,
    	ps.PurchasePrice,
    	ps.ActualPrice,
    	ps.Volume,
    	ss.TotalSalesDollars,
    	ss.TotalSalesQuantity,
    	ss.TotalSalesPrice,
    	ss.TotalExciseTax,
    	ps.TotalPurchaseQuantity,
    	ps.TotalPurchaseDollars,
    	fs.FreightCost
    FROM PurchaseSummary ps
    LEFT JOIN SalesSummary ss ON ps.VendorNumber = ss.VendorNo AND ps.Brand = ss.Brand
    LEFT JOIN FreightSummary fs ON ps.VendorNumber = fs.VendorNumber
    ORDER BY ps.TotalPurchaseDollars DESC""", conn)

    return vendor_sales_summary

def clean_data(vendor_sales_summary):
    '''this function will clean the data.'''
    # Removing whitespaces from categorical columns
    vendor_sales_summary['VendorName'] = vendor_sales_summary['VendorName'].str.strip()
    vendor_sales_summary['Description'] = vendor_sales_summary['Description'].str.strip()

    # Change data-type to float
    vendor_sales_summary['Volume'] = vendor_sales_summary['Volume'].astype('float64')

    # Replace missing valoues with 0
    vendor_sales_summary.fillna(0, inplace = True)

    # Creating new columns for better analysis
    vendor_sales_summary['GrossProfit'] = vendor_sales_summary['TotalSalesDollars'] - vendor_sales_summary['TotalPurchaseDollars']
    vendor_sales_summary['ProfitMargin'] = (vendor_sales_summary['GrossProfit']/vendor_sales_summary['TotalSalesDollars'])*100
    vendor_sales_summary['StockTurnover'] = vendor_sales_summary['TotalSalesQuantity']/vendor_sales_summary['TotalPurchaseQuantity']
    vendor_sales_summary['SalestoPurchaseRatio'] = vendor_sales_summary['TotalSalesDollars']/vendor_sales_summary['TotalPurchaseDollars']

    return vendor_sales_summary

if __name__ == '__main__':
    # Creating a database connection
    conn = sqlite3.connect('vendor_inventory.db')

    logging.info('Creating Vendor Summary Table.....')
    summary_df = create_vendor_summary(conn)
    logging.info(summary_df.head())

    logging.info('Cleaning Data.....')
    clean_df = clean_data(summary_df)
    logging.info(clean_df.head())

    logging.info('Ingesting Data.....')
    ingest_db(clean_df, 'vendor_sales_summary', conn)
    logging.info('Completed')