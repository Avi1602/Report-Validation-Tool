"""
Report Validation Engine — Core validation pipeline

Modular architecture for automated report validation:
  - Config parsing (XML-based)
  - Data extraction (Playwright browser automation)
  - Variance calculation (statistical comparison)
  - Notification (email alerting)
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class ReportValidator:
    """Core report validation engine using Playwright for browser automation."""

    def __init__(self, config_path: str = 'config.xml'):
        self.config_path = config_path
        self.reports = []
        self.results = []
        self.snapshots_dir = Path('snapshots')
        self.snapshots_dir.mkdir(exist_ok=True)

    async def init_browser(self):
        """Initialize Playwright browser with Edge profile for SSO."""
        from playwright.async_api import async_playwright

        self.playwright = await async_playwright().start()
        edge_profile = os.path.join(
            os.environ.get('USERPROFILE', os.environ.get('HOME', '.')),
            'EdgePlaywright'
        )
        self.browser = await self.playwright.chromium.launch_persistent_context(
            edge_profile,
            channel='msedge',
            headless=False,
            args=['--disable-blink-features=AutomationControlled']
        )
        self.page = await self.browser.new_page()
        logger.info("Browser initialized with Edge profile")

    async def capture_snapshot(self, report_name: str, suffix: str = '') -> str:
        """Capture page screenshot for comparison."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = report_name.replace(' ', '_').replace('/', '_')
        filename = f"{safe_name}_{suffix}_{timestamp}.png"
        filepath = self.snapshots_dir / filename

        await self.page.screenshot(path=str(filepath), full_page=True)
        logger.info(f"Snapshot saved: {filepath}")
        return str(filepath)

    async def extract_data(self, report_url: str) -> dict:
        """Navigate to report and extract visible data values."""
        await self.page.goto(report_url, wait_until='networkidle', timeout=60000)
        await self.page.wait_for_timeout(10000)

        data = await self.page.evaluate('''() => {
            const values = {};
            // Extract visible text from report visuals
            const visuals = document.querySelectorAll('[class*="visual"]');
            visuals.forEach((v, i) => {
                const text = v.innerText || '';
                if (text.trim()) values[`visual_${i}`] = text.trim();
            });
            return values;
        }''')

        return data

    def calculate_variance(self, current: dict, baseline: dict) -> list:
        """Compare current data against baseline and detect variances."""
        variances = []

        for key in current:
            if key in baseline:
                try:
                    curr_val = float(current[key].replace(',', '').replace('%', ''))
                    base_val = float(baseline[key].replace(',', '').replace('%', ''))

                    if base_val != 0:
                        pct_change = abs((curr_val - base_val) / base_val) * 100
                        if pct_change > 5:  # 5% threshold
                            variances.append({
                                'field': key,
                                'current': curr_val,
                                'baseline': base_val,
                                'variance_pct': round(pct_change, 2),
                                'direction': 'up' if curr_val > base_val else 'down'
                            })
                except (ValueError, ZeroDivisionError):
                    pass

        return variances

    async def validate_report(self, report: dict) -> dict:
        """Run full validation pipeline for a single report."""
        result = {
            'name': report['name'],
            'url': report['url'],
            'status': 'pass',
            'variances': [],
            'snapshot': None,
            'timestamp': datetime.now().isoformat()
        }

        try:
            # Extract current data
            current_data = await self.extract_data(report['url'])

            # Capture snapshot
            result['snapshot'] = await self.capture_snapshot(report['name'], 'validation')

            # Load baseline if exists
            baseline_path = self.snapshots_dir / f"{report['name']}_baseline.json"
            if baseline_path.exists():
                with open(baseline_path) as f:
                    baseline = json.load(f)
                result['variances'] = self.calculate_variance(current_data, baseline)

                if result['variances']:
                    result['status'] = 'variance_detected'

            # Save current as new baseline
            with open(baseline_path, 'w') as f:
                json.dump(current_data, f, indent=2)

        except Exception as e:
            result['status'] = 'error'
            result['error'] = str(e)
            logger.error(f"Validation failed for {report['name']}: {e}")

        return result

    async def run(self, reports: list) -> list:
        """Run validation for all reports."""
        logger.info(f"Validating {len(reports)} reports...")

        await self.init_browser()

        try:
            for i, report in enumerate(reports):
                logger.info(f"[{i+1}/{len(reports)}] {report['name']}")
                result = await self.validate_report(report)
                self.results.append(result)
        finally:
            await self.browser.close()
            await self.playwright.stop()

        # Summary
        passed = sum(1 for r in self.results if r['status'] == 'pass')
        variances = sum(1 for r in self.results if r['status'] == 'variance_detected')
        errors = sum(1 for r in self.results if r['status'] == 'error')
        logger.info(f"Results: {passed} passed, {variances} variances, {errors} errors")

        return self.results


class EmailNotifier:
    """Send variance alerts via email."""

    def __init__(self, recipients: list):
        self.recipients = recipients

    def send_alert(self, results: list):
        """Send email with validation results summary."""
        variances = [r for r in results if r['status'] == 'variance_detected']
        errors = [r for r in results if r['status'] == 'error']

        if not variances and not errors:
            logger.info("No alerts to send — all reports passed")
            return

        subject = f"Report Validation Alert — {len(variances)} variances, {len(errors)} errors"
        body = self._build_html(results, variances, errors)

        try:
            import win32com.client
            outlook = win32com.client.Dispatch('Outlook.Application')
            mail = outlook.CreateItem(0)
            mail.To = ';'.join(self.recipients)
            mail.Subject = subject
            mail.HTMLBody = body
            mail.Send()
            logger.info(f"Alert sent to {len(self.recipients)} recipients")
        except Exception as e:
            logger.error(f"Email send failed: {e}")

    def _build_html(self, results, variances, errors):
        """Build HTML email body."""
        html = f"""
        <html>
        <body style="font-family: Segoe UI, sans-serif;">
        <h2>📊 Report Validation Summary</h2>
        <p>Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
        <table border="1" cellpadding="8" cellspacing="0">
        <tr style="background: #0078D4; color: white;">
            <th>Report</th><th>Status</th><th>Details</th>
        </tr>
        """
        for r in results:
            color = '#c8e6c9' if r['status'] == 'pass' else '#ffcdd2'
            details = f"{len(r.get('variances', []))} variances" if r.get('variances') else r.get('error', 'OK')
            html += f'<tr style="background: {color};"><td>{r["name"]}</td><td>{r["status"]}</td><td>{details}</td></tr>'

        html += "</table></body></html>"
        return html
