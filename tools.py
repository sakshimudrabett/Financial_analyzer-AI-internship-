"""
Financial Document Analysis Tools
Provides tools for reading PDFs, analyzing investments, and assessing risks.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# FIX #1: Added missing import for PdfReader (was using undefined "Pdf" class)
# ============================================================================
from pypdf import PdfReader

from crewai_tools import tools
from crewai_tools.tools.serper_dev_tool import SerperDevTool

# Creating search tool for market research
search_tool = SerperDevTool()


# ============================================================================
# TOOL 1: Financial Document Reader
# ============================================================================
class FinancialDocumentTool:
    """Tool for reading and processing financial documents in PDF format"""

    @staticmethod  # FIX #3: Added @staticmethod decorator (was missing 'self')
    def read_data_tool(path='data/sample.pdf'):
        """
        Read and extract text from a PDF financial document.

        Args:
            path (str): Path to the PDF file. Defaults to 'data/sample.pdf'.

        Returns:
            str: Extracted text content from the PDF

        Raises:
            FileNotFoundError: If the PDF file doesn't exist
            Exception: If PDF cannot be read properly
        """

        # Validate file exists
        if not os.path.exists(path):
            raise FileNotFoundError(f"PDF file not found at: {path}")

        try:
            # FIX #1: Use pypdf.PdfReader instead of undefined Pdf class
            pdf_reader = PdfReader(path)

            full_report = ""

            # Extract text from each page
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    content = page.extract_text()

                    # FIX #2: Use efficient replace() instead of O(n²) while loop
                    # Remove triple+ newlines but preserve double newlines for structure
                    while "\n\n\n" in content:
                        content = content.replace("\n\n\n", "\n\n")

                    full_report += f"--- Page {page_num + 1} ---\n{content}\n"

                except Exception as page_error:
                    print(f"Warning: Could not extract text from page {page_num + 1}: {page_error}")
                    continue

            if not full_report.strip():
                raise ValueError("No text content found in PDF")

            return full_report

        except FileNotFoundError:
            raise
        except Exception as e:
            raise Exception(f"Error reading PDF file {path}: {str(e)}")


# ============================================================================
# TOOL 2: Investment Analysis Tool
# ============================================================================
class InvestmentTool:
    """Tool for analyzing investment opportunities based on financial data"""

    @staticmethod
    def analyze_investment_tool(financial_document_data):
        """
        Process and prepare financial data for investment analysis.

        Args:
            financial_document_data (str): Extracted financial document text

        Returns:
            str: Processed data ready for investment analysis
        """

        if not financial_document_data or not financial_document_data.strip():
            return "Error: No financial data provided"

        processed_data = financial_document_data

        # FIX #2: Use efficient string replace() instead of O(n²) character loop
        # Remove double spaces (common PDF extraction artifacts)
        processed_data = processed_data.replace("  ", " ")

        # Remove excessive blank lines
        while "\n\n\n" in processed_data:
            processed_data = processed_data.replace("\n\n\n", "\n\n")

        # Strip leading/trailing whitespace
        processed_data = processed_data.strip()

        # Basic validation
        if len(processed_data) < 100:
            return "Warning: Very short document - may not contain sufficient financial data"

        return f"Financial data processed successfully.\nData size: {len(processed_data)} characters"

        # TODO: Implement advanced investment analysis
        # - Calculate key financial ratios (P/E, ROE, Debt/Equity, etc.)
        # - Identify trends and patterns in financial metrics
        # - Generate investment recommendations based on fundamentals
        # - Compare against industry benchmarks


# ============================================================================
# TOOL 3: Risk Assessment Tool
# ============================================================================
class RiskTool:
    """Tool for assessing financial and investment risks"""

    @staticmethod
    def create_risk_assessment_tool(financial_document_data):
        """
        Create risk assessment based on financial document data.

        Args:
            financial_document_data (str): Extracted financial document text

        Returns:
            str: Risk assessment analysis
        """

        if not financial_document_data or not financial_document_data.strip():
            return "Error: No financial data provided for risk assessment"

        # Clean the data efficiently
        processed_data = financial_document_data.strip()
        processed_data = processed_data.replace("  ", " ")

        # Basic validation
        if len(processed_data) < 100:
            return "Warning: Document too short for comprehensive risk assessment"

        return f"Risk assessment data prepared.\nDocument size: {len(processed_data)} characters"

        # TODO: Implement comprehensive risk assessment
        # - Analyze leverage ratios (Debt/Equity, Interest Coverage)
        # - Assess liquidity risks (Current Ratio, Quick Ratio, Cash Flow)
        # - Identify operational risks from financial statements
        # - Evaluate market and industry risks
        # - Generate risk ratings (Low, Medium, High)
        # - Recommend risk mitigation strategies
        # - Provide scenario analysis for adverse conditions
