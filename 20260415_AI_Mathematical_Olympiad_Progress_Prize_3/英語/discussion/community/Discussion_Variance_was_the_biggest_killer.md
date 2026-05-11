# Variance was the biggest killer

- Category: `community`
- Posted: ~`2026/04/13 UTC` (OP `JUST A CAR`, ~“a day ago”)
- Latest comment: ~`2026/04/14 UTC` (`@kaggleqrdl`, ~“10 hours ago”)
- Topic author: `JUST A CAR` (`827th`)

---

## Original thread (as provided)

**Topic:** Variance was the biggest killer

**JUST A CAR** · 827th in this Competition · Posted a day ago

Variance was the biggest killer

Having working on this, the instability has been straight up brutal.

The order of the problems being served severely influence the scores.

The same notebook without any changes, can have up to 5 point differences in different public set runs.

I feel like the ones who managed to mitigate this through some sort of advanced budgeting techniques or other techniques probably doing well

---

**@kaggleqrdl** · 707th in this Competition · Posted a day ago

You can do fancy stuff, but it won't beat a notebook that just makes hard assumptions and gets lucky.

If the hosts manually distributed the private problems by difficulty (as suggested), it would reduce some luck factor.

But they said random, which would mean they are lying. I dunno which is worse.

Maaaybe someone figured out how to estimate problem difficulty. I looked into that a fair amount, but there's quite a lot of opportunity for that to go awry and very hard to cross validate without a substantial dataset. It's really a contest all of its own. If the winner wins via problem estimation, that would be an ideal outcome, though seems a little orthogonal to the point of all this and you're just solving a very quirky aspect of the contest. I'll be pleasantly surprised though. At least we get something out of this long contest.

The other problem with budgeting is really, you probably need a very sophisticated harness to take advantage of it. If gpt-oss-120b isn't solving it in 15 minutes, it probably isn't going to solve it.

But the problem with complicated harness is that it makes problem difficulty estimation a moving target. You're estimating some cross product of harness X dataset and the chances of overfitting are very large if you want to get any real utility from it.

That said, a sophisticated harness that can solve more complicated problems faster will be a winner for sure. Fine tuning, maybe, but I dunno about that. Maybe there is some super model out there that didn't go public enough.

---

**JUST A CAR** (Topic Author) · Posted a day ago · 827th in this Competition

I agree on problem difficulty part.

I tried looking into it but as you said it is a whole another rabbit hole itself

Naively classifying by domains didn't work

As you mentioned if it won't solve it in 15 mins it probably won't. One problem with the model from I have seen is that, it is always trying to bruteforce no matter how ridiculous it looks.

Getting itself timed out and waste all of your compute and give you NA in return.

Looking forward to seeing how top teams handle it anyways

---

**Simon Frieder** · Competition Host · Posted 12 hours ago

(Quoting @kaggleqrdl:)

> If the hosts manually distributed the private problems by difficulty (as suggested), it would reduce some luck factor. But they said random, which would mean they are lying. I dunno which is worse.

Not sure what the issue is: the distribution of the datasets underlying the public vs private LB is approximately similar both in terms of difficulty and domain choice. Otherwise, the private LB would test something else than the public LB does.

Considering the various posts that complain about instability, I am wondering if quite a number of contestants seem to not have followed incentives to ensure their models are stable, and only optimized max performance, and treats the fact that similar models have variance as an issue with the competition rather than an issue with the model that a good harness should fix (e.g. the AIMO1 winning model was extremely stable). Given that the private LB runs twice, instability will be penalized.

(Quoting @kaggleqrdl:)

> Maaaybe someone figured out how to estimate problem difficulty

I think there is some confusion about the concept of problem difficulty, as there isn't one a prior notion one could use to, say, rank problems. If one tries to define problem difficulty based on LLM solve rate counts, different LLMs will produce different problem difficulty rankings, making it impossible to fix one ranking as the "correct" one. If one attempts to define difficulty solely intrinsically, based only on the problem itself, one runs into the issue that there are no good, clear ways to define difficulty.

If one instead uses human assessment, one introduces a small amount of subjectivity, but this avoids the issue where some LLMs find some problems hard that humans would find easy. This notion is also the most straightforward from a mathematical point of view, as IMO problems also have an approximate notion of (relative) difficulty, and there is a gap in terms of how hard a problem in a national Olympiad vs IMO is. This is also a way to ensure that difficulty is approximately reproducible across trained humans. We specify the difficulty bands of our problems in the Overview.

---

**@kaggleqrdl** · 707th in this Competition · Posted 10 hours ago

(Quoting Simon Frieder:)

> Not sure what the issue is: the distribution of the datasets underlying the public vs private LB is approximately similar both in terms of difficulty and domain choice. Otherwise, the private LB would test something else than the public LB does.

Ideally, you could allocate 20 minutes or more to the very hard problems, rather than say a flat max 15 minutes for every question.

And note that if it was truly random order, there was some possibility that all of the hard cases could have come in the first half or in the latter half, and the shape of your time budgeting premium curve would be very critical. True randomness doesn't guarantee even order distribution.

(Quoting Simon Frieder:)

> I think there is some confusion about the concept of problem difficulty, as there isn't one a prior notion one could use to, say, rank problems

This is false and I ran extensive tests and there is pretty good literature on this.

You definitely can absolutely roughly rank questions by how hard they are and whether gpt-oss-120b is more or less likely to solve them. These difficulty estimates are at least partly extrinsic to the model, afaict, and roughly translate to other models (though not sure why this matters for this comp). I posted early in the comp showing how this is done and how accurate it is.

However, I agree there are problems with difficulty estimation as I mentioned above (the moving target, the danger in overfitting). And I would agree that it is somewhat 'rough' which also undermines its benefit.

There is also the baseline of 40 questions that it can answer which it might mess with. If it ain't broke, don't fix it.

The other problem with difficulty estimation is that it doesn't make your notebook smarter at solving math problems in isolation. Just a more reliable model for this 1 question at a time comps and someone who made assumptions and gets lucky can beat it.

So while you have a superior and more stable model, it could end up inferior for the comp due to luck. This happens in every single kaggle comp and partly why a lot of people in industry don't take kaggle too seriously (probing, which this comp dealt with nicely and why i paid attention, is another huge issue).

Just because a model can benchmax doesn't mean it's good in the general case.

One way to fix this on kaggle would be take cross validation more seriously as a metric for winning, but gambling makes kaggle more fun I guess..

---

## Source notes

- Relative timestamps from the Kaggle UI were normalized approximately to `2026/04/13 UTC` and `2026/04/14 UTC` based on the conversation capture date (`2026/04/14`).
