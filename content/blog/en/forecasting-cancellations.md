---
title: On the books is not what arrives: forecasting hotel cancellations
slug: forecasting-cancellations
description: Room nights on the books overstate what will arrive. How to read cancellations by days before arrival, guarantee and market, and how a cancellation forecast changes pricing.
category: revenue-management
author: roinsight-team
tags: cancellations, no-shows, forecasting, machine learning, revenue management
date: 2026-12-26
status: published
translation_key: forecasting-cancellations
---
Every pace report starts from what is on the books. But not everything on the books will arrive. If 18% of your room nights cancel before arrival, a night that looks sold out three weeks ahead may end up 85% full.

That gap is where revenue is lost: rates closed too early, groups turned away, then empty rooms on the night.

## Read the cancellation rate the right way

A cancellation rate is only useful when you can see where it comes from. Four views do most of the work.

**Days before arrival.** Group cancelled room nights by how far ahead they cancelled: same day, 1–3 days, 4–7, 8–14, 15–30, 31+. A rise in the 4–7 day band hurts more than a rise at 60 days, because there is little time left to resell.

**Guarantee.** Prepaid, credit card guaranteed and non-guaranteed bookings behave very differently. One detail matters: many PMSs overwrite the guarantee with "checked in" at arrival, so take the guarantee before check-in, or every guest who arrived looks guaranteed.

**Who cancels.** By segment, channel, account, country and nationality. A single feeder market can double its cancellation rate after a change in flight schedules, while the hotel's total barely moves.

**Charges.** Cancellation and no-show charges posted against the revenue lost. If 40% of no-show value was never charged, that is a front office conversation, not a pricing one.

## An example

At Marina Bay Hotel, a 250-room sample hotel, the cancellation rate for March stays is 18.4%, up 2.9 points on the same time last year. No-shows are 1.7%.

- By days before arrival, cancellations 4 to 7 days out are 26% of cancelled nights, against 17% last year.
- By guarantee, non-guaranteed OTA bookings cancel at 34%; prepaid bookings at 6%.
- By country, one market's rate doubled after an airline cut a route.

## From rate to forecast

Knowing last year's rate is a start. The better question is: of the 6,520 nights on the books for March, how many will cancel?

A cancellation forecast answers that night by night. One way that works well is a machine-learning model per property, trained on snapshots of the books taken at each number of days before arrival, so it learns how bookings of a given age, segment, channel and guarantee behave as arrival gets closer.

Two rules keep it honest:

1. **Leave out what leaks the answer.** Country and nationality are often filled in at check-in, so a model that uses them learns who arrived, not who will cancel.
2. **Measure it on days it has not seen.** Compare it with the classic rate by days out on the last 90 days. Where the model does not beat the simple rate, use the simple rate.

For Marina Bay Hotel the forecast expects 790 of the 6,520 nights to cancel, 212 of them on the three peak nights of the 19th to the 21st.

## What changes in the revenue meeting

- **Price against the net, not the gross.** A peak night with 740 nights on the books and 212 expected to cancel is not sold out.
- **Oversell with a number.** How far to oversell becomes a decision with a figure behind it, not a habit.
- **Fix the source.** Move the OTA offer on peak nights to a guaranteed rate, and check that no-show charges are posted.

ROInsight's [Cancellations & No-Shows](/analysis/cancellations/) analysis shows all of this per property: rates against last year, days before arrival, who cancels, charges, the trend, a cancellation forecast trained daily with its measured accuracy, and written alerts. Totals only, never single guests. [See the full example](/analysis/cancellations/).
