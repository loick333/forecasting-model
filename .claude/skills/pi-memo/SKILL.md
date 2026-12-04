---
name: pi-memo
description: Write research papers, memos, decision requests and messages for Loick (the PI) and the ticket-business owner in the forecasting research. Use whenever producing a working paper, a memo, a list of decisions, or a note or message for the owner.
---

# Writing for Loick and the team

**Loick is new to ticket resale.** Write so that someone without that background can act.

## Every paper (`papers/WP-n-<slug>/paper.md`, from `docs/templates/WORKING_PAPER.md`)
1. **Memo to the PI first**, like a junior writing to a PM:
   - the bottom line in two or three sentences;
   - findings in order of importance, each with one number;
   - then "What happens next".
2. **"How the ticket market works" primer**, right after the memo. Keep it short:
   - **Marketplaces:** Vivid Seats, StubHub, SeatGeek, Gametime and Ticketmaster resale are retail; AQ (Automatiq) is wholesale, broker to broker, where the owner buys.
   - **Ticker** (findticker.com) is the data vendor that watches the marketplaces.
   - **Listing** (a seller's offer), **ask** (its price), **sale** (a completed trade), **section** and **row**.
   - **What our price is:** the median ask across one show's listings at one moment. It isn't a ticket's price, and it moves when the mix of listings changes (the composition effect).
   - **The two Ticker products:** the daily series and the intraday snapshot.
3. **The non-technical summary for the team**, then the academic body. Every number comes from the stage's facts JSON.
4. **Define every term the first time it's used.** Name every source by vendor and website.

## Decisions
- **Never present a table of decisions to approve in one go.** Take them one at a time: what it means in plain words, the options, the trade-off, and a recommendation.
- Use AskUserQuestion with a self-contained question, the recommended option first, and 2 to 4 options.
- Log each answer immediately (D-xxx), then move to the next decision.

## Messages for the owner (French)
- **Structure:** what we have, the problems, what we need, next steps.
- **Two acceptable registers. Never mix them:**
  - **Full sentences in Loick's casual Quebec register:** "pis", "pull", "ayt", short sentences. Example: "J'ai réussi à pull la base au complet, en lecture seule."
  - **Bullet points in standard French.**
- **Asks must be concrete and short:** which folder, which table, whether it costs money (always ask the price before any purchase).
- **Never include personal contact details.**
- Detailed requests for his agent go in `docs/handoff/<date>-<topic>.md`.

## Style (house rules)
- **No em-dashes or en-dashes.** Use commas, colons, parentheses or a new sentence.
- Short sentences.
- **Say what every percentage is a share of:** cost vs sale price; asks vs sales; before fees vs all-in.
- **Mark estimates as estimates:** "rough estimate", "I haven't verified".
- **Start the chat hand-over with one line naming the audience.** Never put that line inside the document.
