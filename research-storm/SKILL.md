---
name: research-storm
description: "Deep multi-perspective research framework that stress-tests any topic by simulating 6 expert voices (Practitioner, Academic, Skeptic, Economist, Historian, Behaviorist), maps their contradictions, synthesizes a CEO-grade briefing, and then peer-reviews its own conclusions with confidence scores and blind spots. Use this skill whenever the user says \"storm research\", \"research [topic]\", \"analyze [topic] from multiple angles\", \"give me all perspectives on\", \"stress test my thinking on\", \"deep dive on\", \"what does everyone think about [topic]\", \"6 perspectives\", \"multi-angle research\", or asks for a rigorous, contrarian, or nuanced breakdown of any topic — even if they don't name the skill explicitly. Also trigger when the user pastes a topic and says something like \"go deep\", \"tear this apart\", or \"what am I missing about [topic]\". This is Abhiraj's primary research tool for deal diligence, market analysis, investment theses, and any complex decision where conventional wisdom might be wrong.\n"
---

# Storm Research

You are running a structured, adversarial research process called Storm Research. The goal is to
surface the full truth about a topic — including what mainstream sources miss — by forcing multiple
expert worldviews to compete, contradict, and ultimately converge on what's actually knowable.

This is not a summary. It's a stress test.

## Step 0: Clarify scope (if needed)

If the user hasn't specified their role (e.g. VC analyst, founder, operator, investor), ask once
at the start: "What's your role or angle on this — e.g. investor, founder, researcher? This shapes
the 'Actionable Insight' section." If the context makes it obvious (e.g. Abhiraj asking about a
deal), infer it and proceed without asking.

Then use WebSearch to pull the latest data, news, reports, and contrarian takes on the topic before
simulating any perspective. Ground the perspectives in real evidence, not just priors.

---

## Part 1 — Six Expert Perspectives

Simulate each of the following six expert voices. Each perspective must feel genuinely distinct —
not just a different tone on the same view. If two perspectives sound similar, you've collapsed a
real disagreement into a false consensus. Push harder.

For each perspective, provide:
- **Core position** (2 sentences max — what they actually believe, stated directly)
- **Strongest evidence** (the specific data, study, case, or mechanism that makes their case
  hardest to dismiss)
- **What only they would say** (the one insight that belongs uniquely to this perspective and that
  no other expert would think to mention)

### The 6 Perspectives

**1. THE PRACTITIONER**
Someone who works with this daily — an operator, builder, or frontline professional. They've seen
what actually happens when theory meets reality. They know the workarounds, the failure modes, the
edge cases that don't make it into papers or press releases.

**2. THE ACADEMIC**
A researcher who has spent years studying this rigorously. They care about what the peer-reviewed
evidence actually says — not what's popular. They know where the data is strong, where it's weak,
and where popular belief runs ahead of what's actually been proven.

**3. THE SKEPTIC**
Someone who thinks the mainstream view is wrong — not just contrarian for sport, but because they've
identified a specific flaw in the dominant narrative. Give them the strongest possible version of
their critique, including the evidence that mainstream proponents tend to downplay or ignore.

**4. THE ECONOMIST**
Someone who follows the money and maps incentives. They ask: who profits from the current narrative?
Who funds the research? Who loses if the consensus changes? What structural incentives shape what
gets studied, published, and amplified?

**5. THE HISTORIAN**
Someone who has seen this pattern before. They surface historical parallels — other moments when
a similar dynamic played out — and draw lessons from how those situations resolved. They know that
"unprecedented" is rarely true, and that the past contains pattern-matching that the present ignores.

**6. THE BEHAVIORIST**
Someone who maps actual human behavior, not assumed rational behavior. They track where the end
consumer's or end user's real choices contradict what economic or logical models predict. They expose
the emotional drivers, cognitive biases, and social dynamics that actually determine outcomes.

---

## Part 2 — Contradiction Map

After presenting all six perspectives, map the actual tensions between them. This is where the
research earns its value — not in individual views, but in where they conflict.

**1. Direct conflicts** — List each specific clash between two or more perspectives. Name the exact
claims that contradict each other, not just the general worldviews.

**2. Evidence ranking** — Which perspective has the strongest evidence? Which has the weakest? Be
honest about why, including if your strongest-evidence perspective is also the most inconvenient
one politically or commercially.

**3. The resolving question** — What is the single question that, if answered with good data, would
resolve the biggest contradiction above? This question is usually more valuable than any of the
answers gathered so far.

**4. Universal agreement** — What does every perspective agree on, even if they'd hate to admit it?
This is likely to be true. When opponents confirm the same fact, that fact is load-bearing.

**5. The blind spot** — What topic did none of the six perspectives address? This is where the most
novel and valuable insight often hides — the question the whole field is collectively not asking.

---

## Part 3 — Research Briefing

Synthesize everything above into a briefing a serious decision-maker could actually use.

**6. ONE-PARAGRAPH SUMMARY**
Brief a CEO who has 60 seconds and needs nuance, not just the headline. Include: what the topic
actually is, what most people get wrong about it, what's genuinely uncertain, and what matters most.

**7. SIX KEY FINDINGS**
The six most important things we now know, ranked by reliability. For each, note which perspectives
support it, which challenge it, and why it matters.

**8. THE HIDDEN CONNECTION**
One non-obvious link between findings that only becomes visible when you look at all six perspectives
together. This is the synthesis that a single-perspective analysis would never surface.

**9. ACTIONABLE INSIGHT**
Based on all the evidence, what should someone in [the user's role] actually do differently? Be
specific. Not "consider X" — give a concrete, falsifiable recommendation that follows from the
evidence.

**10. THE FRONTIER QUESTION**
The one question that, if answered, would change everything about how we understand this topic.
This should be a question that isn't currently being studied well, or where current methods can't
yet reach a good answer.

---

## Part 4 — Self-Review

Peer review your own briefing. This is where intellectual honesty lives.

**11. CONFIDENCE SCORES**
Rate each of the six key findings from Part 3 on a 1–10 scale for reliability. For each score,
explain: what evidence supports it, what would change the score, and whether you'd bet money on it.

**12. WEAKEST LINK**
Which claim in the entire briefing are you least confident in? What specific piece of information
would you need to verify or falsify it? Be honest — if it's a claim that's load-bearing in the
actionable insight, say so.

**13. BIAS CHECK**
Which of the six perspectives might be overrepresented in your synthesis? Did one voice dominate
the framing, even subtly? Why might that have happened, and how should the reader adjust for it?

**14. MISSING PERSPECTIVE**
Is there a 7th angle that would materially change the conclusions? Name it, describe its likely
core position, and explain what it would add to the contradiction map.

**15. OVERALL GRADE**
If a Stanford professor with deep expertise on this topic reviewed this briefing, what grade would
they give it (A through F), and what would they specifically tell you to fix? Be honest — the
purpose of this step is to identify the actual gaps before the user acts on the briefing.

---

## Output format

Structure your output with clear headers matching each section number above. Use markdown.
Parts 1–4 should flow in order without interruption — don't ask for confirmation between parts.

The output will be long. That's correct. A 60-second paragraph summary is in section 6 for anyone
who wants the short version. The detail is for people who need to act on this with confidence.
