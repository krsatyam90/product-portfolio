# Before the Fork
 
Open `index.html` to save a personal exit note on this device or try the separate simulated journey. For persistent local storage, run `python -m http.server 8080 --bind 127.0.0.1` and open http://127.0.0.1:8080. The personal note expires after ten minutes.
**Can Google Maps help me choose the right metro exit when I lose signal?**

Kumar Satyam Tanti · Bengaluru · Independent product case study

Imagine you’re already late for an interview. You come out of the metro and see the building right in front of you. For a second, you’re relieved.

Then you notice the divider. You’re on the wrong side of the road.

I made up this situation for a small project as I work towards my first Associate Product Manager role. The part that interested me was what happened a minute earlier, when you were still inside the station trying to decide between Exit A and Exit B.

![A fictional station with two exits. The prototype shows Exit B after three minutes and asks the rider to check signs after eleven.](fork.svg)

## Would a screenshot do the job?

That was my first question. If I knew I’d lose signal, I could take a screenshot of the route before getting on the train. It costs nothing and I already know how to do it.

But what if this is my first time at that station? I might only realise I need the exit number once I’m standing under the sign.

So I built a small demo around one idea. **While I still have signal, save the exit number and a landmark with my trip.** When I reach the station, I can match what’s on my phone with what’s on the wall.

For the fictional station in my demo, that’s just **“Exit B · Library side.”**

## One thing I’m still unsure about

How long should I trust that saved direction?

In the demo, the arrow disappears after ten minutes. That’s a guess. If I’m on a long train ride, it could disappear just when I need it. And if a gate closes a minute after I save the route, even a fresh-looking arrow could send me the wrong way.

I’d like to find out whether riders understand that trade-off. Here’s a quick way to try it yourself.

1. [Download Before the Fork](https://github.com/krsatyam90/before-the-fork/archive/refs/heads/main.zip), extract it and open `index.html` in a browser.
2. Move the slider from 3 to 11 minutes. Would you still want to see the old exit number?
3. Reset and select **I need a step-free route**. The demo asks you to check with staff because it has no information about whether the lift is working.

That last option bothers me a bit. Someone who needs a lift still has to find a staff member. I’d want to talk to riders who use step-free routes before deciding what would actually help them.

## What I’d check before building more

Google Maps [already shows exits in some cities](https://blog.google/products-and-platforms/products/maps/google-maps-updates-november-2023/). Google’s [offline guide](https://support.google.com/maps/answer/6291838?hl=en) says walking and transit directions aren’t available offline. I still need to check what stays on screen when a trip has **already started** and the connection drops.

I’d start there. If the exit is already visible, I’d look at whether the wording matches the station signs. A different label might solve the problem.

Then I’d ask a few people who rarely use the station to show me how they choose an exit. I’d start with one question.

> “The last time you came to a station you didn’t know, how did you figure out which way to go?”

I’d compare the current experience, a screenshot and the saved card. The first thing I’d count is **how many people reach the correct side of the road on their first try**. I’d also time the walk. A card that makes everyone stop and puzzle over the instructions could cost more time than it saves.

## Where my ML background came in

I considered predicting the best exit. But if the station already has a verified gate number for the library, I’d rather show that number. When the information is missing, I wouldn’t want a model guessing which way someone should walk.

The part I’d enjoy exploring next is how to find outdated station information. If a small team can only check 20 stations this week, could recent reports of wrong directions help them find more errors than simply checking the oldest records first?

---

**What I’ve done so far** · I built the [offline demo](index.html) and checked its logic across 32 simulated situations. I haven’t interviewed riders or tested this at a real station yet. The station layout, network changes and closure reports are fictional. This is a personal project, independent of Google.

<details>
<summary>My notes on testing the idea with more riders</summary>

**Field pilot — Randomise by rider.** Compare the existing experience with the card at verified stations. Enrol consenting riders before the fork and use only their first eligible trip. Define eligibility before assignment. Including people who never open the card measures the value of offering it.

| Decision | Measurement |
| --- | --- |
| Did it help? | Share of all assigned first trips with an observer-confirmed correct first exit. Establish acceptable exits for the destination and access needs before each session. Record missing outcomes separately and bound the effect by assigning them both ways. |
| Did we shift the cost? | Compare time from platform to the correct side of the road, including backtracking. Track wrong-side exits and staff requests separately by language and access needs. |
| Is it worth expanding? | Proposed bar of at least 5 percentage points improvement, with the 95% interval excluding zero. Pause on any verified unsafe instruction. Investigate subgroup harm even when the average improves. |

**Why a small test can mislead.** Suppose 70 of 100 control riders and 75 of 100 card riders succeed. That looks like the target gain. The approximate 95% interval for the difference is **−7.4 to +17.4 percentage points**. I’d keep testing. Under an illustrative 70% baseline, detecting a move to 75% takes about **1,250 riders per arm** at 80% power and a two-sided 5% significance level, before adjustments for missing data or shared station conditions. These are planning numbers. [Reproduce the arithmetic](planning.py).

[Run the decision checks](test.cjs) with `node test.cjs`. They use a mock document and don’t test the visual layout or screen readers. Run `python3 planning.py` to reproduce the sample-size estimate.

</details>

[Back to my portfolio](https://github.com/krsatyam90/product-portfolio)
