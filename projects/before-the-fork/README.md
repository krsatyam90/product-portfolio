# Before the Fork
**What should Google Maps remember when a metro rider loses signal?**

Kumar Satyam Tanti · Bengaluru · Independent product proposal · December 2026

![Two exits. A saved plan shows Exit B after three minutes and falls back to station signs after eleven.](fork.svg)

## 8:41 am · The last place to change your mind

Ananya has an interview at a library across a divided road. She checked her route twice on the train. Now she’s following a crowd up the stairs at Market Square. Her phone has lost signal. The sign above her says **A** to the left, **B** to the right. Neither sign says “Library.”

She follows the crowd. Outside, she sees the library straight ahead, on the other side of the barrier.

I started with a question about getting her back across the road. Then I moved the problem thirty seconds earlier. **What could she have taken off the train with her?**

*Ananya and Market Square are fictional. This is a design hypothesis for Bengaluru, independent of Google. I have no internal usage data or station partnerships.*

## The case for doing less

Google [already shows station entrances and exits in selected cities](https://blog.google/products-and-platforms/products/maps/google-maps-updates-november-2023/). In India, [Ask Maps offers live transit updates](https://blog.google/intl/en-in/products/ask-maps-gets-more-helpful-in-india/). Google’s [offline Maps guidance](https://support.google.com/maps/answer/6291838?hl=en) says transit and walking directions are unavailable offline.

That leaves an empirical question. Does an **already running** trip keep its exit instruction visible at the exact moment a rider needs it? The documentation alone cannot answer that. I would first test active trips on Android with a controlled loss of connectivity. If the current screen already works, I’d drop the caching proposal and investigate sign comprehension.

**First audience** · Occasional riders approaching unfamiliar multi-exit stations where choosing the wrong side adds a substantial detour. Regular commuters know their exits. Cities with poor exit mapping need a data audit before a new interface.

| Option | What Ananya gets | Why I’d choose or reject it |
| --- | --- | --- |
| Screenshot reminder | An offline copy today | Cheap baseline. She has to anticipate the outage and recognise old information. |
| Saved exit card | One exit label, one landmark and an age | My pilot choice. Test whether the cue is useful before investing in routing. |
| Full indoor navigation | Guidance through the concourse | Requires indoor positioning and maintenance. I’d revisit it if people still get lost after learning the correct exit. |

## 8:42 am · Replay the fork

[Open the prototype source](index.html) · [Download the portfolio ZIP](https://github.com/krsatyam90/product-portfolio/archive/refs/heads/main.zip) and open `projects/before-the-fork/index.html` in a browser. No account, API key or installation is required.

1. **Lose signal.** A three-minute-old plan says “Exit B” and names the library as a cue. The arrow refers to the illustrated fork only.
2. **Advance to eleven minutes.** The arrow disappears. A saved plan can’t tell Ananya whether the gate has just closed.
3. **Reconnect.** The old direction stays hidden until she refreshes. A network connection by itself proves nothing about the data.
4. **Select step-free travel.** The demo has no verified lift status. It directs her to staff even after refresh. This is a limitation to address with riders before expanding the pilot.

The ten-minute limit is a deliberately testable assumption. A gate can close after one minute. I’d compare 5, 10 and 20 minutes against timestamped operator records offline, counting stale directions and useful cues lost. If we cannot establish current status for a station, we exclude it from the pilot.

## Would I use AI here?

For the first release I’d use a deterministic rule. A generated landmark or a guessed gate can send someone the wrong way. Use a station identifier, a verified exit-to-destination mapping, a timestamp and operator alerts. Hide the arrow on conflict or expiry. In production I’d also suppress it on a route change, uncertain station match or missing timestamp. The demo models a single fixed trip.

ML could help **upstream**. If reviewers have time to inspect 20 stations a week, rank stations by suspected mapping problems using aggregated correction reports, recent signage changes and age of last audit. Compare against a simple oldest-first queue on later weeks. Measure confirmed problems per 20 reviews, reserve random inspections for low-traffic stations and keep edits subject to human verification. Drop the model if it cannot beat the queue.

## How I’d decide whether to build it

**Week 1 — Try to disprove the story.** With operator permission, audit three candidate stations. Invite 12 occasional riders, including people who need step-free access and people who prefer Kannada. Ask them to show how they find a destination from the platform. Record the first point of hesitation. Avoid leading with “Did you lose signal?” If incorrect signage dominates, spend the pilot budget on station data and sign alignment.

**Week 2 — Compare three screens.** Use matched fictional layouts and rotate their order so people cannot memorise the correct exit. Compare the current experience, a screenshot and the card. Ask each rider to explain how old the directions are. Include a closed gate. A rider confidently treating a saved cue as live is a reason to redesign.

**Field pilot — Randomise by rider.** Compare the existing experience with the card at verified stations. Enrol consenting riders before the fork and use only their first eligible trip. Define eligibility before assignment. Including people who never open the card measures the value of offering it.

| Decision | Measurement |
| --- | --- |
| Did it help? | Share of all assigned first trips with an observer-confirmed correct first exit. Establish acceptable exits for the destination and access needs before each session. Record missing outcomes separately and bound the effect by assigning them both ways. |
| Did we shift the cost? | Compare time from platform to the correct side of the road, including backtracking. Track wrong-side exits and staff requests separately by language and access needs. |
| Is it worth expanding? | Proposed bar of at least 5 percentage points improvement, with the 95% interval excluding zero. Pause on any verified unsafe instruction. Investigate subgroup harm even when the average improves. |

**Why a small test can mislead.** Suppose 70 of 100 control riders and 75 of 100 card riders succeed. That looks like the target gain. The approximate 95% interval for the difference is **−7.4 to +17.4 percentage points**. I’d keep testing. Under an illustrative 70% baseline, detecting a move to 75% takes about **1,250 riders per arm** at 80% power and a two-sided 5% significance level, before adjustments for missing data or shared station conditions. These are planning numbers. [Reproduce the arithmetic](planning.py).

**Ownership and privacy.** Transit operations verifies gates and closures. Android engineering expires the local trip card and clears it at trip end. Design tests Kannada and English cues with screen readers. Research logs consented outcomes using study IDs without storing destination names or precise travel histories. A station-level switch lets operations withdraw a bad mapping.

## Back at the library

In the version I’d hope to see, Ananya checks the saved **B**, matches it to the overhead sign and puts her phone away. If she never opens Maps again that morning, an engagement dashboard might call that a loss. I’d count the side of the road she reached.

---

**Build notes** · Run `node test.cjs` for 32 simulated states plus reset and refresh. The tests exercise display rules using a mock document. They do not evaluate real navigation, screen-reader behaviour or visual layout. Run `python3 planning.py` for the hypothetical pilot calculation.

[Return to portfolio](../../README.md)
