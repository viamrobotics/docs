---
linkTitle: "Billing"
title: "Billing and payment"
weight: 50
layout: "docs"
type: "docs"
description: "View usage, manage payment methods, download invoices, and set billing alerts for your organization."
capabilities: ["billing"]
diataxis: explanation
aliases:
  - /fleet/billing/
  - /billing/
  - /manage/reference/billing/
  - /reference/account/billing/
---

The billing page shows your organization's current usage, payment method, and invoice history.
You must be an organization owner to access it.

To open the billing page, click the organization name in the top navigation bar and select **Payment & Billing**.
The page has two tabs: **Overview**, which holds every section on this page except data usage, and [**Data usage**](#check-data-usage).

## Understand your usage

The billing page displays three sections about your current and upcoming charges:

**Monthly usage**, headed with the month's name (for example, **December usage**): your total charges so far for the current billing period, after [monthly credits](#monthly-credits).
The section splits them into **Base fee**, **Usage**, and **Total** lines; the base fee is $0 unless your organization is on a [paid plan](#paid-plans).
When a credit lowers your charges, the amount before credits appears struck through next to it, and a line below says how much credit was applied.
If your organization is on a [paid plan](#paid-plans), a **Starter**, **Pro**, or **Max** label next to this heading shows which plan it's on, with a **Change plan** button.
Organizations on other plans don't see a label.

**Next invoice**: the date of your next invoice.
Viam charges your payment method automatically on the first day of every month.

**Monthly usage breakdown**: an itemized list of charges by resource type.
Each line shows the resource, the quantity used, and the cost.
Resource types include:

| Category      | Resources                                                                                                                                                                                                                                     |
| ------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Storage       | Image and video data, tabular/JSON data, recent data, pipeline sink data, packages, config history, logs, ML training logs                                                                                                                    |
| Compute       | Vision training compute, policy training compute, ML inference compute, tabular data query compute, recent data compute, pipeline sink compute, simulation compute, [AI assistant](/hardware/ai-assistant/#choose-a-model-and-track-ai-usage) |
| Data transfer | Cloud data upload, cloud data egress, binary data egress, tabular data egress                                                                                                                                                                 |
| Other         | Remote control sessions, per-machine charges, trigger notifications                                                                                                                                                                           |

Training compute is split by the kind of training job.
[Built-in training](/train/overview/), which trains classification and object detection models, shows as **Vision training compute**.
[Custom training scripts](/train/custom-training-scripts/) show as **Policy training compute**.
**ML inference compute** is time spent running ML models in the Viam cloud, and **Tabular data query compute** is billed by the gigabytes of data your tabular data queries process.
A **Standard compute** line appears only on bills that include usage recorded before these categories replaced it.

Usage can take up to 30 minutes to appear in the breakdown.

For pricing details, see [Viam pricing](https://www.viam.com/pricing).

## Paid plans

Starter, Pro, and Max are paid plans.
Each has a monthly base fee and includes a larger [monthly credit](#monthly-credits) for usage than an organization gets without a plan.
The credit applies to any mix of usage, such as data, training, and simulation.
Usage beyond the credit is billed at Viam's standard rates and charged to your payment method on file.
For each plan's base fee and included usage, see [Starter, Pro, and Max pricing plans](https://www.viam.com/packages/robot-policy-training).

To start a paid plan, create a new organization on the [plans page](https://app.viam.com/plans): name the organization, pick a plan, and add a credit card.
The organization joins the plan once your card is saved, and nothing is charged that day.
The option to create an organization in the Viam app's navigation menu doesn't offer paid plans.

### Prorated first month

The month you join a plan is prorated by the days left in it, counting the day you join, so you pay part of the base fee and get part of the plan's credit:

- **Base fee**: the plan's base fee × days left / days in the month.
- **Included usage**: the plan's credit × days left / days in the month, but never less than the recurring credit of an organization without a plan.

For example, joining Starter ($20 base fee, $27 credit) on December 10 leaves 22 of 31 days: a base fee of $20 × 22 / 31 = $14.19 and a credit of $27 × 22 / 31 = $19.16 for December.
The **Add a payment method** dialog shows both amounts, and the date of your first invoice, before you enter your card.

Your first invoice, on the first day of the next month, covers the prorated base fee and any usage that month beyond the prorated credit.
After that, the full base fee and your usage beyond the full credit are billed on the first day of each month.

### Change or cancel a plan

1. On the billing page, click **Change plan** next to your plan's label.
1. Click **Switch to** the plan you want, or click **Switch to the free plan** to stop paying a base fee.
1. Review the summary and confirm.

The change takes effect at 00:00 UTC on the first day of the next month, so each month is billed at one plan.
Until then, your organization stays on its current plan with its credit, and a paid plan's card stays required.
Nothing is refunded.
The monthly usage section shows the scheduled change, for example, **Changes to Pro on Jan 1**.
To keep your current plan, click **Cancel** next to it.

## Check data usage

The **Data usage** tab shows how much data the machines in your organization have synced to Viam in the last 48 hours:

- **Binary Upload - 48hr** and **Tabular Upload - 48hr**: the total binary and tabular data uploaded, in MB.
- **Binary data sync - 48 hours** and **Tabular data sync - 48 hours**: hourly charts of the same uploads.

The statistics update every hour.

## Manage your payment method

The billing page shows the payment method on file: the last four digits and expiration date for a credit card, or the account type and last four digits for a US bank account.

### Add a payment method

1. On the billing page, under **Payment method**, click **Add payment method**.
1. Enter your credit card details or US bank account information.
1. Submit the form.

### Replace a payment method

To replace the payment method on file, remove the existing one and add a new one:

1. Under **Payment method**, click **Remove payment method**.
1. Confirm the removal in the dialog.
1. Click **Add payment method** and enter the new payment details.

Add the new payment method immediately after removing the old one.
Organizations without a valid payment method may experience service limitations.

## Apply a promo code

A promo code adds a one-time credit to your organization's balance.
You can apply each promo code to an organization once.
Codes are not case-sensitive.

1. On the billing page, under **Payment method**, enter the code in the **Promo code** field.
1. Click **Apply**.

A confirmation shows the amount of credit added.
If the code was already applied to this organization, has expired, or does not exist, an error appears under the field instead.

Viam takes the one-time credit off each monthly invoice until the balance runs out.
The credit applies after any recurring credit and before sales tax.
If the credit covers the whole invoice, no payment is due for it.
While you have a balance, the monthly usage section shows how much one-time credit applies this month and how much remains, and invoice PDFs list it as a **One-time credit** line.

## View and download invoices

The **Invoices** section lists all invoices for your organization.
Each invoice shows:

| Column    | Description                                                            |
| --------- | ---------------------------------------------------------------------- |
| Date      | The billing period end date                                            |
| Amount    | The total charge for that period                                       |
| Status    | **Paid**, **Overdue**, **Free** (no charge), or **Payment Processing** |
| Paid date | When payment was received                                              |
| Download  | Link to download the invoice as a PDF                                  |

Invoices are generated monthly or annually depending on your billing configuration.

To download an invoice, click **Download (PDF)** next to the billing period you need.

### Overdue invoices

If your organization has an overdue balance, a banner appears at the top of the billing page.
Contact [billing@viam.com](mailto:billing@viam.com) to resolve overdue payments.

## Set billing alerts

You can receive an email notification when your monthly spend exceeds a threshold you set:

1. Scroll to the bottom of the billing page.
1. Click **Set amount**.
1. Enter a monthly threshold in dollars.

When your usage for the current month, after any one-time credit from a [promo code](#apply-a-promo-code), exceeds this amount, you receive an email notification.

## Monthly credits

Your organization can have two kinds of credit, and Viam applies them to each monthly invoice in this order, before sales tax:

1. **Recurring credit**: an amount taken off your usage charges every month.
   The amount depends on your organization's plan: a [paid plan](#paid-plans) includes a larger recurring credit than an organization without one, prorated in the month you join.
   Unused recurring credit doesn't carry over to the next month.
   The recurring credit applies to usage, not to a paid plan's base fee.
1. **One-time credit**: a balance from a [promo code](#apply-a-promo-code), used up across invoices until it runs out.
   Unlike the recurring credit, it covers a paid plan's base fee as well as usage.

The monthly usage section shows how much recurring credit applies this month.

If your organization has a recurring credit and no payment method on file, a banner at the top of the billing page shows how much usage the credit covers.
Usage within the credit doesn't require a payment method, but usage beyond it does.

## Help

For questions about your bill, email [billing@viam.com](mailto:billing@viam.com).
Expect a response within 1 to 3 business days.

## Programmatic access

You can retrieve billing information programmatically using the [billing client API](/reference/apis/billing-client/).
