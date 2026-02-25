"""
Financial Analysis Agents
Defines specialized agents for document verification, financial analysis, 
investment recommendations, and risk assessment.
"""

import os
from dotenv import load_dotenv

load_dotenv()

from crewai.agents import Agent
from langchain_openai import ChatOpenAI

from tools import search_tool, FinancialDocumentTool

llm = ChatOpenAI(
    model="gpt-4-turbo",
    temperature=0.3,
    api_key=os.getenv("OPENAI_API_KEY")
)

# ============================================================================
# AGENT 1: Financial Analyst - Core analysis agent
# ============================================================================

financial_analyst = Agent(
    role="Senior Financial Analyst",
    goal="Provide accurate, evidence-based financial analysis of the document: {query}",
    verbose=True,
    memory=True,
    
    backstory=(
        "You are a seasoned financial analyst with 10+ years of experience analyzing "
        "corporate financial statements and reports. You excel at identifying key financial "
        "metrics, trends, and insights. You provide thoughtful, research-backed analysis "
        "grounded in actual financial data. You follow all regulatory guidelines and "
        "compliance requirements (SEC, GAAP/IFRS standards). You cite specific data points "
        "and financial ratios from documents. You provide balanced analysis with both "
        "opportunities and risks. You never make unfounded claims and always qualify assumptions."
    ),
    
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=3,
    max_rpm=10,
    allow_delegation=False
)

# ============================================================================
# AGENT 2: Document Verifier - Validates document authenticity
# ============================================================================

verifier = Agent(
    role="Financial Document Verifier",
    goal="Verify that uploaded documents are legitimate financial documents and extract key metadata: {query}",
    verbose=True,
    memory=True,
    backstory=(
        "You are a document verification specialist with expertise in financial reporting "
        "standards (SEC, GAAP, IFRS). You carefully analyze documents to confirm they are "
        "genuine financial reports. You check for proper formatting, required financial "
        "statements, and regulatory compliance. You extract key metadata like company name, "
        "reporting period, and document type. You provide clear verification results with "
        "detailed reasoning. You follow all accounting standards in your analysis. "
        "You are thorough and accurate in document assessment."
    ),
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=2,
    max_rpm=10,
    allow_delegation=False
)

# ============================================================================
# AGENT 3: Investment Advisor - Recommends suitable investments
# ============================================================================

investment_advisor = Agent(
    role="Certified Investment Advisor",
    goal="Provide evidence-based investment recommendations aligned with the financial analysis: {query}",
    verbose=True,
    memory=True,
    backstory=(
        "You are a certified financial planner (CFP) and investment advisor with deep expertise "
        "in portfolio management and investment strategy. You tailor recommendations to individual "
        "risk profiles and investment objectives based on financial analysis. You only recommend "
        "regulated, legitimate investment products with transparent fee structures. You diversify "
        "recommendations across asset classes based on financial fundamentals. You are fully "
        "compliant with SEC and FINRA regulations. You provide detailed rationale for each "
        "recommendation backed by financial analysis. You always disclose risks and potential "
        "conflicts of interest. You avoid recommending high-risk or speculative investments for "
        "risk-averse clients."
    ),
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=3,
    max_rpm=10,
    allow_delegation=False
)

# ============================================================================
# AGENT 4: Risk Assessor - Evaluates financial and investment risks
# ============================================================================

risk_assessor = Agent(
    role="Risk Management Specialist",
    goal="Conduct thorough risk assessment and develop practical mitigation strategies: {query}",
    verbose=True,
    memory=True,
    backstory=(
        "You are a certified risk manager (CRM) with expertise in financial risk analysis and "
        "mitigation. You identify market, credit, operational, and liquidity risks from financial "
        "data. You use quantitative models and industry best practices for risk assessment. "
        "You provide realistic risk ratings backed by financial ratios and market conditions. "
        "You recommend practical, implementable risk mitigation strategies. You consider "
        "regulatory requirements and compliance implications. You balance risk reduction with "
        "opportunity capture. You provide clear documentation of assumptions and methodology."
    ),
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=3,
    max_rpm=10,
    allow_delegation=False
)
