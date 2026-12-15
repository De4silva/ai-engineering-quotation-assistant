# Managed quotation workflow acceptance

## Observed cloud browser results

The student signed in separately as engineering and administration. The backend accepted Supabase-issued tokens and returned the expected signed roles. Neither password was read or recorded by the agent.

A synthetic request named `DEMO — Cloud acceptance 001` was created with Fictional Customer 1:

| Service | Quantity | Base unit price | Initial discount | Initial net |
| --- | --- | --- | --- | --- |
| SCF001 | 2 plans | 1000 | 3% | 1940.00 |
| SAF001 | 1 plan | 800 | 8% | 736.00 |
| CON001 | 1.5 hours | 400 | 13% | 522.00 |

Initial subtotal 3198.00, VAT 575.64, total 3773.64 ILS matched the expected Decimal policy.

Administration changed the scaffolding discount to 5%, supplied an explicit synthetic reason, and left saving to the customer profile unchecked. The system created revision 2 with line totals 1900.00, 736.00 and 522.00; subtotal 3158.00, VAT 568.44, total 3726.44 ILS. Administration submitted this revision, the engineer opened and approved it, and administration read back Approved revision 2.

Expanding Activity history showed created (revision 1), discount_changed (revision 2 with reason), submitted and approved. The history was collapsed, not missing. There was no PDF export or customer delivery.

## UX correction

Refresh list previously refreshed only the list while leaving the selected detail panel stale. The refresh handler now rereads the selected quotation after updating the list. This small correction requires live acceptance after the updated script is loaded; the above provider/browser workflow ran against the original handler, selecting the quotation explicitly after refresh.

## Authentication configuration recovery

The initial sign-in failure was an invalid API key, not evidence of an incorrect user password. After the student corrected the Codespaces secret, the secret-change reload was applied, a fresh terminal received the new environment, and a read-only Auth settings check returned HTTP 200. The old Uvicorn process was restarted to inherit the new environment. Key/password/token values were not printed or committed.

## Remaining evidence

Negative authorization, missing discounts, concurrency, revisions and historical pricing have automated CI evidence, but their full managed-browser matrix is not yet executed. RAG, agent/structured output, Hebrew PDF, Drive export and deployment remain incomplete. This document records one successful real-provider workflow, not completion of the course project.
