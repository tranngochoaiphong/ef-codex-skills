## 1. Conflict with existing rule: changing an action's response model in place

- **A (existing):** `.agents/rules/api-contracts.md` "When the shape must change, add a new action or controller version instead of changing an existing contract." Same in `skills/api-backward-compatibility/SKILL.md` ("Version when the shape must change: a new action name or a new controller version").
- **B (PR 4851, ELO-4465, 2026-10-06, thread 24579, kept-by-design):** `GuideApiV4Controller.SelfCheckInForSession` / `SelfCheckOutForSession` now return `SessionSelfCheckInApiResult` on the same endpoint. Jonathon Fischer raised it as a break; Brett Changus answered that the break came from an unpublished local database, and the real old app only showed a generic error; Lam Nguyen kept the change. Lesson: test the claim against the shipped app with the DB published; a response-model change that keeps `ResultCode` semantics can stay on the same endpoint.
- **Recommendation:** do not drop the existing rule. Refine it: a new response class is allowed on the same action only when the JSON the old app reads is unchanged (same property names, types, null vs `[]`, and `ResultCode` meaning, new properties only added), verified with the released store build against a published database; otherwise add a new action. Also add "publish the local DB before calling an API change breaking" to the skill's Test section. Phong decides.

## 2. Open item (not fixed): app-facing failure text built in the event language

- **What:** PR 4851 (ELO-4465, 2026-10-06, thread 24579). Jonathon Fischer: failures the app shows to the user should come back as a code/enum the app turns into text in its own selected language; the self check-in window error is currently a server string in the event language. Lam Nguyen kept the message; app ticket ELG-462 created.
- **Existing files:** nothing on this. It also pulls against the new "generic `ResultCodes`, specific text in `ErrorMessage`" bullet (PR 4705, Brett Changus, 2026-08-19), which relies on server text.
- **Recommendation:** keep it out of the rules until ELG-462 ships. Then decide whether self check-in window failures get a code in the response data (not a new `ResultCodes` value, per PR 4703/4705), and record which text the server should send to app versions before ELG-462.

## 3. Suspected bug still in code: taxpayer verification email guard checks the wrong setting

- **What:** PR 4360 (ELO-4525, 2026-05-21, thread 20488). Lam Nguyen asked for a null/empty check on the recipient; Jonathon Fischer added it, but on the wrong property. Checked today: `Jolly.Eventleaf/Helpers/EmailSender.cs:8316` `SendTaxpayerVerificationRequestEmailToCloud` returns early when `CloudAdminSubscriptionEmail` is empty, while line 8327 sends to `CloudAdminApprovalEmail`.
- **Effect:** if `CloudAdminApprovalEmail` is empty and the subscription address is set, a message with an empty recipient is queued; if only the subscription address is empty, the cloud team never gets the request.
- **Recommendation:** one-line fix (guard `CloudAdminApprovalEmail`, as the other cloud-admin emails at lines 2724, 2781, 4471, 5072, 8217 do), as a separate small ticket. The rule bullet "Guard the recipient property" is written; Phong decides on the fix.

## 4. Note (no decision needed): `GeneralError` for new code vs old codes on refactors

- PR 4703 (Brett Changus, 2026-08-24): prefer `GeneralError` and keep business state out of `ResultCodes`. PR 4800 (Dmitrii Zaraev raised, Jonathon Fischer solution, 2026-09-17): a refactored Guide self check in/out maps `NotAllowed` back to `InvalidCode`, not `GeneralError`, because shipped apps rely on it. Not opposite advice: new actions follow PR 4703, existing actions keep the code the live app already receives (covered by api-contracts.md). Listed only so nobody "cleans up" `ToResultCode` to `GeneralError`.
