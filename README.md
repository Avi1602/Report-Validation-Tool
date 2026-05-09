# 🛡️ Report Validation Tool — Automated QA System

<div align="center">

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)
![MCP](https://img.shields.io/badge/MCP_Server-000000?style=for-the-badge&logo=openai&logoColor=white)
![Azure](https://img.shields.io/badge/Azure-0078D4?style=for-the-badge&logo=microsoftazure&logoColor=white)

An automated report validation system using Python and Playwright, featuring modular architecture for daily sanity checks, snapshot comparison, and variance-based email alerting.

</div>

---

## ✨ Features

- **Daily Sanity Checks** — Automated validation of 50+ reports with snapshot comparison
- **Variance-Based Alerting** — Email notifications triggered by data discrepancies
- **Modular Architecture** — Separate modules for config parsing, data extraction, variance calculation, and notifications
- **MCP Server Integration** — Enhanced validation capabilities through MCP protocol
- **Configurable Pipelines** — XML-based configuration for flexible report targeting
- **70% QA Reduction** — Dramatically reduced manual validation effort

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│              Report Validation Tool               │
├─────────────┬──────────────┬────────────────────┤
│   Config    │    Data      │   Notification     │
│   Parser    │  Extractor   │     Module         │
│  (XML)      │ (Playwright) │   (Email/Teams)    │
├─────────────┴──────────────┴────────────────────┤
│              Variance Calculator                  │
├──────────────────────────────────────────────────┤
│           Snapshot Comparison Engine               │
├──────────────────────────────────────────────────┤
│              MCP Server Layer                      │
└──────────────────────────────────────────────────┘
```

## 🛠️ Tech Stack

| Component | Technology |
|:---:|:---|
| **Language** | Python 3.8+ |
| **Browser Automation** | Playwright (Microsoft Edge) |
| **Configuration** | XML-based config parsing |
| **Notifications** | Email alerting system |
| **Integration** | MCP Server protocol |
| **Platform** | Azure / SharePoint |

## 📋 Modules

### Config Parser
- XML-based configuration for report targeting
- Flexible field mapping and validation rules
- Environment-specific settings support

### Data Extractor
- Playwright-based browser automation
- SharePoint and Power BI report scraping
- Multi-report batch processing

### Variance Calculator
- Statistical variance detection
- Threshold-based alerting rules
- Historical trend comparison

### Notification Module
- Email-based alerting
- Variance summary reports
- Stakeholder communication

## 📊 Impact

| Metric | Result |
|:---:|:---:|
| Reports Processed | **50+ daily** |
| Manual QA Reduction | **70%** |
| Detection Accuracy | **High precision** |

## 🚀 Getting Started

```bash
# Clone the repository
git clone https://github.com/Avi1602/Report-Validation-Tool.git

# Install dependencies
cd Report-Validation-Tool
pip install -r requirements.txt

# Install Playwright browsers
python -m playwright install msedge

# Run validation
python main.py
```

---

<div align="center">
  <strong>Built with ❤️ by <a href="https://github.com/Avi1602">Abhishek Gupta</a></strong>
</div>
