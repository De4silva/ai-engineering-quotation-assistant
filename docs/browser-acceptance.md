# Automated browser acceptance

The CI browser suite launches real headless Chromium against the application's actual HTML/JavaScript and FastAPI routes, backed by disposable PostgreSQL. It uses signed synthetic sessions verified by the production JWT validator. Only provider responses and the repository location are replaced by the isolated fixture; there is no production authentication bypass.

Covered flow: engineering request, administration discount, exact totals, dirty-document submission block, saved Hebrew revision, draft PDF download, read-only LangChain tool orchestration/source display, engineering approval, final PDF download, repeated Drive export with one audit event, desktop/mobile rendering, invalidation of final-document actions after a new draft, and missing-discount submission rejection.

The fixture requires CI_BROWSER_DISPOSABLE=1 and an exact loopback quotation_test database/user. It binds only 127.0.0.1:8095, accepts only explicitly synthetic test credentials, and is not packaged as a production entry point. No real Google/Supabase login or upload occurs. The LangChain model and retrieval source are scripted test fixtures, not a new semantic-quality measurement.

CI retains synthetic PDF downloads, screenshots and a result JSON in a GitHub Actions artifact for 14 days. A failure captures the rendered page and server log for diagnosis. These are generated verification outputs; source, reproducible scripts and required submission documents remain in GitHub.

Full browser execution passed in CI run 50583571366 after it exposed and helped fix a mobile grid overflow. The retained result records real Chromium UI, disposable PostgreSQL, exact 3726.44 totals, one export and simulated providers. Desktop/mobile screenshots were inspected. Price cells are kept unbroken and the wide table scrolls within its container on a narrow screen. Later changes must keep the same browser step green; screenshots alone do not establish provider integration or independent semantic accuracy. The final owner session can focus on account authorization and a brief real-data-free smoke rather than repeating every automated case.

References: https://playwright.dev/python/docs/downloads and https://playwright.dev/python/docs/browsers.
