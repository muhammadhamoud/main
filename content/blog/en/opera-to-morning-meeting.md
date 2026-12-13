---
title: From Opera to your daily meeting: what happens to your data overnight
seo_title: From Opera to your daily meeting: your data overnight
slug: opera-to-morning-meeting
description: How a nightly Opera extract becomes a dashboard that is ready before the team arrives, and the checks along the way.
category: pms
author: roinsight-team
tags: Opera, data quality, SFTP
date: 2026-11-15
status: published
translation_key: opera-to-morning-meeting
---
Revenue teams ask two questions about any reporting tool: *where do the numbers come from?* and *can I trust them today?* This is how it works in ROInsight, step by step.

## 1. Opera writes one file

After the night audit, a scheduled query in each Opera database writes a single XML file for the business date: `ROI_DAILY_<HOTEL>_<DATE>.XML`. It contains what revenue reporting needs: configuration, reservations and stay nights, packages, group blocks, out-of-order rooms, pace and exchange rates.

Nothing is installed in Opera. The query runs in the database you already have, and it only reads.

## 2. The file is collected, read-only

The file is placed in a secure SFTP folder. Our loader lists the folder and downloads new files. It cannot delete, rename or upload anything there; that is a rule in the code, not just a permission.

## 3. Every part is loaded and checked

Each section of the file is loaded separately, so a problem in one (say, group blocks) doesn't stop the others. For every table we record what arrived, what was inserted, updated, deleted or unchanged.

A few details keep the data honest:

- **Loading the same file twice changes nothing.** Each row carries a fingerprint; only real changes are written.
- **Files can arrive out of order.** An older file never overwrites newer data.
- **Partial files are detected.** If a section was cut short, we keep what arrived and never delete rows because of it.

## 4. Codes are mapped

Opera codes are translated to standard codes (see [One language for every hotel](/blog/standard-codes/)). New codes are flagged so someone can map them.

## 5. The dashboard and reports refresh

The dashboard reads the loaded data directly, and the business intelligence reports refresh after the load. By the time the team opens the app, the figures include yesterday.

## 6. Data health is visible

The *Data management* page shows each property's file for each business date: loaded, late or missing. The dashboard shows each hotel's latest Opera business date, so if one property is a day behind, you see it next to the numbers, not after the meeting.

## Where reporting problems come from

Most reporting problems are not calculation errors. They are a missing day, a file loaded twice, or a code nobody mapped. ROInsight shows each of these, so the revenue manager can check the data before the meeting.
