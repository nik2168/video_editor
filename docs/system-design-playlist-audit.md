# System design playlists vs our syllabus: coverage audit

- **Built:** 2026-10-21. Syllabus: [system-design-syllabus.md](system-design-syllabus.md)

## Context
The user asked how much the popular and latest YouTube system design playlists overlap with each other and with the topics FAANG interviews actually ask. The reference is `docs/system-design-syllabus.md`: Core 31 topics = 11 concepts + 14 classic problems + 6 GenAI problems. Each problem has a PracHub frequency score (how many of 11 question banks list it). Three research agents pulled the exact video list of every playlist from YouTube on 2026-10-21; the Tech Dummies list came from a Wayback Machine copy because the playlist is no longer public. Each video was mapped to a syllabus key **from its title only**, so the percentages are ±1 topic.


## Metrics
- **Core %:** share of the 31 Core topics with at least one dedicated video.
- **FAANG-weighted:** coverage of the classic problems weighted by PracHub frequency (total = 118 points; URL shortener = 11, News feed = 10, ...).
- **On-syllabus %:** share of the playlist's own videos that map to any Core topic. The rest is internals, DevOps, auth, career talk, etc.

## 1. Coverage per playlist
| Playlist | Videos | Latest upload | Core /31 | Concepts /11 | Problems /14 | FAANG-weighted | On-syllabus |
|---|---|---|---|---|---|---|---|
| Hello Interview (Walkthroughs + Deep Dives + Basics) | 41 | 2026-06 | **21 (68%)** | 11 | 10 | **74%** | 73% |
| Exponent / Aced: SD Interview Prep | 43 | 2025-10 | **21 (68%)** | 10 | 10 (+ChatGPT) | 70% | 74% |
| Tech Dummies: System Design (no longer public; 6 videos private) | 30 | 2020 | 20 (65%) | 8 | **12** | **86%** | 77% |
| designKarle: 10 h course + HLD playlist (Hinglish) | 20 ch + 16 | 2026-02 | 19 (61%) | 9 | 8 | 60% | ~85% |
| ByteByteGo (SD Interview + Fundamentals) | 124 | 2026-10 | 18 (58%) | **11** | 7 | 53% | 41% |
| Arpit Bhayani: System Design | 122 | 2026-09 | 18 (58%) | 11 | 7 (case studies) | 47% | 46% |
| Shrayansh Jain: HLD Basics → Advanced (Hindi) | 42 | 2025-08 | 14 (45%) | 9 | 5 | 36% | 62% |
| Gaurav Sen: System Design | 26 | 2024-07 | 13 (42%) | 10 | 3 | 25% | 81% |
| Engineering Digest: SD in Hindi | 38 | 2026-10 | 9 (29%) | 7 | 2 | 16% | 50% |
| Piyush Garg: System Design (Hindi) | 14 | 2026-04 | 7 (23%) | 4 | 3 | 21% | 50% |
| Harshita Verma: SD for Beginners (2 parts, no playlist) | 2 | 2026-09 | 6 (19%) | 5 | 0 | ~0% | 100% (overview) |
| Coder Army / Code With Aryan / designKarle LLD | 40 / 44 / 12 h | 2025–26 | 0 (LLD only) | n/a | n/a | n/a | n/a |

Notes:
- Coder Army's HLD course has only 3 videos so far, all members-only.
- ByteByteGo's separate AI playlist adds C26 (ChatGPT) and C30 (agents).

## 2. Overlap between playlists (Jaccard similarity on Core topics)
| | GS | BBG | HI | EX | TD | AB | ED | SJ | DK |
|---|---|---|---|---|---|---|---|---|---|
| **GS** Gaurav | – | 63 | 62 | 55 | 43 | 55 | 47 | 50 | 68 |
| **BBG** ByteByteGo | | – | **86** | 70 | 65 | 64 | 42 | 68 | 85 |
| **HI** Hello Interview | | | – | 75 | 78 | 63 | 43 | 67 | **90** |
| **EX** Exponent | | | | – | 64 | 56 | **25** | 52 | 74 |
| **TD** Tech Dummies | | | | | – | 52 | 32 | 48 | 70 |
| **AB** Arpit | | | | | | – | 42 | 52 | 61 |
| **ED** Eng. Digest | | | | | | | – | 44 | 40 |
| **SJ** Shrayansh | | | | | | | | – | 74 |

- **Average pairwise overlap is about 60%.** Nearly all of it comes from the concepts, where the overlap is about 90%; the differences are in which problems each playlist does.
- **Most similar:** Hello Interview and designKarle (90%), and Hello Interview and ByteByteGo (86%). ByteByteGo's topic set sits entirely inside Hello Interview's.
- **Most different:** Exponent and Engineering Digest (25%). Exponent is mostly problems; Engineering Digest is mostly concepts.
- **Most unique:** Arpit (engineering-blog case studies plus Redis/DB internals; about 54% of his videos are off-syllabus) and Exponent (the only ones to do Google Docs, payments and ChatGPT as mock interviews).

## 3. Which topics are saturated and which are open (number of the 9 main HLD sources covering each)
| Coverage | Topics |
|---|---|
| **9/9:** everyone | C6 replication + sharding, C8 API + real-time, C19 CAP |
| **8/9** | C2 caching, C3 framework, C5 SQL/NoSQL, C10 CDN/blob, C14 queues/Kafka |
| **7/9** | C1 rate limiter, C9 WhatsApp, C11 YouTube/Netflix, C17 consistent hashing, C18 KV store, C20 geo index, C22 contention |
| **5–6/9** | C4 URL shortener (6), C7 news feed (5), C21 Uber (5), C23 Ticketmaster (5) |
| **4/9** | C12 Dropbox, C16 web crawler |
| **1–2/9: open** | **C13 Typeahead (2; PracHub 9/11!)**, **C15 Notification system (1; 7/11)**, C24 Payments (2), C25 Google Docs (2), C26 ChatGPT (1) |
| **0/9: nobody** | **C27 GPU batch inference, C28 LLM gateway, C29 RAG, C30 AI agent (ByteByteGo explainer only), C31 voice agent** |

- **All playlists combined:** 26 of 31 Core topics (84%). The 5 missing topics are all GenAI.
- **No single playlist covers more than 68%.** The best two, Hello Interview and Exponent, together reach 25/31 (81%).

## 4. Takeaways for our series
1. **Concept episodes (#3, #5, #6, #8, #14, #17, #19) are saturated.** About 8 of 9 channels already have them. To compete, they need our animated angle and ties to real incidents, not more coverage.
2. **Best open problems:** Typeahead (PracHub 9/11, and only 2018-era or case-study versions exist), Notification system (7/11), Payments, Google Docs. Consider moving #13 and #15 earlier.
3. **GenAI #26–31 is completely open.** Nobody, English or Hindi, has interview-style designs for them. This is the clearest gap; a GenAI mini-season could run right after #4.
4. **Freshness:** Tech Dummies (best FAANG weighting) and Gaurav Sen are stale (2018–2024). Hello Interview is the only fresh, interview-format competitor.

## Playlist links

- [Gaurav Sen](https://www.youtube.com/playlist?list=PLMCXHnjXnTnvo6alSjVkgxV-VH6EPyvoX)
- [ByteByteGo: SD Interview](https://www.youtube.com/playlist?list=PLCRMIe5FDPseVvwzRiCQBmNOVUIZSSkP8)
- [ByteByteGo: SD Fundamentals](https://www.youtube.com/playlist?list=PLCRMIe5FDPsd0gVs500xeOewfySTsmEjf)
- [Hello Interview: Walkthroughs](https://www.youtube.com/playlist?list=PL5q3E8eRUieWtYLmRU3z94-vGRcwKr9tM)
- [Hello Interview: Deep Dives](https://www.youtube.com/playlist?list=PL5q3E8eRUieUHnsz0rh0W6AzwdVJBwEK6)
- [Hello Interview: Basics](https://www.youtube.com/playlist?list=PL5q3E8eRUieVFeK1oLahJ8KONkAxDpqk2)
- [Exponent / Aced](https://www.youtube.com/playlist?list=PLrtCHHeadkHp92TyPt1Fj452_VGLipJnL)
- [Tech Dummies (not public; use the Wayback Machine)](https://www.youtube.com/playlist?list=PLkQkbY7JNJuBoTemzQfjym0sqbOHt5fnV)
- [Arpit Bhayani](https://www.youtube.com/playlist?list=PLsdq-3Z1EPT27BuTnJ_trF7BsaTpYLqst)
- [Engineering Digest (Hindi)](https://www.youtube.com/playlist?list=PLA3GkZPtsafZdyC5iucNM_uhqGJ5yFNUM)
- [Shrayansh Jain HLD (Hindi)](https://www.youtube.com/playlist?list=PL6W8uoQQ2c63W58rpNFDwdrBnq5G3EfT7)
- [designKarle HLD (Hinglish)](https://www.youtube.com/playlist?list=PLhNPruYZ0mVOMlNhi1XwNmxZ-5RAPFY5F)
- [Piyush Garg (Hindi)](https://www.youtube.com/playlist?list=PLinedj3B30sBlBWRox2V2tg9QJ2zr4M3o)
- [Coder Army LLD (Hindi)](https://www.youtube.com/playlist?list=PLQEaRBV9gAFvzp6XhcNFpk1WdOcyVo9qT)
- [Code With Aryan LLD (Hindi)](https://www.youtube.com/playlist?list=PLpxM6m39X_t-Rk9lZVVD4U6JycAAIIEDW)
- designKarle 10 h course (single video): https://www.youtube.com/watch?v=5XmZK5fls5w
