"""
utils/allure_helper.py
Helper module for attaching rich diagnostic data, screenshots, logs, 
device summary matrices, and PDF reports to Allure test rows.
"""
import os
import allure
from allure_commons.types import AttachmentType


class AllureHelper:
    @staticmethod
    def attach_text(name: str, text_content: str):
        """Attach plain text (logs, tracebacks, configuration summaries)."""
        if text_content:
            try:
                allure.attach(
                    str(text_content),
                    name=name,
                    attachment_type=AttachmentType.TEXT
                )
            except Exception as e:
                print(f"[WARNING] Allure attach_text failed: {e}")

    @staticmethod
    def attach_markdown(name: str, markdown_content: str):
        """Attach a formatted Markdown table or report."""
        if markdown_content:
            try:
                att_type = getattr(AttachmentType, "MARKDOWN", AttachmentType.TEXT)
                allure.attach(
                    str(markdown_content),
                    name=name,
                    attachment_type=att_type
                )
            except Exception as e:
                print(f"[WARNING] Allure attach_markdown failed: {e}")

    @staticmethod
    def attach_html(name: str, html_content: str):
        """Attach raw HTML content."""
        if html_content:
            try:
                allure.attach(
                    str(html_content),
                    name=name,
                    attachment_type=AttachmentType.HTML
                )
            except Exception as e:
                print(f"[WARNING] Allure attach_html failed: {e}")

    @staticmethod
    def attach_screenshot(page, name: str = "Failure Screenshot"):
        """Capture Playwright full-page screenshot and attach to Allure."""
        if page:
            try:
                screenshot_bytes = page.screenshot(full_page=True)
                allure.attach(
                    screenshot_bytes,
                    name=name,
                    attachment_type=AttachmentType.PNG
                )
            except Exception as e:
                print(f"[WARNING] Failed capturing Allure screenshot: {e}")

    @staticmethod
    def attach_file(file_path: str, name: str = "Attached File"):
        """Attach a file (PDF, HTML, ZIP, TXT) to the Allure report."""
        if file_path and os.path.exists(file_path):
            ext = os.path.splitext(file_path)[1].lower()
            att_type = AttachmentType.TEXT
            if ext == ".pdf":
                att_type = AttachmentType.PDF
            elif ext in [".png", ".jpg", ".jpeg"]:
                att_type = AttachmentType.PNG
            elif ext in [".html", ".htm"]:
                att_type = AttachmentType.HTML

            try:
                allure.attach.file(
                    file_path,
                    name=name,
                    attachment_type=att_type
                )
                print(f"[INFO] Attached file '{file_path}' to Allure report.")
            except Exception as e:
                print(f"[WARNING] Failed attaching file to Allure: {e}")

    @classmethod
    def attach_device_matrix(cls, total_devices: int, passed_devices: list, failed_devices: list):
        """Attach a formatted Markdown breakdown of device connections."""
        passed_count = len(passed_devices)
        failed_count = len(failed_devices)

        md = f"""### 📱 Device Connection Breakdown Matrix

- **Total Selected Devices**: `{total_devices}`
- **Connected (Passed)**: `{passed_count}`
- **Failed Devices**: `{failed_count}`

---

#### ✅ Connected Devices ({passed_count}):
"""
        if passed_devices:
            for d in passed_devices:
                md += f"- `{d}`\n"
        else:
            md += "- *None*\n"

        md += f"\n#### ❌ Failed Devices ({failed_count}):\n"
        if failed_devices:
            for d in failed_devices:
                if isinstance(d, dict):
                    md += f"- `{d.get('name', 'Unknown')}`: {d.get('reason', 'Failed connection')}\n"
                else:
                    md += f"- `{d}`\n"
        else:
            md += "- *None*\n"

        cls.attach_markdown("Device Connection Matrix", md)
