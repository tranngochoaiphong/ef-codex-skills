# ELO-4665 | Authorize.Net payment review

**QA workflow · PR 4992 · `f8abd225b`**

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#d6e8d4","primaryTextColor":"#101010","primaryBorderColor":"#111111","lineColor":"#111111","edgeLabelBackground":"#ffffff","fontFamily":"Arial, sans-serif"},"flowchart":{"curve":"stepAfter","nodeSpacing":28,"rankSpacing":32}}}%%
flowchart TD
    Start([Start]) --> Input[/Submit card payment/]
    Input --> Response[/Receive processor response/]
    Response --> Held{"Code 4?<br/>(On hold)"}
    Held -->|False| Success{"Payment<br/>approved?"}
    Success -->|True| Paid["Record payment"]
    Paid --> Confirm[/Show normal confirmation/]
    Success -->|False| Error[/Show payment error/]
    Held -->|True| Notice[/Show payment under review/]
    Notice --> New{"Creating a<br/>registration?"}
    New -->|True| Pending["Mark only new registrants Pending<br/>(guest only when added to an existing host)"]
    New -->|False| Existing["Keep registration Completed<br/>Save any changed options"]
    Pending --> NewMail[/Send pending registration and payment notices/]
    Existing --> ExistingMail[/Send confirmation and payment review notices/]
    NewMail --> CheckNew["Organizer reviews charge in Authorize.Net"]
    ExistingMail --> CheckExisting["Organizer reviews charge in Authorize.Net"]
    CheckNew --> Accept{"Approve<br/>registration?"}
    Accept -->|False| Deny["Deny registration and notify"]
    Accept -->|True| Approve["Move to Completed and notify<br/>Balance still due"]
    Approve --> Funds{"Receipt of funds<br/>verified?"}
    CheckExisting --> Funds
    Funds -->|True| Record["Record Payment in Completed"]
    Record --> Balance[/Show updated balance/]
    Funds -->|False| Due[/Show outstanding balance/]
    Confirm --> Stop([Stop])
    Error --> Stop
    Deny --> Stop
    Balance --> Stop
    Due --> Stop
    classDef default fill:#d6e8d4,stroke:#111111,stroke-width:1px,color:#101010
```

## Existing-registration branch by payment channel

| Payment channel | What QA should observe when the payment is held |
|---|---|
| Change registration options | The new options appear in registration details. The attendee receives confirmation. For guest changes, the hold notice goes to the guest or host who initiated the change. |
| Attendee Pay Now | The attendee sees the review message and receives confirmation and the hold notice. |
| Organizer Pay By Credit Card | The organizer sees the review message. The attendee receives confirmation and the hold notice. |
| Registration manager paying for one attendee | The selected attendee receives confirmation and the hold notice. The manager receives an update. Check the other group members' balances. |
| Registration manager paying for a batch | The manager receives the batch summary and hold notice. Match the transaction amount to the included attendees' balances. |
| Touchless Check In | The screen directs the attendee to an attendant. Verify check-in history and the attendee's confirmation and hold notice. |
| Door attendant mode | The app reports the hold and stays on the payment-entry screen. Verify check-in history and the attendee's confirmation and hold notice. |

## QA checkpoints

- **Sandbox setup.** Use a paid event with alternate payment enabled, two registration options that can be selected together, and a registration type that allows guests. In the ticket's sandbox configuration, ZIP `12345` exercises approval and `46204` triggers review. Use a fresh registration for each run.
- **New registrations.** Exercise individual, group, and guest checkout. Verify pending-registration email delivery and the separate hold notice to the first attendee or designated registration manager. For a guest added after checkout, verify the guest and host notifications, then test approval and denial on separate guests.
- **Organizer email.** The event link opens the correct Event Details. A newly pending registration also has a link to Registrations – Pending for approval or denial. The payment-update link opens Registrations – Completed.
- **Duplicate payment.** After a hold, refresh the confirmation page and reopen Manage Registration. Compare transaction count, registration count, and balance. Check that a pending host or guest has no payment action there.
- **Failure and setup controls.** Exercise a genuine decline and a held Send Test Transaction. The latter should direct the organizer to review the transaction in Authorize.Net.

These are expected outcomes for QA execution. The November 11 ticket decision limits the registration status change to newly added registrations. [PR 4992](https://dev.azure.com/jollytechnologies/Eventleaf/_git/Eventleaf/pullrequest/4992)
