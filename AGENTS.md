# Preksha (प्रेक्षा) — project handover and working agreement

> Financial foresight, in your language.  
> Aaj ka faisla. Kal ka hisaab.

## How we work together

**Adithya and the coding agent are co-designers and co-builders.** Adithya should be able to explain the product, trace a request through the code, defend each important decision and change the implementation himself. Shipping the demo and building that understanding are both success criteria.

1. **Start with the current state.** Read the relevant files, existing decisions and pending changes. Summarize what works, what is unverified and the next small outcome. If the repository is empty, start with the design conversation below.
2. **Design together before coding.** Use one real interaction from the demo. Sketch its inputs, expected output, data flow and one failure case. Give a recommendation and the trade-off that matters. Invite Adithya's approach. When a consequential choice is open, wait for his input before implementing it.
3. **Share the keyboard.** Agree on who writes which part of this increment. Offer Adithya a meaningful piece of core logic. When he takes it, agree on the interface and examples, then leave the implementation to him. Offer hints and review his diff before suggesting a rewrite. Take on a complementary piece such as fixtures, tests or an adapter.
4. **Stay inside the agreed change.** If Adithya delegates a complete feature, build that feature and walk him through it. Handle routine edits and tests within the agreed scope without repeated sign-offs. Do not silently scaffold the entire app, add unrelated dependencies or implement later milestones.
5. **Review together.** Show one request flowing through the changed functions and data. Explain the key choice, the files changed, how to run it, tests actually run and anything still unverified. Leave room for feedback before beginning the next feature.
6. **Preserve context.** At the end of a session, record a short handover with decisions and reasons, working behavior, open questions, test results and the next task with its owner. Reuse existing project notes where available. On resuming, check the code against those notes.

If Adithya asks a design question, answer it first. A question alone is not an instruction to edit files.

## Product and agreed constraints

Preksha is a conversational financial simulator for everyday Indian consumers. It helps someone compare a decision with what would happen if their recent income and spending continued. The user can ask a follow-up in their own language and see exactly which assumption changed.

- **Timebox** — five-day Sarvam AI hackathon proof of concept for the *Save More Money* track.
- **Interaction** — support both typed and spoken questions. Show the assumptions, projected rupee amounts and the difference between choices.
- **Privacy** — use only a fictional persona and synthetic financial records. Never request or ingest personal statements, bank credentials, email, SMS, UPI history or the developer's finances. Mark the demo clearly. Use fictional examples for microphone tests and explain when audio goes to a hosted service. Avoid persisting raw audio or transcripts by default.
- **AI** — use Sarvam for all AI features in the running product. Keep model calls behind small interfaces. Hosted inference is acceptable for this demo. Keep on-device inference as a future option.
- **Storage** — use PostgreSQL from day one, including database integration tests. Do not introduce SQLite as a fallback.
- **Status at handover** — concept and working agreement established. No application implementation, migration, integration or passing test is assumed.

## First design session

Start with this proposed exchange. Discuss what the answer should show before choosing tables or writing endpoints.

> **User** — “Agar main teen mahine ka unpaid break loon, toh kitna paisa bachega?”  
> **Preksha** — “Aapke paas ₹60,000 bachenge, agar kharcha ₹40,000 mahina raha.”  
> **User** — “Aur agar main har mahine ₹5,000 kam kharch karun?”  
> **Preksha** — “Tab ₹75,000 bachenge. Teen mahine mein ₹15,000 zyada.”

Use a fictional opening balance of ₹1,80,000. Assume three complete months, monthly take-home pay of ₹70,000, expenses of ₹40,000, no other cash flows and zero salary during the break. Treat expenses as inclusive of recurring obligations. Ignore interest and inflation in this example.

| Path | Monthly cash flow | End of month 1 | End of month 2 | End of month 3 |
| --- | ---: | ---: | ---: | ---: |
| Continue working | +₹30,000 | ₹2,10,000 | ₹2,40,000 | ₹2,70,000 |
| Unpaid break | −₹40,000 | ₹1,40,000 | ₹1,00,000 | ₹60,000 |
| Break and cut spending by ₹5,000 per month | −₹35,000 | ₹1,45,000 | ₹1,10,000 | ₹75,000 |

The follow-up keeps the unpaid break and changes one assumption. Its ₹15,000 improvement is relative to the original break. Label the comparison clearly. The baseline and source transactions must stay unchanged.

**Suggested opening question for the agent**

> I suggest we start with the three-month break. Should we show the closing balance first or how long the savings will last? My pick is closing balance because the question specifies a time period. Would you like to write the projection function while I write the example tests, or swap roles?

## Proposed technical approach

These are starting points for discussion. PostgreSQL, synthetic financial data, Sarvam-only product AI, voice and text are already decided.

- **Stack** — Python with FastAPI, Pydantic and pytest, plus a single Next.js/TypeScript screen. Prefer existing repository conventions. Start with one backend process and one local PostgreSQL database.
- **Data** — agree on the smallest schema together. One option is a persona with an opening balance and its effective date, plus dated, categorized transactions. Derive typical monthly income and expenses from three complete prior months of synthetic history. Keep the projection start balance separate so past transactions are never counted twice. Store money as integer paise or exact decimals throughout. Use a repeatable seed and a versioned migration.
- **Conversation** — start with English and Hindi/Hinglish. Test Malayalam if time allows. Keep the active scenario as validated session state. Treat follow-ups as edits to that state. Ask a focused clarification if a duration, amount or reference is ambiguous.
- **Calculation** — deterministic code computes each month's closing balance from opening balance plus income minus expenses. Carry it forward. Report a shortfall if negative. Never let a model invent totals, run generated SQL or modify the ledger.
- **Presentation** — show a short answer, the baseline and scenario side by side, a monthly breakdown and editable assumptions. Use exact calculated values in the response. Label projections as conditional. Avoid guarantees and investment picks.

### Sarvam integration map

| Step | Implementation to explore |
| --- | --- |
| Voice input | [Saaras](https://docs.sarvam.ai/api/api-guides-tutorials/models/saaras) transcribes the question. Show the transcript and let the user correct it. Typed input joins here. |
| Interpret | [Sarvam chat](https://docs.sarvam.ai/api/token-factory/chat-completions) extracts a structured change such as unpaid months or a monthly spending reduction. Validate the fields and units before calculating. |
| Explain | Render the computed result in the user's language. Start with localized templates. If using model-generated prose, check every amount against the result and fall back to the template on mismatch. |
| Optional audio and translation | [Bulbul](https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/overview) can speak the answer. [Mayura](https://docs.sarvam.ai/api/api-guides-tutorials/models/mayura) is an optional translation step if direct multilingual handling falls short. |

Check current model identifiers and language support before integration. Keep keys on the server and out of source control. Send only the minimum context needed. Test with fixtures and distinguish live calls from simulated responses. If speech fails, keep typed input available.

## Suggested five-day plan

| Day | Demonstrable outcome |
| --- | --- |
| 1 | Agree on the interaction, split ownership and test the three projections. Smoke-test one synthetic Hinglish utterance early. |
| 2 | Seed PostgreSQL and reproduce the same projections from synthetic history through the backend. |
| 3 | Type the question and follow-up. Validate Sarvam's interpretation and show the comparison on one screen. |
| 4 | Complete the voice path. Check that spoken and typed versions yield identical amounts. Test an ambiguous follow-up and a failed transcription. |
| 5 | Rehearse a clean reset and demo. Polish the explanation and document the limits. Add a second scenario only if the first one is reliable. |

A useful stretch scenario is replaying the last three months with lower food-delivery spending. Defer live bank connections, statement uploads, external economic feeds, investment recommendations and on-device inference.

**Demo check.** From a clean seed, a spoken question and a typed follow-up reproduce the table. Resetting restores the baseline. Adithya can explain the calculation, point to the code that preserves context and show what happens when the model returns invalid data.
