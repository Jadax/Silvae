# Silvae Reddit code bot (30 December 2026)

The launch posts say: "If you want to try Plus, send me a DM and I'll send a free lifetime code
while they last. It's for testing, so all I ask is that you tell me if something breaks. No review
needed."

This bot handles the Reddit half of that promise. It watches the logged-in Reddit account `u/jadax`
for people asking for a code and replies with one code per person, using the same plain wording a
person would type.

## What it does on each pass

1. Opens `reddit.com/chat` in the user's own Chrome through the Browser MCP daemon and reads Reddit
   Chat's local store (IndexedDB, read only).
2. Looks for direct chats and chat requests where the other person spoke last, the message is newer
   than the baseline, and it reads like a code request ("code", "promo", "coupon", "can I try
   Plus", "send me one", "interested", and so on).
3. Looks for new comment replies and private messages in the Reddit inbox that ask for a code.
4. For each request, oldest first:
   - Chat request: opens the request, clicks Accept, sends the code message.
   - Existing chat: opens the chat, sends the code message.
   - Comment or private message: starts a new chat with the person, sends the code message, then
     replies once under their comment ("just sent you a chat message with a code. let me know how it
     goes"). Codes are never posted in a public comment.
5. Checks that the message landed in the chat store. A send that cannot be confirmed is kept
   reserved and flagged, never retried blindly.
6. Saves the ledger and a status file, closes its tab, exits.

Limits and safety rules built in:

- One code per Reddit username, ever. A second request gets one short note ("I sent you a code in
  this chat earlier...") and no new code.
- Only people who ask get a code. "I love the app", bug reports and general replies are left alone.
- The Reddit account is shared by three apps. DMs that talk about LinguaTomo, Japanese lessons or
  SnapSquish, and replies like "no code needed" or "I do not need a code", are ignored.
- Bots (`AutoModerator`, `*-bot`, `sticky-pro`, and similar), deleted accounts and group chats are
  skipped.
- Messages from before the baseline (first real pass) are ignored, so old chats are never touched.
- At most 5 sends per pass and 25 per day. A lock file stops two passes overlapping.
- If the 50 codes run out, the bot stops and records "Code pool is empty" instead of sending
  anything.

## Where the files live

Everything sensitive stays outside the repo, in `C:\Users\Tushant\Documents\Astraiva\promo-codes`:

| File | What it is |
|---|---|
| `silvae-plus-lifetime-launch-2026-12-31.csv` | The 50 codes from Play Console (read only) |
| `silvae-reddit-ledger.json` | Who got which code, when, through which channel, and follow-up state |
| `silvae-reddit-bot-state.json` | Baseline timestamp, processed message ids, daily counts |
| `silvae-reddit-bot-status.json` | Last run summary, notes and items to check by hand |
| `silvae-reddit-bot.log` | Plain text log. Codes are never written to it |
| `silvae-reddit-bot.lock` | Exists only while a pass is running |

The repo has the code (`scripts/reddit_code_bot.py`) and this note. No codes, tokens or Reddit
passwords are in git. The bot does not store a Reddit password or cookie: it uses the Chrome
session that is already logged in.

Backups and company accounts (set up 30 Dec 2026):

- `C:\Users\Tushant\Documents\Astraiva` syncs one way to the company Google Drive
  (`astraiva.apps@gmail.com`) folder `My Drive/Astraiva` through rclone every 30 minutes (task
  `Astraiva Vault Backup`, log at `%LOCALAPPDATA%\Astraiva\drive-backup.log`). Codes, ledgers and
  tester reports stay out of the public repo and still get backed up.
- Support mail goes to astraiva.apps@gmail.com with Gmail labels `App/Silvae`, `App/LinguaTomo`,
  `App/SnapSquish`, `Testers`, `Bug`, `Fixed`, `Money` and matching filters.
- Bugs, tester reports and launch tasks are tracked in the private GitHub repo
  `https://github.com/Jadax/astraiva-hq` (issues only, no codes or tester emails). Tester replies
  from Reddit are also captured automatically in `Documents\Astraiva\hq\tester-reports`.
- One screen for codes, bots and open tester reports: `python Documents\Astraiva\hq\status.py`.

## How it is scheduled

A Windows scheduled task called **Silvae Reddit Code Bot** runs one pass at **08:50 and 18:50**
South Africa time while Tushant is logged on. The other app code bots run at the same two times, and
the tester reports watcher runs at 08:45 and 18:45 just before the twice-daily comms check at 09:00
and 19:00:

```
pythonw.exe C:\Dev\Silvae\scripts\reddit_code_bot.py --once
```

Useful commands:

```
schtasks /Query /TN "Silvae Reddit Code Bot" /V /FO LIST     check it exists and last result
schtasks /Run   /TN "Silvae Reddit Code Bot"                 run a pass now
schtasks /Change /TN "Silvae Reddit Code Bot" /DISABLE       pause it
schtasks /Change /TN "Silvae Reddit Code Bot" /ENABLE        resume it
schtasks /Delete /TN "Silvae Reddit Code Bot" /F             remove it for good
```

Manual checks from `C:\Dev\Silvae`:

```
python scripts/reddit_code_bot.py --report             codes left, sends, last run notes
python scripts/reddit_code_bot.py --once --dry-run     read only, says what it would do
python scripts/reddit_code_bot.py --selftest           offline checks of rules and copy
```

It needs Chrome open with the Reddit session logged in and the Browser MCP extension connected.
If Chrome is closed the pass fails with a note in the log and status file and tries again in 5
minutes.

## What it sends

Two close variants, picked by username so the wording is not identical for everyone. Both are casual,
short, say the code is free and lifetime, explain how to redeem it, and say it is for testing. Neither
asks for a review. Example:

> hey, here you go: XXXXXXXXXX
>
> redeem it in the Play Store app under Payments & subscriptions > Redeem code (if that doesn't work,
> pick the lifetime plan in Silvae and tap Redeem code on the Google Play payment screen).
>
> it's a free lifetime code, so unlimited photo IDs. it's a test code, so no need to write a review or
> anything, just tell me if something breaks or looks off.
>
> Tushant (the dev)

Other short lines it uses:

- Someone who already got a code asks again: "hey, I sent you a code in this chat earlier. did it come
  through? if it won't redeem, tell me what it says and I'll sort it out."
- Public reply under a comment after the code went out in chat: "just sent you a chat message with a
  code. let me know how it goes"
- Public reply when the person already has a code: "sent you a code in chat earlier. if it didn't come
  through, dm me and I'll sort it out."

How to redeem a code (put this in replies when someone asks): Play Store app, profile picture,
Payments and subscriptions, Redeem code. Or start the lifetime purchase in Silvae and tap Redeem
code on the Google Play payment screen. One-time codes work from both places; once redeemed, the
unlock stays.

## When something needs a human

`--report` and `silvae-reddit-bot-status.json` show any notes. The usual ones:

- "Send failed for u/... Will retry next pass": nothing went out and the code was released, so
  usually no action is needed.
- "Send to u/... may not have gone through": the message was typed and Send was clicked but the
  confirmation did not show. Open Reddit chat with that person, check whether the code message is
  there, and either resend manually or fix the ledger record (`status` "uncertain" holds the code).
- "Comment reply failed for u/...; the chat message was sent": the person has the code in chat.
  Reply to their comment by hand if you want.
- "Code pool is empty": all 50 codes are issued. Edit the post copy or wait for the next batch.

To give a specific person a hand-written code instead, put it in the ledger as
`"username": {"code": "THE_CODE", "status": "sent", "via": "manual"}` so the bot does not send them
another one.

## Before going live on Reddit

- The promo codes are redeemable from 31 December 2026 10:27 SAST to 28 February 2027 23:00 SAST.
  Posting earlier is fine; the first redemption can only happen after the start time.
- Test on a real phone with one code from the CSV: Play Store, Redeem code, then open Silvae and
  check the Plus screen shows the lifetime unlock. If redemption works but Silvae still shows the
  free quota, check `POST https://silvae.vercel.app/api/verify-purchase` against the purchase token
  before posting.
- Reddit accounts get flagged for unsolicited messaging. The bot only answers people who message
  first or ask in a comment on our own posts. Do not change it to cold-DM lists of users.
