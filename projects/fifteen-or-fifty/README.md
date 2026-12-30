# Fifteen or fifty?
 
Run `python review.py orders.csv --cutoff 3200` to audit a labelled order export. Redirect stdout to save JSON. Each row includes the confirmation decision, any missed error and the unflagged value gap in whole rupees. The spoken quantity is used only for scoring.

**Kumar Satyam Tanti** · AI product case study · 5 min read

*An imagined morning at a Bengaluru kirana store. The people, orders and model scores are fictional. The comparison below runs on [12 hand-written examples](replay.py).*

![Meera says fifteen cartons of milk. Her draft shows fifty at ₹480 each. The correction screen offers 15, 50 or a different quantity.](counter.svg)

## 7:42 am · The queue

Meera has a milk crate against one hip when the first customer asks for change. The distributor’s van leaves at eight. She opens the wholesale app, holds the microphone and says, “Fifteen cartons of milk.”

The app adds **50** to her cart. The speech model gives the quantity a score of **0.96**.

Meera usually buys 15. At ₹480 a carton, the draft comes to ₹24,000. She expected ₹7,200. Her thumb is already moving towards the next item.

**You own the ordering screen. When should it interrupt her?** Open one option before reading on. Every version still requires a final checkout.

<details>
<summary>A · Ask only when the speech score falls below 0.80</summary>

Meera goes straight to the next item. The model was confident about the wrong number. She has one more chance to spot it in a long cart, where the most prominent number is the total for the entire shop.

</details>

<details>
<summary>B · Read back every item</summary>

Meera gets a chance to correct the milk. Now she has to confirm the sugar, the tea and every packet of biscuits. By the tenth prompt, I’d want to know whether she’s still listening. That’s something to observe in a usability test.

</details>

<details>
<summary>C · Also ask when the amount looks unusual for this shop</summary>

The app says, “I heard fifty cartons. You usually order fifteen.” It shows both totals and lets Meera type a different number. She taps 15 and hears the corrected line once. Nothing is submitted yet.

</details>

## 7:49 am · The order that changed my design

Seven minutes later, another shop asks for 30 cartons. Its usual order is 10. This time the number is right. The owner has agreed to supply breakfast for a school event.

That second order is why I ruled out quietly replacing an unusual quantity with the usual one. The app would create a shortage while appearing to fix a mistake.

I’d give **Keep 30** the same visual weight as **Use 10**. Either choice updates the draft and leaves an undo action. For a shop without enough history, I’d show the recognised quantity and line total, keep the low-score check and skip the comparison. A missing order history must never be treated as zero.

## 8:00 am · The van leaves

I wanted to see how often the extra question would earn its place. I wrote a small replay with four deliberately planted quantity errors. The combined rule asks if the score is below 0.80 **or** the draft differs from the usual quantity by at least ₹5,000 in either direction.

| Rule | Extra prompts | Wrong lines flagged | Correct lines interrupted | Value of missed differences |
| --- | ---: | ---: | ---: | ---: |
| Final checkout only | 0 | 0 of 4 | 0 | ₹30,500 |
| Speech score alone | 3 | 1 of 4 | 2 | ₹29,100 |
| Score plus ₹5,000 check | 6 | 3 of 4 | 3 | ₹3,200 |
| Ask every time | 12 | 4 of 4 | 8 | ₹0 |

The last column adds up the absolute difference between requested and draft quantities times unit price for unflagged errors. It includes shortages. A prompt can be ignored and a shopper can catch an error at checkout. **These figures cannot establish money saved.**

The most useful row in the [source](replay.py) is **G**. Someone asked for 20 cartons and got 12 in the draft. The score was 0.94. Eight missing cartons at ₹400 each slip under the ₹5,000 rule.

Lowering the cutoff to ₹3,000 catches G with one extra prompt in this set. It’s tempting to declare that the winner. I wrote the examples and saw the answers before trying the lower cutoff. I’d freeze both options and compare them on fresh orders from different shops before choosing one.

## What I’d put in the pilot

Start with a supervised mock order. Give each shopkeeper a shopping list, introduce background noise and include one legitimate bulk purchase. Watch what happens when the app confidently reads back a wrong number. Can the shopper fix it unaided? Can they keep the unusual order just as easily?

Then, with consent, run the rule silently on new draft lines. Use the median of the last five fulfilled orders for the same shop, item and pack size. Skip the history check when fewer than five exist. Independently verify a sample of **unprompted** lines as well as flagged ones. Otherwise the team will never see errors like G.

| Pilot decision | How I’d measure it |
| --- | --- |
| Does the prompt help? | Randomise by shop between score-only and combined checks. Count confirmed wrong quantities remaining at checkout per 1,000 audited voice lines. Weight by sampling probability if flagged lines are oversampled. |
| What could get worse? | Track abandonment, time to complete an order and correct bulk orders changed to a wrong quantity. Check new shops and language groups separately. |
| What would stop rollout? | Pause if the prompt causes a confirmed incorrect substitution. Expand only if the error reduction holds with shop-level uncertainty accounted for and the upper confidence bound on added abandonment stays below a proposed 1 percentage point. |

**My decision** is to pilot the two-choice correction screen with a manual entry option. I’d keep automatic quantity changes out of the product. A shopkeeper should be able to order fifty cartons on purpose.

---

### Try the replay

Open [index.html](index.html) from the extracted repository and move the slider to ₹3,000. Run `node test.cjs` to check the browser calculations.

Run `python3 replay.py` from this folder. It uses only the Python standard library. Each output row lists prompted IDs, flagged errors, missed errors and the remaining rupee gap. Try changing order G’s price from ₹400 to ₹374 and rerun. The original regression checks should fail. Can you explain which cutoff now misses G?

[Back to the portfolio](https://github.com/krsatyam90/product-portfolio)
