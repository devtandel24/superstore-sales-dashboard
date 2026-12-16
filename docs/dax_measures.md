# DAX measures and Power BI data model

This rebuild does not include a Power BI (.pbix) file. The synthetic CSV,
the SQL model, and the measures below are everything needed to recreate the
dashboard in Power BI Desktop.

## Data model

- `fact_sales`: one row per synthetic transaction, with `order_date`,
  `category`, `product_name`, `region`, `state`, `segment`, `quantity`,
  `discount`, `sales`, and `profit`.
- `dim_date`: a standard date table related to `fact_sales[order_date]`,
  marked as the date table, with year, quarter, month, and month name.
- `dim_product`: distinct `category`, `sub_category`, and `product_name`.
- `dim_geography`: distinct `region`, `state`, and `city`.
- Relationships are single-direction, from each dimension to `fact_sales`.

## Measures

```DAX
Total Sales = SUM ( fact_sales[sales] )

Total Profit = SUM ( fact_sales[profit] )

Profit Margin % =
DIVIDE ( [Total Profit], [Total Sales] )

Transactions = COUNTROWS ( fact_sales )

Average Order Value =
DIVIDE ( [Total Sales], [Transactions] )

Units Sold = SUM ( fact_sales[quantity] )

Sales YTD =
TOTALYTD ( [Total Sales], dim_date[date] )

Sales Previous Year =
CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( dim_date[date] ) )

Sales YoY % =
DIVIDE ( [Total Sales] - [Sales Previous Year], [Sales Previous Year] )

High Discount Sales =
CALCULATE ( [Total Sales], fact_sales[discount] >= 0.20 )

Loss Making Transactions =
COUNTROWS ( FILTER ( fact_sales, fact_sales[profit] < 0 ) )
```

## Suggested dashboard pages

1. Overview: KPI cards for Total Sales, Total Profit, Profit Margin %,
   Transactions, and Average Order Value, with monthly trend and category mix.
2. Geography: sales and profit by region and state, with segment slicers.
3. Product: top products by profit, discount impact, and loss-making lines.
4. Trend: year-over-year sales, quarterly seasonality, and ship mode mix.
