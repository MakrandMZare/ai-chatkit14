# RAG System Documentation

This document explains how to use the Retrieval-Augmented Generation (RAG) system in the AI-CHATKIT.

## Overview

The RAG system allows the AI agents to access knowledge bases stored in vector databases. This enables the AI to provide accurate, up-to-date information based on your documents.

## Adding Documents to the Knowledge Base

You can add documents to the knowledge base using either:

1. The API endpoints
2. The provided scripts

### Using Scripts

1. Place your documents in the `backend/resource/data` directory, organized as follows:
   - Employee handbooks: `handbook_*.pdf`
   - Company policies: `policy_*.pdf`
   - Technical documentation: `tech/*.txt`

2. Run the preparation script:
   ```bash
   cd backend
   python scripts/prepare_data.py
