import sys
import os
import subprocess

def install_and_import(package):
    try:
        __import__(package)
    except ImportError:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])

# Ensure python-docx is installed
install_and_import("docx")

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def create_presentation_document():
    doc = Document()
    
    # Define styles and colors
    title_style = doc.styles['Title']
    title_font = title_style.font
    title_font.name = 'Arial'
    title_font.size = Pt(28)
    title_font.bold = True
    title_font.color.rgb = RGBColor(10, 37, 64) # Dark Blue
    
    heading1_style = doc.styles['Heading 1']
    h1_font = heading1_style.font
    h1_font.name = 'Arial'
    h1_font.size = Pt(18)
    h1_font.bold = True
    h1_font.color.rgb = RGBColor(30, 80, 120) # Blue
    
    heading2_style = doc.styles['Heading 2']
    h2_font = heading2_style.font
    h2_font.name = 'Arial'
    h2_font.size = Pt(14)
    h2_font.bold = True
    h2_font.italic = True
    h2_font.color.rgb = RGBColor(100, 110, 120) # Gray
    
    # Document Title
    doc.add_heading("ResearchAI Presentation Outline & Slides Content", level=0)
    p = doc.add_paragraph("This document outlines the slide-by-slide structure, text content, visual layouts, and presenter notes for the ResearchAI project presentation.")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_page_break()
    
    slides = [
        {
            "num": 1,
            "title": "Title Slide",
            "slide_title": "ResearchAI: Agentic Literature Analysis & System Architecture Assistant",
            "subtitle": "An AI-powered agentic workspace for structural paper ingestion, literature comparison, and intent-based diagram generation.",
            "visual": "A sleek dark-themed workspace dashboard mockup showing a research paper on the left, an architectural diagram in the center, and a chatbot interaction panel on the right.",
            "points": [
                "Presenter Name / Capstone Team Details",
                "Department of Computer Science / Engineering",
                "Date of Presentation"
            ],
            "notes": "Good morning/afternoon everyone. Today, we are presenting ResearchAI. Researchers spend a significant portion of their time reading papers, finding prior art, and creating visual diagrams of complex systems. ResearchAI acts as an agentic workspace that automates these tedious tasks."
        },
        {
            "num": 2,
            "title": "The Problem Statement",
            "slide_title": "The Pain Points in Modern Literature Research",
            "subtitle": "Why current methods fall short",
            "visual": "A split visual diagram: Left side showing a researcher overwhelmed by piles of papers and browser tabs; Right side showing key challenge labels.",
            "points": [
                "Information Overload: Thousands of papers published daily, making search queries noisy.",
                "Manual Data Extraction: Researchers spend hours manually finding datasets, results, and methodologies inside dense PDFs.",
                "Novelty Verification Bottleneck: Hard to quickly determine if a proposed approach overlaps with already published papers.",
                "Visualization Challenges: Translating text-based system descriptions into accurate architecture diagrams takes manual graphic design effort."
            ],
            "notes": "Let's look at the core problem. Reading research papers is hard, but finding prior art and verifying the novelty of a new idea is harder. Standard keyword search returns too many irrelevant papers, and researchers have to manually scan pages to compare methodologies."
        },
        {
            "num": 3,
            "title": "The Proposed Solution",
            "slide_title": "ResearchAI: Unified Agentic Workspace",
            "subtitle": "Automating extraction, comparison, and design",
            "visual": "A circular diagram with three pillars: (1) Structured Ingestion (2) Literature Cross-Reference (3) Intent-Based Diagramming.",
            "points": [
                "13-Field Ingestion Pipeline: Automatically extracts structural parameters (methodologies, datasets, results) into a structured system of record.",
                "Novelty Verification Engine: Queries arXiv, Semantic Scholar, and DuckDuckGo concurrently to compute genuine similarity scores.",
                "Pure Intent-Based Visualization: Chat-driven diagram generation grounded directly in the paper's parsed architecture modules."
            ],
            "notes": "Our solution is ResearchAI. By uploading a single PDF, the platform automatically parses the text, extracts key fields, queries databases for similar papers, computes a novelty score, and lets the user chat and generate system diagrams from the paper's contents."
        },
        {
            "num": 4,
            "title": "Multi-Agent System Architecture",
            "slide_title": "Agentic Orchestration via LangGraph",
            "subtitle": "Behind the scenes of the multi-agent network",
            "visual": "A node-based flowchart representing the LangGraph routing: Ingestion PDF -> parse_agent -> summarization_agent -> novelty_check_agent -> similarity_analysis_agent -> novelty_report_agent -> Save to SQLite DB.",
            "points": [
                "Supervisor Router: Directs requests dynamically based on user messages and file uploads.",
                "Stategraph Management: Maintains shared context (e.g., extracted title, search query, text) across independent agents.",
                "Decoupled Async Workflows: Allows parsing, web searching, and analysis to run in parallel without blocking the user interface."
            ],
            "notes": "The backbone of ResearchAI is LangGraph. Instead of a single linear chain, we use a StateGraph. When a PDF is uploaded, a parsing agent extracts raw text. A summarizer structures the content. This triggers the novelty check, similarity analysis, and report agents, ultimately saving the structured output to our SQLite database."
        },
        {
            "num": 5,
            "title": "Deep Dive: Structural Ingestion Pipeline",
            "slide_title": "13-Field Extraction: Ground Truth Source of Record",
            "subtitle": "Breaking down dense papers into structured databases",
            "visual": "A table showcasing the 13 fields with example values extracted from an AI paper.",
            "points": [
                "Key fields extracted: Research Topic, Problem Statement, Objectives, Methodology, Proposed Approach, System Architecture, Components/Modules, Data Flow, Algorithms, Datasets, Inputs/Outputs, Results, and Key Findings.",
                "Ensures the system has structured database-backed metadata for accurate comparison and diagramming.",
                "Support for multiple formats: PDF, DOCX, TXT, and Markdown."
            ],
            "notes": "To analyze a paper, we extract 13 key structural fields. This includes not just summaries, but actual technical details like datasets used, specific algorithms, inputs/outputs, and quantitative results. This creates a rich, structured database record for the document."
        },
        {
            "num": 6,
            "title": "Deep Dive: Literature Search & Retrieval",
            "slide_title": "Concurrent Multi-Source Literature Retrieval",
            "subtitle": "Finding related papers across academic APIs",
            "visual": "A timeline chart showing the parallel query streams: Title Query & LLM-Generated Keyword Query running simultaneously against arXiv, Semantic Scholar, and DuckDuckGo.",
            "points": [
                "Extracted Title Query: Searches for exact or near-exact duplicates of the uploaded paper's title.",
                "LLM Topic Query: Generates 1-5 word search query representing the core methodology to fetch similar research papers.",
                "API Aggregator: Queries arXiv API, Semantic Scholar API, and DuckDuckGo PDF Search concurrently.",
                "Deduplication: Programmatically strips non-alphanumeric title strings to eliminate overlapping results."
            ],
            "notes": "Once we have the paper's title and keywords, we query multiple databases in parallel. We use both the exact title and an LLM-generated search query. This searches arXiv, Semantic Scholar, and DuckDuckGo concurrently to build a unified list of similar papers."
        },
        {
            "num": 7,
            "title": "Deep Dive: Novelty & Duplicate Check Logic",
            "slide_title": "Dual-Engine Novelty Scoring & Duplicate Protection",
            "subtitle": "How the final novelty score is computed",
            "visual": "A decision tree diagram showing: If exact title match is found -> Force Novelty Score to 0 and alert researcher. If no exact match -> Perform peer-review similarity analysis -> Score 0-100.",
            "points": [
                "Title Difference Sorting: Compares candidate titles to the uploaded paper's title using character length differences.",
                "Top 4 Selection: Selects the 4 most relevant papers based on title matching and API relevance rankings.",
                "LLM Peer Review: Compares methodology, contributions, and gaps of the uploaded paper against the 4 selected papers.",
                "Programmatic 0-Score Override: If the title match is exact (duplicate paper), the backend overrides the LLM and forces the score to 0."
            ],
            "notes": "How do we compute the novelty score? Out of all retrieved papers, we sort and filter down to the 4 most relevant. We use the LLM to compare methodology, contributions, and gaps. Importantly, if the paper is already published, our backend has a programmatic safeguard that overrides the score and sets it to 0, ensuring complete duplicate protection."
        },
        {
            "num": 8,
            "title": "Interactive Workspace & Voice Synthesis",
            "slide_title": "Interactive UI & Voice Workspace",
            "subtitle": "Providing a premium research experience",
            "visual": "Screenshots of the dark-themed UI showing markdown summaries, chat history, and voice synthesiser controls.",
            "points": [
                "Premium Dark Theme: A responsive interface styled with Vanilla CSS and animations.",
                "Text-to-Speech & Speech-to-Text: Integrated Web-speech API allowing researchers to converse verbally with the paper.",
                "Contextual RAG Chat: ChromaDB indexes the parsed document to allow specific page/section questions."
            ],
            "notes": "The frontend is a dark-themed React app designed for ease of use. It features text-to-speech and speech-to-text so researchers can verbally ask questions about the paper. ChromaDB handles document indexing to allow rapid vector search queries."
        },
        {
            "num": 9,
            "title": "Technology Stack",
            "slide_title": "System Technology Stack",
            "subtitle": "Robust modern frameworks for performance",
            "visual": "A 2x2 grid grouping the technologies: Frontend, Backend, Agents/AI, and Database.",
            "points": [
                "Backend: FastAPI (Asynchronous execution), Uvicorn.",
                "Agentic Framework: LangGraph (StateGraph workflows), LangChain.",
                "Databases: SQLite (Metadata caching via SQLAlchemy) & ChromaDB (Vector store).",
                "Frontend: React, Vite, Vanilla CSS, Lucide icons."
            ],
            "notes": "Here is our technology stack. We use React and Vite with Vanilla CSS for a fast, responsive frontend. The backend is built on FastAPI and LangGraph to run our multi-agent pipelines. SQLite stores structured metadata, and ChromaDB handles document chunk embeddings."
        },
        {
            "num": 10,
            "title": "Project Summary & Future Work",
            "slide_title": "Conclusion & Next Steps",
            "subtitle": "Future roadmap for ResearchAI",
            "visual": "A progress bar or roadmap timeline pointing towards future releases.",
            "points": [
                "Summary: Delivered a fully functional agentic workspace that parses papers, checks novelty, and generates architecture diagrams.",
                "Future Work - Local Embeddings: Fine-tune local SentenceTransformers for offline semantic comparison.",
                "Future Work - Multi-Document: Support side-by-side comparative analysis of multiple uploaded PDFs simultaneously.",
                "Future Work - LaTeX Integration: Support direct exports and imports from Overleaf/LaTeX source files."
            ],
            "notes": "In conclusion, ResearchAI solves the tedious manual tasks of research. In the future, we plan to use local sentence embeddings for offline similarity checks, add support for multi-document comparisons, and integrate with LaTeX."
        }
    ]
    
    for slide in slides:
        doc.add_heading(f"Slide {slide['num']}: {slide['title']}", level=1)
        
        doc.add_heading("Slide Content:", level=2)
        
        # Slide Title & Subtitle
        p_title = doc.add_paragraph()
        r_title_label = p_title.add_run("Main Title: ")
        r_title_label.bold = True
        p_title.add_run(slide['slide_title'])
        
        p_sub = doc.add_paragraph()
        r_sub_label = p_sub.add_run("Subtitle: ")
        r_sub_label.bold = True
        p_sub.add_run(slide['subtitle'])
        
        # Visual Idea
        p_vis = doc.add_paragraph()
        r_vis_label = p_vis.add_run("Visual Idea: ")
        r_vis_label.bold = True
        p_vis.add_run(slide['visual'])
        
        # Bullet Points
        doc.add_heading("Bullet Points:", level=2)
        for pt in slide['points']:
            doc.add_paragraph(pt, style='List Bullet')
            
        # Presenter Notes
        doc.add_heading("Presenter Script / Notes:", level=2)
        doc.add_paragraph(slide['notes'])
        
        doc.add_paragraph("-" * 40) # Divider
        doc.add_page_break()
        
    output_path = os.path.abspath(os.path.join(os.getcwd(), "presentation_content.docx"))
    doc.save(output_path)
    print(f"Document created successfully at: {output_path}")

if __name__ == "__main__":
    create_presentation_document()
