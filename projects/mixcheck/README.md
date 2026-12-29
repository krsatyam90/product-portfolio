# Mixcheck

A PM sees activation jump from 40% to 60% after an onboarding change. Would I roll it out to everyone?

I’d wait. In this example, invited teammates made up 70% of the new cohort, up from 20%. They already had someone to work with. Even with that advantage, fewer people in **both** groups created their first project within seven days.

| Signup route | Before | After | Change |
| --- | ---: | ---: | ---: |
| Invited | 160 / 200 (80%) | 525 / 700 (75%) | −5 pp |
| Self-serve | 240 / 800 (30%) | 75 / 300 (25%) | −5 pp |
| Overall | 400 / 1,000 (40%) | 600 / 1,000 (60%) | +20 pp |

These counts are synthetic. The example illustrates Simpson’s paradox.

## The decision

At the original mix, the new rates give 0.2 × 75% + 0.8 × 25% = **35%**. That’s five points below the old rate. The change in who signed up adds 25 points at the new rates, taking us to 60%. Changing the order of these calculations would split the effects differently.

I’d check whether both cohorts had seven full days to activate and whether the event definition changed. Then I’d look at the self-serve funnel first. It accounts for four of the five lost points at the original mix.

To test the redesign, I’d randomize workspaces within signup route, compare seven-day activation and watch support requests per 100 signups. A before-and-after comparison alone can’t tell me whether the redesign helped.

## Try it

[Download the portfolio ZIP](https://github.com/krsatyam90/product-portfolio/archive/refs/heads/main.zip), extract it and open `projects/mixcheck/index.html`. No installation, account or network connection is needed after download.

Select **Edit or import CSV**. In the example, change the final count from 75 to 90. Run the comparison. The self-serve rate recovers to 30%, but activation at the original mix still falls one point. **Export brief** saves the calculation and input counts as plain text.

Use this format for your own data.

```csv
segment,before_users,before_activated,after_users,after_activated
Invited teammates,200,160,700,525
Self-serve signups,800,240,300,75
```

Use mutually exclusive segments with users in both periods. The tool rejects missing denominators instead of silently dropping new channels. Use plain UTF-8 labels without quoting or embedded commas, up to 200 rows and 64 KB. Data stays in the tab until you reload. The exported file contains your counts.

## Verification

From this directory, run `node --test analysis.test.js` with Node 20 or newer. For the browser checks, install Python Playwright and Chromium, then run `python browser_test.py`. The tests cover narrow and wide screens, CSV import, invalid input, export and refresh.
