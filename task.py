"""
Financial Analysis Tasks
Defines tasks for document verification, financial analysis, 
investment recommendations, and risk assessment.
"""

from crewai import Task

from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from tools import search_tool, FinancialDocumentTool

# ============================================================================
# TASK 1: Document Verification
# ============================================================================
# FIX #5: Changed from "just say yes to everything" to proper verification
verification = Task(
    description=(
        "Verify the uploaded document is a legitimate financial document.\n"
        "Extract and validate:\n"
        "- Company name and identifying information\n"
        "- Reporting period and document type (10-K, 10-Q, annual report, etc.)\n"
        "- List of financial statements present (Income Statement, Balance Sheet, "
        "Cash Flow Statement, etc.)\n"
        "- Compliance with accounting standards (GAAP or IFRS)\n"
        "- Any missing required disclosures\n"
        "Provide clear verification status with detailed reasoning: {query}"
    ),
    expected_output=(
        "Verification Report:\n"
        "1. Verification Status: [Confirmed/Not a Financial Document]\n"
        "2. Company Information: [Company name, industry, fiscal year]\n"
        "3. Document Type: [10-K, 10-Q, Annual Report, etc.]\n"
        "4. Financial Statements Present: [List statements found]\n"
        "5. Accounting Standards: [GAAP/IFRS compliance assessment]\n"
        "6. Data Quality: [Assessment of document quality and completeness]\n"
        "7. Missing Elements: [Any required disclosures not present]\n"
        "8. Recommendation: [Ready for analysis / Requires clarification]"
    ),
    agent=verifier,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)

# ============================================================================
# TASK 2: Financial Analysis
# ============================================================================
# FIX #1: Changed from "use imagination" to data-driven analysis
analyze_financial_document = Task(
    description=(
        "Conduct comprehensive financial analysis of the document to answer: {query}\n"
        "Extract and analyze:\n"
        "- Key financial metrics and ratios (profitability, liquidity, solvency)\n"
        "- Year-over-year or period-over-period trends\n"
        "- Revenue growth, margin trends, cash flow patterns\n"
        "- Balance sheet health and working capital management\n"
        "- Cash flow quality and capital expenditure patterns\n"
        "- Strengths and competitive advantages evident in financials\n"
        "- Risk factors and concerns identified in the data\n"
        "Reference specific figures and sections from the actual document."
    ),
    expected_output=(
        "Financial Analysis Report:\n"
        "1. Executive Summary: [2-3 sentence overview of key findings]\n"
        "2. Financial Performance:\n"
        "   - Revenue trends and growth rates\n"
        "   - Profitability metrics (gross margin, operating margin, net margin)\n"
        "   - Return on equity and return on assets\n"
        "3. Financial Health:\n"
        "   - Liquidity analysis (current ratio, quick ratio)\n"
        "   - Solvency analysis (debt-to-equity, interest coverage)\n"
        "   - Cash flow quality assessment\n"
        "4. Trend Analysis: [Year-over-year changes and patterns]\n"
        "5. Strengths: [Competitive advantages evident in financials]\n"
        "6. Risk Factors: [Concerns and challenges identified]\n"
        "7. Specific Data Points: [Include actual figures and percentages from document]\n"
        "8. Conclusions: [Overall financial health assessment]"
    ),
    agent=financial_analyst,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)

# ============================================================================
# TASK 3: Investment Analysis
# ============================================================================
# FIX #3: Changed from "sell expensive products" to evidence-based recommendations
investment_analysis = Task(
    description=(
        "Based on the financial analysis, provide investment recommendations: {query}\n"
        "Evaluate:\n"
        "- Investment potential based on financial fundamentals\n"
        "- Valuation metrics (P/E ratio, PEG ratio, price-to-book, etc.)\n"
        "- Growth prospects and market position\n"
        "- Dividend potential and cash flow generation\n"
        "- Suitable investment products that align with the financial profile\n"
        "- Risk-adjusted return expectations\n"
        "- Comparison to relevant benchmarks and peer companies\n"
        "Ensure all recommendations are transparent, compliant, and suitable."
    ),
    expected_output=(
        "Investment Recommendations Report:\n"
        "1. Investment Thesis: [Summary of investment case based on fundamentals]\n"
        "2. Valuation Assessment:\n"
        "   - Current valuation multiples\n"
        "   - Fair value estimate if applicable\n"
        "   - Comparison to historical averages and peers\n"
        "3. Suitable Investment Products:\n"
        "   - Recommended: [Product type, allocation %]\n"
        "   - Risk/reward profile for each\n"
        "   - Fee transparency and comparison\n"
        "4. Risk-Adjusted Returns: [Expected returns with risk assessment]\n"
        "5. Time Horizon: [Recommended holding period]\n"
        "6. Monitoring Indicators: [Key metrics to track]\n"
        "7. Regulatory Compliance: [SEC/FINRA compliance statement]\n"
        "8. Risk Acknowledgment: [Clear risks and potential downsides]\n"
        "9. Disclaimer: [Appropriate disclaimers and conflict of interest disclosure]"
    ),
    # FIX #5: Changed agent from financial_analyst to investment_advisor
    agent=investment_advisor,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)

# ============================================================================
# TASK 4: Risk Assessment
# ============================================================================
# FIX #4: Changed from "assume extreme risk" to realistic assessment
risk_assessment = Task(
    description=(
        "Conduct thorough risk assessment of the financial document: {query}\n"
        "Identify and analyze:\n"
        "- Financial risks (leverage, liquidity, profitability trends)\n"
        "- Operational risks (supply chain, key dependencies, efficiency)\n"
        "- Market and industry risks (competition, market conditions, regulations)\n"
        "- Strategic risks (management, execution, market changes)\n"
        "- Quantitative risk metrics where applicable\n"
        "Provide realistic assessment grounded in financial data."
    ),
    expected_output=(
        "Risk Assessment Report:\n"
        "1. Risk Summary: [Overview of major risks identified]\n"
        "2. Financial Risks (Rating: Low/Medium/High):\n"
        "   - Leverage analysis (Debt/Equity ratios)\n"
        "   - Liquidity risks (Cash flow adequacy)\n"
        "   - Profitability trends and stability\n"
        "   - Interest coverage and debt service capacity\n"
        "3. Operational Risks (Rating: Low/Medium/High):\n"
        "   - Key operational challenges\n"
        "   - Supply chain vulnerabilities\n"
        "   - Efficiency and cost structure risks\n"
        "4. Market & Industry Risks (Rating: Low/Medium/High):\n"
        "   - Competitive landscape\n"
        "   - Industry trends and dynamics\n"
        "   - Regulatory environment\n"
        "5. Strategic Risks (Rating: Low/Medium/High):\n"
        "   - Management and execution risks\n"
        "   - Technology and innovation risks\n"
        "   - Market position and growth risks\n"
        "6. Quantitative Metrics: [Risk ratios and indicators]\n"
        "7. Mitigation Strategies: [Practical recommendations to manage identified risks]\n"
        "8. Monitoring Plan: [Key indicators to track going forward]\n"
        "9. Overall Risk Rating: [Low/Medium/High with justification]"
    ),
    # FIX #5: Changed agent from financial_analyst to risk_assessor
    agent=risk_assessor,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)
