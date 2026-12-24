"""Real Chromium UI acceptance against the local disposable CI fixture only."""
import json
import os
from pathlib import Path
import re
from playwright.sync_api import sync_playwright, expect
from pypdf import PdfReader

BASE = "http://127.0.0.1:8095"


def main():
    if os.getenv("CI_BROWSER_DISPOSABLE") != "1":
        raise SystemExit("Explicit disposable browser fixture opt-in required")
    out = Path("generated/browser-acceptance")
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        context = browser.new_context(viewport={"width": 1365, "height": 1000}, accept_downloads=True)
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        def login(role):
            if page.get_by_role("button", name="Sign out", exact=True).is_visible():
                page.get_by_role("button", name="Sign out", exact=True).click()
            page.get_by_label("Email", exact=True).fill(role + "@example.com")
            page.get_by_label("Password", exact=True).fill("synthetic-browser-only")
            page.get_by_role("button", name="Sign in", exact=True).click()
            expect(page.locator("#identity")).to_contain_text("Workspace role: " + role)
        def select_quote(name):
            page.locator("#quotes").get_by_role("button", name=re.compile(re.escape(name))).click()
            expect(page.locator("#detail h2")).to_have_text(name)
        try:
            page.goto(BASE)
            login("engineer")
            page.locator("#project").fill("Synthetic browser acceptance")
            page.locator("#location").fill("Cloud CI demo")
            for code, quantity in (("SCF-001", "2"), ("SAF-001", "1"), ("CON-001", "1.5")):
                row = page.locator(".service").filter(has=page.locator("#service-" + code))
                row.get_by_role("checkbox").check()
                row.get_by_role("spinbutton").fill(quantity)
            page.get_by_role("button", name="Create draft for administration", exact=True).click()
            expect(page.locator("#notice")).to_have_text("Draft created.")
            expect(page.locator("#detail .badge")).to_contain_text("revision 1")
            login("administration")
            select_quote("Synthetic browser acceptance")
            page.get_by_label("Service group", exact=True).select_option("scaffolding")
            page.get_by_label("Discount percentage", exact=True).fill("5")
            page.get_by_label("Discount reason", exact=True).fill("Synthetic browser-only pricing decision")
            page.get_by_role("button", name="Apply discount", exact=True).click()
            expect(page.locator("#detail .badge")).to_contain_text("revision 2")
            expect(page.locator("#detail")).to_contain_text("Total: 3726.44 ILS")
            page.get_by_label("Terms and clarifications", exact=True).fill("תנאים לדוגמה בלבד. אין התחייבות לעבודות נוספות.")
            page.get_by_role("button", name="Submit for engineering review", exact=True).click()
            expect(page.locator("#notice")).to_contain_text("Save the document wording")
            expect(page.locator("#detail .badge")).to_contain_text("Draft")
            page.get_by_label("Reason for document revision", exact=True).fill("Reviewed synthetic Hebrew wording")
            page.get_by_role("button", name="Save document as new revision", exact=True).click()
            expect(page.locator("#detail .badge")).to_contain_text("revision 3")
            page.get_by_role("button", name="Prepare draft PDF", exact=True).click()
            with page.expect_download() as draft_download:
                page.get_by_role("link", name="Open draft PDF", exact=True).click()
            draft_download.value.save_as(out / "draft.pdf")
            assert "-DRAFT.pdf" in draft_download.value.suggested_filename
            page.get_by_label("Question about this quotation", exact=True).fill("What is included?")
            page.get_by_role("button", name="Ask assistant", exact=True).click()
            expect(page.get_by_text("The service includes one engineering plan.", exact=True)).to_be_visible()
            expect(page.locator("#detail")).to_contain_text("Source: Synthetic scope · v1 · Included")
            expect(page.locator("#detail")).to_contain_text("total 3726.44 ILS")
            def undefined_commercial_term(route):
                response = route.fetch()
                body = response.json()
                body.update(status="insufficient_information", evidence=[],
                    missing_information=["not_in_sources", "customer_decision_required"])
                route.fulfill(response=response, json=body)
            page.route("**/assist", undefined_commercial_term)
            page.get_by_label("Question about this quotation", exact=True).fill("What deposit percentage is required?")
            page.get_by_role("button", name="Ask assistant", exact=True).click()
            expect(page.locator("#detail")).to_contain_text("The requested information is not defined in the approved sources")
            expect(page.locator("#detail")).to_contain_text("An explicit customer or administration decision is required")
            expect(page.locator("#detail")).to_contain_text("total 3726.44 ILS")
            page.unroute("**/assist", undefined_commercial_term)
            page.get_by_role("button", name="Submit for engineering review", exact=True).click()
            expect(page.locator("#detail .badge")).to_contain_text("Pending Review")
            login("engineer")
            select_quote("Synthetic browser acceptance")
            expect(page.get_by_label("Terms and clarifications", exact=True)).to_be_disabled()
            page.get_by_role("button", name="Approve this revision", exact=True).click()
            expect(page.locator("#detail .badge")).to_contain_text("Approved")
            login("administration")
            select_quote("Synthetic browser acceptance")
            page.get_by_role("button", name="Prepare approved PDF", exact=True).click()
            with page.expect_download() as final_download:
                page.get_by_role("link", name="Open approved PDF", exact=True).click()
            final_download.value.save_as(out / "approved.pdf")
            assert "DRAFT" not in final_download.value.suggested_filename
            text = "\n".join(p.extract_text() for p in PdfReader(out / "approved.pdf").pages)
            assert all(value in text for value in ("3158.00", "568.44", "3726.44"))
            page.get_by_role("button", name="Export approved PDF to Drive", exact=True).click()
            expect(page.get_by_role("link", name="Open exported Drive PDF", exact=True)).to_have_attribute("href",
                "https://drive.google.com/file/d/browser_fixture_file_123456/view")
            page.get_by_role("button", name="Export approved PDF to Drive", exact=True).click()
            expect(page.get_by_role("link", name="Open existing Drive PDF", exact=True)).to_be_visible()
            page.get_by_role("button", name="Refresh list", exact=True).click()
            expect(page.locator("#detail .badge")).to_contain_text("Approved")
            page.get_by_text("Activity history", exact=True).click()
            expect(page.locator("#detail details li").filter(has_text="exported_to_drive")).to_have_count(1)
            page.screenshot(path=out / "approved-desktop.png", full_page=True)
            page.set_viewport_size({"width": 390, "height": 844})
            page.screenshot(path=out / "approved-mobile.png", full_page=True)
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "Mobile layout overflows horizontally"
            page.on("dialog", lambda dialog: dialog.accept("Synthetic browser revision"))
            page.get_by_role("button", name="Create new draft revision", exact=True).click()
            expect(page.locator("#detail .badge")).to_contain_text("Draft")
            expect(page.get_by_role("button", name="Prepare approved PDF", exact=True)).to_have_count(0)
            expect(page.get_by_role("button", name="Export approved PDF to Drive", exact=True)).to_have_count(0)
            login("engineer")
            page.locator("#customer").select_option("DEMO-005")
            page.locator("#project").fill("Synthetic missing-discount case")
            page.locator("#location").fill("Cloud CI")
            page.locator("#service-SAF-001").check()
            page.get_by_role("button", name="Create draft for administration", exact=True).click()
            expect(page.locator("#detail")).to_contain_text("Complete discounts for: safety")
            login("administration")
            select_quote("Synthetic missing-discount case")
            page.get_by_role("button", name="Submit for engineering review", exact=True).click()
            expect(page.locator("#notice")).to_contain_text(re.compile("discount", re.I))
            expect(page.locator("#detail .badge")).to_contain_text("Draft")
            # Recovery feedback: JSON database failures and non-JSON proxy errors
            # must remain readable without exposing diagnostics or losing the UI.
            quotes_url = BASE + "/api/quotes"
            def database_down(route):
                route.fulfill(status=503, json={"detail": "Database is temporarily unavailable. Please try again later."})
            page.route(quotes_url, database_down)
            page.get_by_role("button", name="Refresh list", exact=True).click()
            expect(page.locator("#notice")).to_contain_text("Database is temporarily unavailable")
            expect(page.locator("#workspace")).to_be_visible()
            page.unroute(quotes_url, database_down)
            def proxy_down(route):
                route.fulfill(status=502, content_type="text/html", body="<html>private-proxy-diagnostics</html>")
            page.route(quotes_url, proxy_down)
            page.get_by_role("button", name="Refresh list", exact=True).click()
            expect(page.locator("#notice")).to_have_text("Service is temporarily unavailable. Please try again later.")
            page.unroute(quotes_url, proxy_down)
            # The PDF download error path uses the same safe response reader.
            def pdf_proxy_down(route):
                route.fulfill(status=503, content_type="text/plain", body="private-pdf-diagnostics")
            page.route("**/document.pdf?*", pdf_proxy_down)
            page.get_by_role("button", name="Prepare draft PDF", exact=True).click()
            expect(page.locator("#detail")).to_contain_text("Service is temporarily unavailable. Please try again later.")
            expect(page.locator("#detail")).not_to_contain_text("private-pdf-diagnostics")
            page.unroute("**/document.pdf?*", pdf_proxy_down)
            page.get_by_role("button", name="Refresh list", exact=True).click()
            expect(page.locator("#notice")).to_have_text("Quotations refreshed.")
            def session_expired(route):
                route.fulfill(status=401, content_type="text/plain", body="private-auth-diagnostics")
            page.route(quotes_url, session_expired)
            page.get_by_role("button", name="Refresh list", exact=True).click()
            expect(page.locator("#signin")).to_be_visible()
            expect(page.locator("#notice")).to_have_text("Session expired. Please sign in again.")
            page.unroute(quotes_url, session_expired)
            assert not errors, errors
            (out / "result.json").write_text(json.dumps({"status": "passed", "browser": "Chromium",
                "real_ui": True, "database": "disposable PostgreSQL", "providers": "simulated",
                "desktop_and_mobile": True, "approved_total": "3726.44", "export_count": 1,
                "real_google_upload": False, "safe_database_and_proxy_errors": True,
                "non_json_expired_session": True}, indent=2))
        except Exception:
            page.screenshot(path=out / "failure.png", full_page=True)
            (out / "failure.txt").write_text(page.locator("body").inner_text())
            raise
        finally:
            context.close()
            browser.close()



if __name__ == "__main__":
    main()
