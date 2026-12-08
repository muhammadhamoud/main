---
title: One language for every hotel: mapping Opera codes to standard codes
slug: standard-codes
description: Every Opera property invents its own market, source and rate codes. Comparing hotels starts with mapping them to one short standard. Here is a practical way to do it and keep it up to date.
category: data
author: zyenth-team
tags: Opera, mappings, USALI, segmentation
date: 2026-11-24
status: published
translation_key: standard-codes
---
Open the market codes of three Opera properties in the same group and you will find three dialects. One hotel uses `CORP`, another `CORPN`, the third splits corporate into `CLOC` and `CINT`. All three mean roughly the same thing, and none of them can be added up as they are.

This is normal. Codes are created over years, by different people, for local needs. The problem only appears when you want to read the group as one.

## Why standard codes

A standard code is a short, shared label that every property's codes map to. Instead of comparing `CORP` with `CORPN`, you compare `COR` with `COR`.

We keep standard codes short (two to four characters: `BB`, `HB`, `FB` for board types, for example) and give each one a description based on USALI, the Uniform System of Accounts for the Lodging Industry. USALI gives a common vocabulary for revenue categories, so the codes mean the same thing to revenue, finance and owners.

## What gets mapped

The codes that matter most for revenue reporting:

- **Market codes** (segments): transient, corporate, group, wholesale and their subdivisions.
- **Source codes**: where the booking came from.
- **Rate codes**: what the guest is paying and on what terms.
- **Packages**: board types and inclusions.
- **Room types** and **channels**.

Each Opera code maps to exactly one standard code, per property. The same Opera code can mean different things in two hotels, so mappings belong to the property, not to the group.

## A practical way to start

1. **Begin with the standard list, not the Opera codes.** Agree the 10 to 20 segments you want to report, with descriptions. Changing them later is expensive.
2. **Map the codes with the most revenue first.** In most hotels, 15 codes carry over 90% of room revenue. Get those right and the reports are already useful.
3. **Copy between similar hotels.** If two properties share a code set, map one and copy the mapping to the other, then review the differences.
4. **Use a spreadsheet when it is faster.** Export the mappings, edit them in Excel with the revenue manager, and import them back.

## Keeping it up to date

The hard part is not the first mapping, it is the new code someone creates next month. In Zyenth, new Opera codes appear automatically after the daily load, flagged as *to map*, and the dashboard shows the share of codes mapped. A code that isn't mapped still counts in totals; it just can't be placed in a segment until someone decides where it belongs.

## What you get

Once codes are mapped, a segment report reads the same for every hotel. Corporate means corporate. Group means group. You can compare a resort with a city hotel, or put ten properties side by side, without reconciling labels first.
