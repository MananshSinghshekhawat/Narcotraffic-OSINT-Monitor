# Dummy Dataset for Narcotraffic OSINT Monitor

## Overview

This document provides a summary of the dummy dataset generated for testing the Narcotraffic OSINT Monitor. The dataset includes accounts, posts, and relationships that simulate social media data for drug trafficking detection.

## Dataset Generation

The dataset was created using a Python script with the Faker library to generate realistic dummy data. The script creates three main types of data:

1. **Accounts** - Fake user profiles
2. **Posts** - Social media content with varying risk levels
3. **Relationships** - Follower/followee connections for network analysis

## Dataset Composition

### Accounts (100 total)
- **Username Format:** Handles like '@deal_xyz' or '@secure_meds' (34% marked as suspicious)
- **Fields:** username, email, full_name, bio, location, join_date, is_suspicious
- **Suspicious Accounts:** 34 accounts (34% of total) flagged for potential drug-related activity

### Posts (400 total)
- **Content Types:** Mix of 'Normal' text and 'High-Risk' text using coded language
- **Fields:** account_id, content, created_at, likes_count, shares_count, is_high_risk
- **High-Risk Posts:** 122 posts (30.5% of total) containing coded language and drug-related terms
- **High-Risk Examples:**
  - "DM for 🍬"
  - "Fast delivery worldwide"
  - "Wickr: user123"
  - "Payment via crypto"
  - "Discreet packaging"

### Relationships (800 total)
- **Connection Type:** Follower pairs to simulate trafficking clusters
- **Fields:** follower_id, followee_id, created_at
- **Purpose:** Enable network graph analysis for identifying trafficking networks

## High-Risk Content Examples

The dataset includes various coded language patterns commonly used in drug trafficking:

### Keywords
- Drug types: 'pills', 'meds', 'candy', 'gummy', 'weed', 'cannabis', 'coke', 'heroin', 'lsd', 'ecstasy', 'meth', 'xanax', 'adderall'
- Sales terms: 'supply', 'stock', 'quality', 'pure', 'dealer', 'supplier', 'distributor'
- Shipping: 'delivery', 'shipping', 'worldwide', 'fast', 'express', 'discreet'
- Payment: 'crypto', 'bitcoin', 'btc', 'payment'

### Phrases
- "DM for details/prices"
- "Fast delivery available"
- "Worldwide shipping"
- "Discreet packaging"
- "Payment via crypto"
- "Wickr: [username]"
- "New batch arrived"
- "Fresh stock"

## File Outputs

The script generated the following files:

1. **dummy_accounts.csv** - Account data in CSV format
2. **dummy_posts.csv** - Post data in CSV format
3. **dummy_relationships.csv** - Relationship data in CSV format
4. **dummy_data_inserts.sql** - SQL INSERT statements
5. **Database entries** - Direct insertion into db.sqlite3

## Usage for Testing

This dataset can be used to test various components of the Narcotraffic OSINT Monitor:

1. **Content Classification:** Test the ML models on high-risk vs normal content
2. **Network Analysis:** Use relationships to build and analyze trafficking networks
3. **Dashboard Features:** Display account and post data in the UI
4. **Risk Assessment:** Evaluate the risk scoring algorithms
5. **API Endpoints:** Test the `/api/ml/classify/` endpoint with real-like data

## Data Distribution

- **Suspicious Accounts:** 34% (34/100) - accounts flagged for potential drug-related activity
- **High-Risk Posts:** 30.5% (122/400) - posts containing coded language or drug references
- **Relationships:** 800 connections to simulate a trafficking network for graph analysis

## Security Considerations

- All data is synthetic and does not contain real personal information
- Email addresses and usernames are randomly generated
- Content is flagged for testing purposes and does not represent real drug activity
- Designed for internal testing only

## Integration with ML Analyzer

The generated posts can be analyzed using the ML analyzer system:
- High-risk posts will score higher on the content classification system
- Provides test data for the text classification models
- Can be used to validate the multimodal fusion model (when images are added)

This dummy dataset provides a comprehensive foundation for testing the Narcotraffic OSINT Monitor's capabilities in detecting and analyzing potential drug trafficking activity across multiple data sources and analysis dimensions.