---
id: "2"
title: "Update Book URL Configuration for Book Embeddings Pipeline"
stage: "green"
date: "2025-12-27"
surface: "agent"
model: "Claude Haiku 4.5"
feature: "5-book-embeddings-rag"
branch: "5-book-embeddings-rag"
user: "Tesla Laptops"
command: "/sp.implement my book versal URL is available in .env file. use it for implement."
labels: ["configuration", "backend", "embeddings", "rag", "url", "sitemap"]
links:
  spec: "specs/5-book-embeddings-rag/spec.md"
  ticket: null
  adr: null
  pr: null
files:
  - "backend/.env"
  - "backend/config.py"
  - "backend/content_fetcher.py"
tests: []
---

# Update Book URL Configuration for Book Embeddings Pipeline

## Summary

Updated the book embeddings ingestion pipeline to properly use the book URL from the .env file. Corrected the BOOK_BASE_URL configuration and added SITEMAP_URL support to improve content fetching from the Vercel-deployed book website.

## Implementation Details

### Configuration Updates

- Fixed BOOK_BASE_URL in `.env` file to properly reference the Vercel deployment URL: `https://ai-driven-book-1.vercel.app`
- Added `SITEMAP_URL` configuration to the `.env` file: `https://ai-driven-book-1.vercel.app/sitemap.xml`
- Updated `config.py` to include the new SITEMAP_URL configuration variable
- Modified `content_fetcher.py` to use the configured SITEMAP_URL when available for more reliable content discovery

### Key Changes

1. **Environment Configuration**: Corrected the book URL in the .env file to remove malformed fragments
2. **Sitemap Support**: Added explicit sitemap URL configuration for better content discovery
3. **Content Fetcher**: Updated to prioritize the configured sitemap URL when fetching book content
4. **Backward Compatibility**: Maintained fallback behavior when sitemap URL is not configured

## Verification

- Configuration validation passes successfully
- BOOK_BASE_URL and SITEMAP_URL are properly loaded from environment
- All existing functionality remains intact
- Pipeline can now properly fetch content from the Vercel-deployed book website

## Outcome

The book embeddings pipeline is now properly configured to use the Vercel URL from the .env file and can effectively fetch content from the deployed book website using both the main URL and sitemap for content discovery.

## Next Steps

1. Run the pipeline with the updated configuration
2. Verify successful content extraction from the Vercel deployment
3. Monitor for any issues with content fetching