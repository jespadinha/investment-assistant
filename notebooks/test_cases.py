"""
Text-to-SQL Test Cases
Copy this entire file or just the TEST_CASES dictionary
"""

TEST_CASES = [
    # Category 1: Simple Stock Lookup
    {
        "id": 1,
        "category": "Simple Stock Lookup",
        "user_input": "What is Apple's current price?",
        "expected_sql": "SELECT Company, Ticker, Price, Currency FROM stocks WHERE LOWER(Company) LIKE LOWER('%apple%') OR LOWER(Ticker) LIKE LOWER('%aapl%') LIMIT 1",
        "note": "Should search both Company and Ticker with case-insensitive LIKE"
    },
    {
        "id": 2,
        "category": "Simple Stock Lookup",
        "user_input": "Show me Tesla's recommendation",
        "expected_sql": "SELECT Company, Ticker, Recommendation, Recommendation_Date FROM stocks WHERE LOWER(Company) LIKE LOWER('%tesla%') OR LOWER(Ticker) LIKE LOWER('%tsla%') LIMIT 1",
        "note": "Case-insensitive search for Tesla"
    },
    {
        "id": 3,
        "category": "Simple Stock Lookup",
        "user_input": "What's the target price for MSFT?",
        "expected_sql": "SELECT Company, Ticker, Target_Price, Target_Price_Ratio, Currency FROM stocks WHERE LOWER(Ticker) LIKE LOWER('%msft%') OR LOWER(Company) LIKE LOWER('%msft%') LIMIT 1",
        "note": "Search by ticker, should still check both fields"
    },
    {
        "id": 4,
        "category": "Simple Stock Lookup",
        "user_input": "Tell me about Samsung",
        "expected_sql": "SELECT * FROM stocks WHERE LOWER(Company) LIKE LOWER('%samsung%') OR LOWER(Ticker) LIKE LOWER('%samsung%') LIMIT 5",
        "note": "Samsung has multiple entities, should return top matches"
    },
    
    # Category 2: Sector/Region Filtering
    {
        "id": 5,
        "category": "Sector/Region Filtering",
        "user_input": "Show me all technology stocks in North America",
        "expected_sql": "SELECT Company, Ticker, Price, Recommendation FROM stocks WHERE LOWER(Sector) = LOWER('information technology') AND LOWER(Region) = LOWER('north america') LIMIT 20",
        "note": "Must use LOWER() for both sector and region"
    },
    {
        "id": 6,
        "category": "Sector/Region Filtering",
        "user_input": "List European financial stocks",
        "expected_sql": "SELECT Company, Ticker, Sector, Region FROM stocks WHERE LOWER(Sector) = LOWER('financials') AND LOWER(Region) = LOWER('europe') LIMIT 20",
        "note": "Case-insensitive matching for categorical filters"
    },
    {
        "id": 7,
        "category": "Sector/Region Filtering",
        "user_input": "Find healthcare companies in Asia",
        "expected_sql": "SELECT Company, Ticker, Sector, Region FROM stocks WHERE LOWER(Sector) = LOWER('health care') AND LOWER(Region) = LOWER('asia') LIMIT 20",
        "note": "Note: 'Health care' has a space in the database"
    },
    
    # Category 3: Recommendation Filtering
    {
        "id": 8,
        "category": "Recommendation Filtering",
        "user_input": "Show me all Strong Buy stocks",
        "expected_sql": "SELECT Company, Ticker, Recommendation, Sector, Region FROM stocks WHERE LOWER(Recommendation) = LOWER('strong buy') LIMIT 20",
        "note": "Case-insensitive, note 'Strong Buy' has space"
    },
    {
        "id": 9,
        "category": "Recommendation Filtering",
        "user_input": "Which tech stocks have a Buy or Strong Buy rating?",
        "expected_sql": "SELECT Company, Ticker, Recommendation, Sector FROM stocks WHERE LOWER(Sector) = LOWER('information technology') AND LOWER(Recommendation) IN (LOWER('buy'), LOWER('strong buy')) LIMIT 20",
        "note": "Multiple values with IN clause, all case-insensitive"
    },
    {
        "id": 10,
        "category": "Recommendation Filtering",
        "user_input": "Find stocks in PWM Universe with buy rating",
        "expected_sql": "SELECT Company, Ticker, Recommendation, PWM_Universe FROM stocks WHERE PWM_Universe = 1 AND LOWER(Recommendation) = LOWER('buy') LIMIT 20",
        "note": "Boolean filter + case-insensitive text filter"
    },
    
    # Category 4: Valuation Screening
    {
        "id": 11,
        "category": "Valuation Screening",
        "user_input": "Find stocks with P/E ratio under 15",
        "expected_sql": "SELECT Company, Ticker, Price_to_Earning_Forward_12M, Sector FROM stocks WHERE Price_to_Earning_Forward_12M IS NOT NULL AND Price_to_Earning_Forward_12M < 15 ORDER BY Price_to_Earning_Forward_12M LIMIT 20",
        "note": "Must check for NULL before numeric comparison"
    },
    {
        "id": 12,
        "category": "Valuation Screening",
        "user_input": "Show me undervalued stocks with high dividend yield",
        "expected_sql": "SELECT Company, Ticker, Price_to_Earning_Forward_12M, Dividend_Yield_FY1 FROM stocks WHERE Price_to_Earning_Forward_12M IS NOT NULL AND Price_to_Earning_Forward_12M < 15 AND Dividend_Yield_FY1 IS NOT NULL AND Dividend_Yield_FY1 > 3.0 ORDER BY Dividend_Yield_FY1 DESC LIMIT 20",
        "note": "Multiple NULL checks and ordering"
    },
    {
        "id": 13,
        "category": "Valuation Screening",
        "user_input": "Which stocks have more than 20% upside potential?",
        "expected_sql": "SELECT Company, Ticker, Price, Target_Price, Target_Price_Ratio FROM stocks WHERE Target_Price_Ratio IS NOT NULL AND Target_Price_Ratio > 1.2 ORDER BY Target_Price_Ratio DESC LIMIT 20",
        "note": "Target_Price_Ratio > 1.2 means 20%+ upside"
    },
    
    # Category 5: Dividend Screening
    {
        "id": 14,
        "category": "Dividend Screening",
        "user_input": "Find high dividend stocks in Europe",
        "expected_sql": "SELECT Company, Ticker, Dividend_Yield_FY1, Sector, Region FROM stocks WHERE LOWER(Region) = LOWER('europe') AND Dividend_Yield_FY1 IS NOT NULL AND Dividend_Yield_FY1 > 4.0 ORDER BY Dividend_Yield_FY1 DESC LIMIT 20",
        "note": "Region filter + dividend filter with NULL check"
    },
    {
        "id": 15,
        "category": "Dividend Screening",
        "user_input": "Show me dividend-paying tech stocks",
        "expected_sql": "SELECT Company, Ticker, Dividend_Yield_Current, Sector FROM stocks WHERE LOWER(Sector) = LOWER('information technology') AND Dividend_Yield_Current IS NOT NULL AND Dividend_Yield_Current > 0 ORDER BY Dividend_Yield_Current DESC LIMIT 20",
        "note": "Filter for any dividend (>0)"
    },
    
    # Category 6: Performance Queries
    {
        "id": 16,
        "category": "Performance Queries",
        "user_input": "What are the top performing stocks this year?",
        "expected_sql": "SELECT Company, Ticker, Relative_Performance_YTD, Sector FROM stocks WHERE Relative_Performance_YTD IS NOT NULL ORDER BY Relative_Performance_YTD DESC LIMIT 20",
        "note": "Order by performance, NULL check"
    },
    {
        "id": 17,
        "category": "Performance Queries",
        "user_input": "Show me worst performing stocks in the past year",
        "expected_sql": "SELECT Company, Ticker, Relative_Performance_One_Year, Sector FROM stocks WHERE Relative_Performance_One_Year IS NOT NULL ORDER BY Relative_Performance_One_Year ASC LIMIT 20",
        "note": "ASC for worst performers"
    },
    
    # Category 7: Profitability Screening
    {
        "id": 18,
        "category": "Profitability Screening",
        "user_input": "Find companies with ROE above 20%",
        "expected_sql": "SELECT Company, Ticker, Return_on_Equity_FY1, Sector FROM stocks WHERE Return_on_Equity_FY1 IS NOT NULL AND Return_on_Equity_FY1 > 20 ORDER BY Return_on_Equity_FY1 DESC LIMIT 20",
        "note": "High profitability filter"
    },
    {
        "id": 19,
        "category": "Profitability Screening",
        "user_input": "Show me profitable stocks with low debt",
        "expected_sql": "SELECT Company, Ticker, Return_on_Equity_FY1, Net_Debt_to_Equity_FY1 FROM stocks WHERE Return_on_Equity_FY1 IS NOT NULL AND Return_on_Equity_FY1 > 15 AND Net_Debt_to_Equity_FY1 IS NOT NULL AND Net_Debt_to_Equity_FY1 < 0.5 LIMIT 20",
        "note": "Combined profitability and leverage filters"
    },
    
    # Category 8: Complex Multi-Criteria (IMPORTANT!)
    {
        "id": 20,
        "category": "Complex Multi-Criteria",
        "user_input": "Find quality tech stocks in North America with buy rating and low P/E",
        "expected_sql": "SELECT Company, Ticker, Price_to_Earning_Forward_12M, Recommendation, Return_on_Equity_FY1 FROM stocks WHERE LOWER(Sector) = LOWER('information technology') AND LOWER(Region) = LOWER('north america') AND LOWER(Recommendation) IN (LOWER('buy'), LOWER('strong buy')) AND Price_to_Earning_Forward_12M IS NOT NULL AND Price_to_Earning_Forward_12M < 20 AND Return_on_Equity_FY1 IS NOT NULL AND Return_on_Equity_FY1 > 15 LIMIT 20",
        "note": "Multiple filters: sector, region, recommendation, valuation, profitability"
    },
    {
        "id": 21,
        "category": "Complex Multi-Criteria",
        "user_input": "Show me undervalued dividend stocks in PWM Universe with upside potential",
        "expected_sql": "SELECT Company, Ticker, Price_to_Earning_Forward_12M, Dividend_Yield_FY1, Target_Price_Ratio, PWM_Universe FROM stocks WHERE PWM_Universe = 1 AND Price_to_Earning_Forward_12M IS NOT NULL AND Price_to_Earning_Forward_12M < 15 AND Dividend_Yield_FY1 IS NOT NULL AND Dividend_Yield_FY1 > 3.0 AND Target_Price_Ratio IS NOT NULL AND Target_Price_Ratio > 1.15 ORDER BY Target_Price_Ratio DESC LIMIT 20",
        "note": "Complex value + income + growth combination"
    },
    
    # Category 9: Aggregations
    {
        "id": 22,
        "category": "Aggregations",
        "user_input": "What's the average P/E ratio by sector?",
        "expected_sql": "SELECT Sector, AVG(Price_to_Earning_Forward_12M) as avg_pe, COUNT(*) as count FROM stocks WHERE Price_to_Earning_Forward_12M IS NOT NULL GROUP BY Sector ORDER BY avg_pe",
        "note": "Aggregation - no LIMIT needed"
    },
    {
        "id": 23,
        "category": "Aggregations",
        "user_input": "How many stocks are there in each region?",
        "expected_sql": "SELECT Region, COUNT(*) as count FROM stocks WHERE Region IS NOT NULL GROUP BY Region ORDER BY count DESC",
        "note": "Simple count by region"
    },
    {
        "id": 24,
        "category": "Aggregations",
        "user_input": "Show me average dividend yield by sector for European stocks",
        "expected_sql": "SELECT Sector, AVG(Dividend_Yield_FY1) as avg_dividend, COUNT(*) as count FROM stocks WHERE LOWER(Region) = LOWER('europe') AND Dividend_Yield_FY1 IS NOT NULL GROUP BY Sector ORDER BY avg_dividend DESC",
        "note": "Filtered aggregation"
    },
    
    # Category 10: Edge Cases
    {
        "id": 25,
        "category": "Edge Cases",
        "user_input": "Find stocks with negative debt (net cash position)",
        "expected_sql": "SELECT Company, Ticker, Net_Debt_to_Equity_FY1, Sector FROM stocks WHERE Net_Debt_to_Equity_FY1 IS NOT NULL AND Net_Debt_to_Equity_FY1 < 0 ORDER BY Net_Debt_to_Equity_FY1 LIMIT 20",
        "note": "Negative values indicate more cash than debt"
    },
    {
        "id": 26,
        "category": "Edge Cases",
        "user_input": "Show me stocks with earnings growth above 20%",
        "expected_sql": "SELECT Company, Ticker, Earning_Per_Share_Change_FY1, Sector FROM stocks WHERE Earning_Per_Share_Change_FY1 IS NOT NULL AND Earning_Per_Share_Change_FY1 > 20 ORDER BY Earning_Per_Share_Change_FY1 DESC LIMIT 20",
        "note": "EPS change is already in percentage"
    },
    {
        "id": 27,
        "category": "Edge Cases",
        "user_input": "Find low volatility stocks",
        "expected_sql": "SELECT Company, Ticker, Beta, Sector FROM stocks WHERE Beta IS NOT NULL AND Beta < 0.8 ORDER BY Beta LIMIT 20",
        "note": "Beta < 0.8 means low volatility"
    },
    
    # Category 11: Case Sensitivity Tests (CRITICAL!)
    {
        "id": 28,
        "category": "Case Sensitivity Tests",
        "user_input": "show me stocks in NORTH AMERICA",
        "expected_sql": "SELECT Company, Ticker, Region FROM stocks WHERE LOWER(Region) = LOWER('north america') LIMIT 20",
        "note": "User input all caps - MUST use LOWER()"
    },
    {
        "id": 29,
        "category": "Case Sensitivity Tests",
        "user_input": "find stocks with recommendation strong buy",
        "expected_sql": "SELECT Company, Ticker, Recommendation FROM stocks WHERE LOWER(Recommendation) = LOWER('strong buy') LIMIT 20",
        "note": "User input all lowercase - MUST use LOWER()"
    },
    {
        "id": 30,
        "category": "Case Sensitivity Tests",
        "user_input": "What is apple's price?",
        "expected_sql": "SELECT Company, Ticker, Price, Currency FROM stocks WHERE LOWER(Company) LIKE LOWER('%apple%') OR LOWER(Ticker) LIKE LOWER('%aapl%') LIMIT 1",
        "note": "Mixed case user input - still needs LOWER()"
    },
    
    # Category 12: Comparison Queries
    {
        "id": 31,
        "category": "Comparison Queries",
        "user_input": "Compare Apple and Microsoft P/E ratios",
        "expected_sql": "SELECT Company, Ticker, Price_to_Earning_Forward_12M FROM stocks WHERE (LOWER(Company) LIKE LOWER('%apple%') OR LOWER(Ticker) LIKE LOWER('%aapl%')) OR (LOWER(Company) LIKE LOWER('%microsoft%') OR LOWER(Ticker) LIKE LOWER('%msft%')) LIMIT 2",
        "note": "Multiple company lookup"
    },
    {
        "id": 32,
        "category": "Comparison Queries",
        "user_input": "Show me Tesla's metrics compared to sector average",
        "expected_sql": "SELECT Company, Ticker, Price_to_Earning_Forward_12M, Return_on_Equity_FY1, Sector FROM stocks WHERE LOWER(Company) LIKE LOWER('%tesla%') OR LOWER(Ticker) LIKE LOWER('%tsla%') LIMIT 1",
        "note": "First get Tesla's data (sector average would need second query or JOIN)"
    },
    
    # Category 13: Time-based Queries
    {
        "id": 33,
        "category": "Time-based Queries",
        "user_input": "Show me stocks with recent recommendations",
        "expected_sql": "SELECT Company, Ticker, Recommendation, Recommendation_Date FROM stocks WHERE Recommendation_Date >= '2024-01-01' ORDER BY Recommendation_Date DESC LIMIT 20",
        "note": "Date filtering"
    },
    {
        "id": 34,
        "category": "Time-based Queries",
        "user_input": "Which stocks are on the active focus list?",
        "expected_sql": "SELECT Company, Ticker, Focus_List_Status, Focus_List_Status_Date FROM stocks WHERE LOWER(Focus_List_Status) = LOWER('active') ORDER BY Focus_List_Status_Date DESC LIMIT 20",
        "note": "Filter by focus list status"
    },
    
    # Category 14: Currency-specific
    {
        "id": 35,
        "category": "Currency-specific",
        "user_input": "Show me USD-traded stocks with high dividend",
        "expected_sql": "SELECT Company, Ticker, Currency, Dividend_Yield_FY1 FROM stocks WHERE UPPER(Currency) = 'USD' AND Dividend_Yield_FY1 IS NOT NULL AND Dividend_Yield_FY1 > 4.0 ORDER BY Dividend_Yield_FY1 DESC LIMIT 20",
        "note": "Currency filter (already uppercase in DB)"
    },
]


# Example usage:
if __name__ == "__main__":
    # Print summary
    print(f"Total test cases: {len(TEST_CASES)}")
    
    # Group by category
    from collections import defaultdict
    by_category = defaultdict(list)
    for test in TEST_CASES:
        by_category[test['category']].append(test)
    
    print(f"\nTest cases by category:")
    for category, tests in by_category.items():
        print(f"  {category}: {len(tests)} tests")
    
    # Print first test case
    print(f"\nExample test case:")
    test = TEST_CASES[0]
    print(f"  ID: {test['id']}")
    print(f"  Category: {test['category']}")
    print(f"  User Input: {test['user_input']}")
    print(f"  Expected SQL: {test['expected_sql']}")
    print(f"  Note: {test['note']}")
    
    # Run simple validation
    print(f"\n\nRunning validation...")
    for test in TEST_CASES:
        # Check all required fields
        assert 'id' in test
        assert 'category' in test
        assert 'user_input' in test
        assert 'expected_sql' in test
        assert 'note' in test
        
        # Check LOWER() usage for text comparisons (critical!)
        sql_lower = test['expected_sql'].lower()
        if any(field in sql_lower for field in ['region', 'sector', 'recommendation', 'company']):
            if 'lower(' not in sql_lower and test['id'] != 35:  # Currency is exception
                print(f"⚠️ WARNING: Test {test['id']} might be missing LOWER() usage!")
    
    print("✅ All test cases validated!")
