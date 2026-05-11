# Is anyone consistently scoring 44+, or is it all variance?

- Source: Kaggle Discussion (AI Mathematical Olympiad - Progress Prize 3)
- Topic author: Utkarsh Sharma · 140th in this Competition
- Note: Some replies were marked "This comment has been deleted" in the capture; they are omitted below. Relative times normalized approximately using reference date 2026/04/12.

---

**Utkarsh Sharma** (Topic Author, 140th) — Posted 6 days ago

Is anyone consistently scoring 44+, or is it all variance?

Genuine question from someone deep in the trenches. I've been running experiments and my scores swing between 34-39 depending on the run, with the same notebook sometimes scoring 5 points apart.

What I've tried:

Simple prompts (3-line) with weighted entropy voting - my best (~39)  
GRPO fine-tuning on CrystalMath - ran into MXFP4 quantization issues, weight deltas get rounded away. Score didn't improve  
Multi-temperature voting, extra wave attempts on contested problems, P(True) verification, Python-depth weighting - all caused regression when combined

My questions for the community:

Has anyone achieved a stable score of 44+ across multiple submissions (not a one-time lucky run)?  
If so, what's fundamentally different about your approach? Different model? RL training that actually worked? A voting/selection method beyond standard majority voting?  
For those who tried fine-tuning: did anyone successfully get past the MXFP4 quantization barrier where small LoRA deltas get rounded to zero? And did it actually improve your score?

Would love to hear what's actually working for people. Happy to share specifics of my pipeline too if it helps.

---

**Dingrong Xue** — 1383rd — Posted 6 days ago

Hitting a stable 44+ is definitely enough to make a serious run for the prize pool. That said, with the crazy variance everyone is dealing with, I genuinely believe that if you can just stabilize between 40-42 without even touching fine-tuning, you're already in a very solid position to fight for a medal.

---

**Utkarsh Sharma** (Topic Author, 140th) — Posted a day ago

I want to fight for the prize pool :)

---

**sambhav dixit** — 1472nd — Posted 2 hours ago

dude , you are 140th in the competition rn , so you must be doing something extremely right . Are you consistently getting a score of 43 on the public lb ? i am currently consitenly getting 40 , trying to understand if your consistently getting to 43 rn ?

---

**Utkarsh Sharma** (Topic Author, 140th) — Posted an hour ago

Hey, appreciate it 😄

I'm not consistently at 43 - there's still quite a bit of variance. Most of my runs land in the low 40s, and occasionally they spike higher. So honestly, pretty similar to what you're seeing at 40, just with a bit of variance luck on top.

I wouldn't say I've "cracked" 43 in a stable way yet.

From what I can tell, getting from ~40 to low 40s is doable, but making 44+ consistent is the real challenge.

If you're consistently at 40, you're definitely in a strong spot.

---

**Utkarsh Sharma** (Topic Author, 140th) — Posted 6 days ago

Appreciate all the perspectives here - this is helpful context.

I get the "late-stage = less sharing" norm, especially for a long comp like this. Totally fair that people who've put in months don't want to just dump high-scoring notebooks. At the same time, I'm not really looking for copy-paste solutions - more trying to understand what direction actually breaks the 40–42 plateau in a repeatable way.

Right now it feels like:

Most approaches cluster in the high 30s / low 40s  
Variance is still pretty dominant (at least in my runs)  
A lot of "fancier" additions (multi-stage voting, P(True), etc.) don't compose well and often regress  

So the core thing I'm trying to sanity check is: Is 44+ coming from something fundamentally different (model / training / eval strategy), or just extremely well-tuned versions of the same pipelines + some variance?

Also interesting point about stabilizing 40–42 being "good enough" - that kind of aligns with what I'm seeing. The jump beyond that feels discontinuous, not incremental.

If people are open to sharing at a high level (no need for secrets), I'd especially be curious about:

Whether anyone has reduced variance meaningfully (not just improved mean)  
If fine-tuning actually moved the needle for them vs inference-time tricks  
Any selection strategy beyond majority voting that consistently helped  

Happy to trade notes in DMs too - I've burned quite a few cycles on failed ideas here, so at least I can share what didn't work 😄

---

**@kaggleqrdl** — 696th — Posted 5 days ago

Can't trade notes in DMs, that is strictly against the rules. Need to be teamed to do that.

d. Private Sharing. No private sharing outside of Teams. Privately sharing code or data outside of Teams is not permitted. It's okay to share code if made available to all Participants on the forums.

As for your observations above, one thing to keep in mind is that there is a very weird dynamic in this contest in that you need to get to 47 on the public in order to qualify for the big money. It may have encouraged people to do certain things.

---

**Utkarsh Sharma** (Topic Author, 140th) — Posted 5 days ago

@kaggleqrdl Thanks for pointing this rule out.

---

**@kaggleqrdl** — 696th — Posted 6 days ago

At this point in the comp (days from end), etiquette is that major sharing is generally frowned upon. Which given the 4 month length of this competition, it seems reasonable. For people who were serious, they came and started early and that was the time to share and share alike.

That said, there are no rules against it. Just tribal culture.

---

**Chew Kok Wah** — 61st — Posted 6 days ago

Not really. Only high scoring notebook sharing is frowned upon, not idea sharing.

---

**@kaggleqrdl** — 696th — Posted 6 days ago

Kaggle disables and forbids notebook sharing in the last week of a comp. That is a rule, not just etiquette.

People who've invested long term significant effort aren't thrilled with giving away big ideas to late arrivals.

As someone who has been on Kaggle for many years and participated in one way or another in dozens of comps, I have seen many grandmasters complain about this, so I can attest. I am somewhat ambivalent, personally, but for this 4 month comp I think there is a reasonable concern.

That said, there is nothing to keep you from sharing if that is what you want to do. I personally have 40+ posts in this competition where I shared what I could and spent significant analysis time on finding clean data. I had hoped this would prompt others to do likewise, but sadly, they have not and it has been difficult to find good math problems. At least we got some good notebooks!

---

**@kaggleqrdl** — 696th — Posted 5 days ago

It helps, and is appreciated, but the problem we are all faced with is diverse problems that stump the model and yet are carefully vetted for a correct answer. I have yet to see a data set that did the latter. It's a hard thing to solve. Those problems are going to be hard and they need many expert eyes on it to vet it.

_(Thread capture included nested "This comment has been deleted" placeholders; omitted here.)_

---

**Utkarsh Sharma** (Topic Author, 140th) — Posted 39 minutes ago

Also, one thing I've been noticing from the leaderboard history (courtesy: @huikang - https://aimo.huikang.dev/leaderboard) - the FishMath🐠 team seems to be doing something quite different.

They're hitting strong scores even with noticeably lower runtimes compared to most other teams (who are often maxing out the full ~5h). That feels pretty non-trivial given how much people rely on long sampling / multiple passes.

Curious if anyone has thoughts on what kind of approach might lead to that kind of efficiency? Is it more about stronger single-pass reasoning / better selection, or something fundamentally different in how they're structuring inference?

---

_End of captured thread (deleted comments not reproduced)._
