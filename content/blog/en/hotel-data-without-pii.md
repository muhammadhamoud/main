---
title: Revenue management without guest PII: the data you need
seo_title: Hotel revenue management without guest PII
slug: hotel-data-without-pii
description: You don't need guest names, e-mails or phone numbers to run revenue management. The data that matters, and why keeping personal data out is safer.
category: data
author: roinsight-team
tags: data privacy, PII, hotel data, GDPR
date: 2026-12-07
status: published
translation_key: hotel-data-without-pii
---
Hotels hold a lot of personal data. Names, e-mails, phone numbers, passports, cards. Revenue management needs almost none of it.

## What revenue management needs

Every revenue decision is about **nights, prices and segments**, not about who the guest is. The data that matters:

- **Stay nights**: for each reservation, each night with its room type, rate code and rate.
- **Segments and channels**: market segment, source, channel, company or travel agent.
- **Revenue by department**: room, food and beverage, other, with tax split out.
- **Status and dates**: booked, cancelled, no-show, with booking and cancellation dates.
- **Groups**: blocks, contracted and picked-up rooms, cut-off dates.
- **A daily snapshot of the books**, for pace and pickup.

For mix reports, a few coarse attributes help: country of residence, nationality, loyalty tier. None of them identifies a person on its own.

## What it does not need

- Guest names
- E-mail addresses and phone numbers
- Street addresses
- Passport or ID numbers
- Card or payment details
- Dates of birth

If a reporting tool asks for these, ask why.

## Why keep personal data out

**Less risk.** Data you never collect cannot leak. A reporting platform without personal data is a much smaller target.

**Easier approvals.** Data protection and IT reviews go faster when the answer to "do you store personal data?" is no.

**Same insight.** A repeat-guest report works just as well with an internal profile number as with a name. You can still count returning guests, see what they spend and where they come from.

## Ask your vendor three questions

1. **Exactly which fields do you collect?** You should get a list, not a sentence.
2. **Can we remove a field before go-live?** The answer should be yes.
3. **Do you write anything back to our systems?** For reporting, it should be no.

## How ROInsight does it

ROInsight reads a daily export from your PMS, read-only. Guests appear only as internal profile numbers. No names, e-mails, phone numbers, addresses, passport numbers, card details or dates of birth. The export is defined field by field, so you can remove anything before go-live.

See the full list on [what data we collect](/data-we-collect/).
