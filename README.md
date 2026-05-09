# 🛡️ Report Validation Tool — Automated QA System

<div align="center">

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)
![Selenium](https://img.shields.io/badge/Selenium-43B02A?style=for-the-badge&logo=selenium&logoColor=white)
![MCP](https://img.shields.io/badge/MCP_Server-000000?style=for-the-badge&logo=openai&logoColor=white)
![Azure](https://img.shields.io/badge/Azure-0078D4?style=for-the-badge&logo=microsoftazure&logoColor=white)

Automated report validation system with modular pipeline architecture — daily sanity checks, snapshot comparison, slicer auditing, and variance-based alerting.

</div>

---

## 🧩 Components

### 🛡️ Report Validator (`src/validator.py`)
Core validation engine using Playwright:
- Browser automation with Edge SSO profile
- Automated data extraction from Power BI reports
- Snapshot capture and visual comparison
- Statistical variance calculation with configurable thresholds
- Email alerting via Outlook COM integration

### 🔍 Slicer Audit Tool (`slicer-audit/`)
Selenium-based slicer validation:
- XML-configurable report targeting
- Automated slicer detection and interaction testing
- Screenshot capture for visual regression
- SharePoint integration for config and output storage
- Batch processing with report index filtering

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│               Report Validation Tool                         │
├──────────────┬──────────────────┬───────────────────────────┤
│  Config      │   Data           │  Notification             │
│  Parser      │   Extractor      │  Module                   │
│  (XML)       │  (Playwright)    │  (Email/Teams)            │
├──────────────┴──────────────────┴───────────────────────────┤
│              Variance Calculator                             │
├──────────────────────────────────────────────────────────────┤
│           Slicer Audit Engine (Selenium)                      │
├──────────────────────────────────────────────────────────────┤
│           Snapshot Comparison Engine                          │
└──────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt
python -m playwright install msedge

# Run report validation
python src/validator.py

# Run slicer audit
cd slicer-audit/
cp config.example.xml config.xml   # Edit with your settings
python slicer_audit.py --config config.xml
```

## 📊 Impact

| Metric | Result |
|:---:|:---:|
| Reports Processed | **50+ daily** |
| Manual QA Reduction | **70%** |
| Slicer Coverage | **10+ reports** |
| Detection Accuracy | **High precision** |

---

<div align="center">
  <strong>Built with ❤️ by <a href="https://github.com/Avi1602">Abhishek Gupta</a></strong>
</div>
