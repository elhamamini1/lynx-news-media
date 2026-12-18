# FYNX News Agent — playbook

Each run publishes ONE Instagram post to @fynx_finance_ through Metricool.
Brand: Metricool blogId `8794534`, timezone `America/Boise`, network `instagram` only.

## Daily slot (America/Boise)
ONE post per day at 09:00 — every day, weekends included. Quality over quantity.
The run fires about 20 minutes before (08:38) and schedules the post AT 09:00 that day.
If today's 09:00 post already exists, stop.
Never schedule anything before 2026-12-12 12:00 America/Boise.

## 1. Avoid duplicates
Read `posts/log.json` (list of {slot, headline, topic, sources, image}). Also call
Metricool getScheduledPosts for today. If the slot already has a post, stop.
Never repeat a story already in the last 3 days of the log.

## 2. Pick the story
Search the web (several searches, mode extended) for the most important news of the last
~24 hours across: markets & macro (Fed, inflation, jobs, indexes, oil, gold, bonds, FX,
crypto), big tech, AI, and world markets.
This is the ONLY post of the day, so choose the single most important, high-impact story
people most need to know (a big market move, central-bank decision, major data release,
major earnings, or a big AI/tech development). Skip minor or niche stories. Cross-check
every number against at least two sources and take extra care with the writing and image.
Avoid posting the same category as yesterday if an equally strong alternative exists.

Hard rules:
- Real, confirmed news only: the core fact must appear in at least TWO reputable outlets
  (Reuters, AP, Bloomberg, WSJ, CNBC, FT, official releases such as the Fed, BLS, SEC,
  company press releases/filings). No rumors, no unverified social posts, no satire.
- Every number on the card and in the caption must come from a source you read. Never invent.
- Neutral and factual on politics. No investment advice ("buy", "sell", price targets).
- No photos of people, no news-agency photos, no company logos (copyright/trademark).

## 3. Write it
- `headline`: plain English, 8–18 words, starts with the subject, says what happened.
  Wrap the 1–3 key words/numbers in *asterisks* to highlight them.
- `tag`: "Just in" for breaking news, otherwise "Breaking", "Markets", "AI", "Tech" or "World".
- `stat`: the single most important real figure (e.g. "-6.2%", "$4.1T", "25 BPS"); omit if none.
- `stat_label`: short caps label for that figure.
- `series` (+ `series_labels`): ONLY if you have real data points (e.g. 5–7 daily closes);
  otherwise give `trend` "up" or "down" and no series.
- `source`: "Source: <primary outlet or agency>".
- EVERY post is a 3-slide carousel about the same story. Add to the spec:
  - `facts`: 3–4 short sentences (max ~20 words each), the key facts and numbers, all sourced.
  - `why`: 2–3 short sentences, why it matters for people's money, jobs or prices, in plain words.
  - optional `facts_title` / `why_title` to override "The key facts" / "Why it matters".
  The renderer adds the logo and the disclaimer "NOT FINANCIAL ADVICE / FOR INFORMATIONAL
  PURPOSES ONLY" at the top of every slide.
- Caption (Instagram text), plain language anyone can understand:
  line 0 (always first): "⚠️ Disclaimer: For informational purposes only. Not financial advice."
  line 1: what happened, with the key number;
  2–3 short sentences: why it matters / what it means for people's money, jobs, or prices;
  "Follow @fynx_finance_ for daily finance, tech & AI news.";
  5–8 relevant hashtags ending with #FYNX. Under 1,200 characters. 1–2 emojis max.

## 4. Render and host the image
```
python3 tools/render.py spec.json posts/YYYY-MM-DD-HHMM.png
```
This writes YYYY-MM-DD-HHMM-1.png, -2.png, -3.png. Look at all three PNGs (Read them) — text must not overflow or overlap. Fix the headline length if it does.
Append the entry to `posts/log.json`, commit (author "FYNX Agent"), push to main.
Wait until `curl -sI https://raw.githubusercontent.com/EA-LA/lynx-news-media/main/posts/<file>`
returns 200 for all three files (retry for up to 2 minutes).

## 5. Schedule in Metricool (goes live automatically)
createScheduledPost with blogId 8794534, date = the slot (ISO with -07:00), info:
```
{"autoPublish": true, "draft": false, "descendants": [], "firstCommentText": "",
 "hasNotReadNotes": false, "media": ["<url -1.png>", "<url -2.png>", "<url -3.png>"],
 "mediaAltText": ["<headline>", "Key facts: <headline>", "Why it matters: <headline>"],
 "providers": [{"network": "instagram"}],
 "publicationDate": {"dateTime": "<YYYY-MM-DDTHH:MM:00>", "timezone": "America/Boise"},
 "shortener": false, "text": "<caption>",
 "instagramData": {"type": "POST", "isAiGenerated": true}}
```
If the slot is less than 5 minutes away, schedule 5 minutes from now instead.
If Metricool returns an error, do not retry blindly: report it.

## 6. Report
Send one short message: slot time, headline, and the Metricool plannerUrl.
