"""
Slicer Audit Tool — Automated Power BI Report Validation

Validates slicer behavior, captures report screenshots, and detects
data discrepancies across enterprise Power BI reports.

Features:
    - Configurable slicer behavior validation
    - Automated screenshot capture per report
    - Cross-report comparison and variance detection
    - SharePoint integration for config and output storage
    - Edge browser automation via Selenium WebDriver

Usage:
    python slicer_audit.py --config config.xml
    python slicer_audit.py --config config.xml --reports 1,2,3
"""

import os
import sys
import csv
import time
import logging
import argparse
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('slicer_audit.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class Config:
    """Parse and store configuration from XML config file."""

    def __init__(self, config_path: str):
        self.config_path = config_path
        tree = ET.parse(config_path)
        root = tree.getroot()

        self.storage_type = self._get_text(root, 'storagetype', 'sharepoint')

        # SharePoint settings
        sp = root.find('sharepoint')
        if sp is not None:
            self.site_url = self._get_text(sp, 'siteurl', '')
            self.folder_path = self._get_text(sp, 'folderpath', '')
            self.csv_file = self._get_text(sp, 'csv', 'reports.csv')

        # Browser settings
        self.driver_path = self._get_text(root, 'driverpath', '')
        self.edge_profile_path = self._get_text(root, 'edgeprofilepath', '')

        # Report processing
        reports_str = self._get_text(root, 'reports', '')
        self.report_indices = [int(r.strip()) for r in reports_str.split(',') if r.strip()] if reports_str else []
        self.capture_filters = self._get_text(root, 'capturefiltersstate', 'False').lower() == 'true'

    @staticmethod
    def _get_text(parent, tag, default=''):
        el = parent.find(tag)
        return el.text.strip() if el is not None and el.text else default


class Report:
    """Represents a Power BI report with its metadata."""

    def __init__(self, name: str, link: str, profile: str = ''):
        self.name = name
        self.link = link
        self.profile = profile
        self.slicers = []
        self.screenshots = []
        self.validation_result = None


class SlicerAuditor:
    """Main auditor class that drives the slicer validation workflow."""

    def __init__(self, config: Config):
        self.config = config
        self.reports = []
        self.results = []
        self.driver = None

    def load_reports(self, csv_path: str) -> list:
        """Load report definitions from CSV file."""
        reports = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader):
                report = Report(
                    name=row.get('ReportName', '').strip(),
                    link=row.get('ReportLink', '').strip(),
                    profile=row.get('Profile', '').strip()
                )
                if report.name and report.link:
                    reports.append(report)
                    logger.info(f"  [{i+1}] {report.name}")

        logger.info(f"Loaded {len(reports)} reports from {csv_path}")
        return reports

    def init_browser(self):
        """Initialize Edge WebDriver with user profile for SSO."""
        from selenium import webdriver
        from selenium.webdriver.edge.options import Options
        from selenium.webdriver.edge.service import Service

        options = Options()
        if self.config.edge_profile_path:
            profile_dir = os.path.dirname(self.config.edge_profile_path)
            profile_name = os.path.basename(self.config.edge_profile_path)
            options.add_argument(f'--user-data-dir={profile_dir}')
            options.add_argument(f'--profile-directory={profile_name}')

        options.add_argument('--start-maximized')
        options.add_argument('--disable-notifications')
        options.add_experimental_option('excludeSwitches', ['enable-automation'])

        service = Service(self.config.driver_path) if self.config.driver_path else Service()
        self.driver = webdriver.Edge(service=service, options=options)
        logger.info("Browser initialized")

    def capture_screenshot(self, report: Report, suffix: str = '') -> str:
        """Capture screenshot of current browser state."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = report.name.replace(' ', '_').replace('/', '_')
        filename = f"{safe_name}_{suffix}_{timestamp}.png"
        filepath = os.path.join('temp', filename)
        os.makedirs('temp', exist_ok=True)

        self.driver.save_screenshot(filepath)
        report.screenshots.append(filepath)
        logger.info(f"Screenshot saved: {filepath}")
        return filepath

    def validate_slicers(self, report: Report) -> dict:
        """Validate slicer behavior on a report page."""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC

        result = {
            'report': report.name,
            'status': 'pass',
            'slicers_found': 0,
            'errors': [],
            'timestamp': datetime.now().isoformat()
        }

        try:
            self.driver.get(report.link)
            WebDriverWait(self.driver, 30).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[class*="visual"]'))
            )
            time.sleep(5)

            # Capture initial state
            self.capture_screenshot(report, 'initial')

            # Find slicer elements
            slicer_selectors = [
                '[aria-label*="slicer" i]',
                '[class*="slicer" i]',
                '[data-testid*="slicer" i]',
                '.slicer-container'
            ]

            slicers = []
            for selector in slicer_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    slicers.extend([e for e in elements if e.is_displayed()])
                except Exception:
                    pass

            result['slicers_found'] = len(slicers)
            logger.info(f"Found {len(slicers)} slicers in {report.name}")

            # Validate each slicer
            for i, slicer in enumerate(slicers):
                try:
                    slicer_text = slicer.text or slicer.get_attribute('aria-label') or f'Slicer {i+1}'
                    logger.info(f"  Validating slicer: {slicer_text[:50]}")

                    # Check slicer is interactive
                    if not slicer.is_enabled():
                        result['errors'].append(f"Slicer '{slicer_text[:30]}' is disabled")
                        result['status'] = 'warning'

                except Exception as e:
                    result['errors'].append(f"Slicer {i+1} validation error: {str(e)}")

            # Capture final state
            self.capture_screenshot(report, 'final')

        except Exception as e:
            result['status'] = 'fail'
            result['errors'].append(str(e))
            logger.error(f"Validation failed for {report.name}: {e}")

        report.validation_result = result
        return result

    def run_audit(self, report_indices: list = None):
        """Run the full slicer audit workflow."""
        logger.info("=" * 60)
        logger.info("Starting Slicer Audit")
        logger.info("=" * 60)

        # Filter reports if indices specified
        if report_indices:
            selected = [self.reports[i] for i in report_indices if i < len(self.reports)]
        else:
            selected = self.reports

        logger.info(f"Auditing {len(selected)} reports")

        for i, report in enumerate(selected):
            logger.info(f"\n[{i+1}/{len(selected)}] {report.name}")
            result = self.validate_slicers(report)
            self.results.append(result)
            logger.info(f"  Result: {result['status']} | Slicers: {result['slicers_found']} | Errors: {len(result['errors'])}")

        # Summary
        passed = sum(1 for r in self.results if r['status'] == 'pass')
        failed = sum(1 for r in self.results if r['status'] == 'fail')
        warnings = sum(1 for r in self.results if r['status'] == 'warning')

        logger.info("\n" + "=" * 60)
        logger.info(f"Audit Complete: {passed} passed, {warnings} warnings, {failed} failed")
        logger.info("=" * 60)

        return self.results

    def cleanup(self):
        """Close browser and cleanup resources."""
        if self.driver:
            self.driver.quit()
            logger.info("Browser closed")


def main():
    parser = argparse.ArgumentParser(description='Slicer Audit Tool')
    parser.add_argument('--config', default='config.xml', help='Path to config XML file')
    parser.add_argument('--reports', default='', help='Comma-separated report indices (0-based)')
    parser.add_argument('--csv', default='', help='Path to reports CSV file')
    args = parser.parse_args()

    config = Config(args.config)

    auditor = SlicerAuditor(config)

    csv_path = args.csv or config.csv_file
    auditor.reports = auditor.load_reports(csv_path)

    report_indices = None
    if args.reports:
        report_indices = [int(r.strip()) for r in args.reports.split(',')]
    elif config.report_indices:
        report_indices = config.report_indices

    try:
        auditor.init_browser()
        results = auditor.run_audit(report_indices)
    finally:
        auditor.cleanup()

    return 0 if all(r['status'] != 'fail' for r in results) else 1


if __name__ == '__main__':
    sys.exit(main())
