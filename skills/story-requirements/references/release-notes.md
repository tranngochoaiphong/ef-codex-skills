# Release Notes — approved wording

Customer-facing "What's New" text as approved and merged, per release. This is the canonical source for building `_ReleaseNotes.cshtml` and any public release-notes page. Verbatim — do not paraphrase; if wording must change, that is a new release-note edit, and the newest approved version wins.

**No ticket numbers in the release note** — same rule as the code (customer-facing text carries no ELO-xxxx). Traceability to story IDs lives in the story catalogue (`elo-sprint-5.0.md`), not here. Text below is exactly what a customer reads.

Format convention: two sections, **New** then **Improved**; one plain bullet per feature. Newest section at the top when more releases are added.

---

## 5.2

Source: PR 4964 "ELO-4731: 5.2 checklist preparation" — created by Lam Nguyen 2026-10-30, approved by Manager and Jonathon Fischer, merged 2026-10-30 (commit ac97536b4). Release date shown to customers: **Oct 30, 2026**. From 5.2 each line starts with an area prefix ("Report:", "Session:" …); Lam asked in the PR whether to keep the prefix and the thread was left open. Approved wording:

**New:**
- Report: Survey responses report added
- Report: Guide app posts report added
- Session: Add time window settings to self check in and check out
- Proposals: Email sent to reviewers when a new proposal is submitted can now be customized

**Improved:**
- Certificate: Landscape attendance certificates are now supported
- Certificate: Attendance certificates can now be downloaded from the check in reports
- SSO: Separate single sign on and password sign in settings for the web and the mobile apps
- Registration: Override registration, check in, and check out notifications in registration types
- Misc bug fixes and improvements

Notes:
- Story mapping (in `elo-sprint-5.2.md`): survey responses report → ELO-4615; posts report → ELO-4421; self check-in time window → ELO-4465; reviewer email → ELO-4487; landscape certificates → ELO-4623; certificates from check-in reports → ELO-4449; SSO settings → ELO-4656; notification override → ELO-4652. "Misc" covers ELO-4712, 4721, 4683. ELO-4243 (cloud admin only) is not mentioned.

## 5.1

Source: PR 4839 "Update 5.1 release note" — created by Lam Nguyen 2026-09-22, approved by Manager, merged 2026-09-22 (commit 37c7b2f9a). Release date shown to customers: **Sep 25, 2026**. Approved wording:

**New:**
- Self check in and check out for sessions via the attendee portal
- Send reminders based on event or session check in and session feedback status
- Email attendees when their session attendance certificate becomes available
- Remind attendees to give session feedback when they check in
- New APIs to update sessions and to get, search, and update speakers

**Improved:**
- Insert session feedback, survey, and attendance certificate links in emails
- Additional fonts for badge designs
- Show available ticket quantities in the registration options report
- Manage polls from the Guide app
- Misc bug fixes and improvements

Notes:
- Story mapping (in `elo-sprint-5.1.md`): self check-in → ELO-4476; reminders by check-in/feedback → ELO-4657; certificate email + feedback reminder → ELO-4666; APIs → ELO-4644; email links → ELO-4657; badge fonts → ELO-4086; ticket quantities → ELO-4255; Guide polls → ELO-4677; "Misc" covers ELO-4183, 4361, 4654, 4664, 4662, 4675, 4672, 4663, 4668, 4649.
- Deliberately not mentioned (internal / admin-only): ELO-4594 chargeback claim notification, ELO-4481 payout blocking.
- `CurrentRelease` const in `_ReleaseNotes.cshtml` moved to "5.1"; the view keeps at most 3 entries. PR 4840 (same day) updated the 20 localization resx files for 5.1.

## 5.0

Source: PR 4741 "Add release note 5.0" — created by Phong Tran 2026-08-29, merged by Manager 2026-09-02 (squash). Approved wording:

**New:**
- Change booths and edit exhibitor names directly from the "Registrations - by - Booth" report
- Choose when attendance certificates become available: After session ends, After event ends, After selected date, or check "Not available until feedback has been provided"
- Ability to override badge designs for guest registration types
- Show last login date time in user list

**Improved:**
- Generate a test PDF wherever a Word template can be uploaded
- Clearer error messages in the public API
- Larger email buttons in classic Outlook
- Sign in security: account lockout on repeated incorrect 2FA codes

Notes:
- The 2FA line is web-visible only (lockout). Do not add a mobile-2FA line until the app tickets (ELC-203 / ELG-451 / ELL-101) ship. (Story mapping for every line is in `elo-sprint-5.0.md`.)
- This approved wording supersedes any earlier draft in `_ReleaseNotes.cshtml` for 5.0.
- A screenshot (`image (2).png`) was attached to the PR; not needed for the text.
