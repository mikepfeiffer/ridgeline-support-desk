# Lesson 16: Extract data from an invoice in the Foundry portal

There is no code in this lesson. Lesson 18 does the same thing from Python.

1. In the Foundry portal, open **Content Understanding**. If this is the first
   time, complete the setup so the default model deployments are configured.
2. Choose the **prebuilt-invoice** analyzer.
3. Upload `sample-data/invoice.pdf`, a supplier invoice sent to Ridgeline Outfitters.
4. Review the extracted fields. You should find:

   | Field | Value on the invoice |
   |---|---|
   | Vendor | Summit Thread Supply Co. |
   | Customer | Ridgeline Outfitters |
   | Invoice number | INV-20418 |
   | Invoice date | October 12, 2026 |
   | Due date | November 11, 2026 |
   | Subtotal | $1,220.00 |
   | Tax | $97.60 |
   | Total | $1,317.60 |
   | Line items | 3 |

5. Click a field to see where it was found on the page, and check its confidence score.
6. Optional: copy the analyzer and add a field named `ExpenseCategory` that uses
   the **classify** method with the values `Materials`, `Shipping`, and `Services`.
