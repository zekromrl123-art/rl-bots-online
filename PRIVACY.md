# Privacy

RL Bots Online (called RL Career Online until 27 Nov 2026) is a fan project run by one person, [zekromrl123-art](https://github.com/zekromrl123-art). This
page says what the project's relay (a server in Stockholm, Sweden) keeps about you, and how to have it erased.
There is no account: no email, no password, no payment.

## What the relay keeps

| What | Why | How long |
|---|---|---|
| The player name you chose, your region, your friends list and party, the servers you host or join | To list servers and show who is online | In memory while your app is open; forgotten when you close it or the relay restarts |
| Your profile photo, if you set one (80 x 80 pixels) | Shown to the other players next to your name | In memory only; forgotten when the relay restarts (your app sends it again) |
| Your ratings and ranks, rated matches, XP, level, challenges, titles and tournament wins | Ranked, leaderboards, titles | On the relay's disk, for the beta, unless you ask for them to be erased |
| A tournament's bracket: its teams' names and scores | Tournaments | On the relay's disk until two hours after your team's tournament is over |
| Your internet address | To carry your games | Only while you play. The relay's log shows it half hidden (81.\*\*\*.\*\*\*.12) |

- **Direct connection** (on by default, Settings): the host of a server and each of its guests exchange their
  games directly, so each can see the other's internet address, as in any game played peer to peer. Guests do
  not see each other's. Turn it off and everything goes through the relay: players only see the relay's address.
- **Your name and photo are seen by the other players**: in the server list, in matches, in leaderboards.
- **On your PC** the app keeps your profile, your settings and its logs in `%LOCALAPPDATA%\RL Career Online` (the folder keeps the app's first name).
  Nothing of it leaves your PC, except the zip you choose to attach to a bug report (the app's logs of the last 7
  days and its version, with your Windows user name taken out). Bug reports are public on GitHub.
- The app does not read your game's files, your Steam or Epic account, or any other file of your PC.

## Erasing what the relay keeps

Open an issue with the [Erase my data](https://github.com/zekromrl123-art/rl-career-online/issues/new?template=erase_my_data.yml)
form. Once we can tell the name is yours, your ratings, ranks, XP, level, challenges, titles and tournament wins
are erased from the relay for good, usually within a few days. If you play again, you start afresh. The rest of
the list above is forgotten by itself.

## Photos and names reported

A reported photo found unfit is blocked by hand: the relay no longer keeps it nor shows it, and refuses that
player's next photos.

## Questions

Open an issue: [github.com/zekromrl123-art/rl-career-online/issues](https://github.com/zekromrl123-art/rl-career-online/issues).
