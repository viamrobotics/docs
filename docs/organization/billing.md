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

**Monthly usage**, headed with the month's name (for example, **December usage**): your total charges so far for the current billing period.
If your organization is on a Pro or Max plan, a **Pro** or **Max** label next to this heading shows which plan it's on.
Organizations on other plans don't see a label.

**Next invoice**: the date and estimated amount of your next invoice.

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

## Free credits

If your organization has free trial credits, a banner at the top of the billing page shows the remaining credit amount.
Usage within the credit amount does not require a payment method on file.

## Help

For questions about your bill, email [billing@viam.com](mailto:billing@viam.com).
Expect a response within 1 to 3 business days.

## Programmatic access

You can retrieve billing information programmatically using the [billing client API](/reference/apis/billing-client/).
