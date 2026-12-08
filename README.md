# Mind in the Loop

**AI that gets the work done and leaves you sharper than it found you.**

"Human in the loop" was meant to keep people accountable for what AI produces. In practice it often keeps a person *present* without keeping them *thinking*:
- Reviewers approve AI-written pull requests they never read.
- Lawyers have filed briefs citing court cases an AI invented [12].
- A safety driver's attention drifted while the automation drove [14].

Back in 1983 Bainbridge named the irony: the better automation works, the less practice its human overseer gets, and the less able they are to step in when it fails [11].

There is a slower risk too. Handing our thinking to AI pays off today, so it is fast becoming the default. In one study of 319 knowledge workers, more confidence in AI went with less critical thinking [13]. Skills that go unused fade.

**Mind in the Loop asks for more than presence. The loop needs a mind that stays engaged in the work and grows from it.** The goal is not less AI. It is AI used so that people think better with it than they would without it.

## The idea

Every piece of work with an AI has two outputs: the **work itself**, and a **change in the person who did it**. That change can be growth or erosion. Mind in the Loop designs for both at once, and it never trades delivery quality for coaching.

Three ideas carry it:

**1. Read the thinking from the text.** Your questions, your framings, your reasons, where you push back and what you revise all leave a written trace. The framework reads that trace and never your head. It credits you only with what *you* wrote. AI text is never your evidence, however good it is.

**2. The AI as a partner who asks for the reasoning.** The AI is not an intern that only executes, nor a teacher that withholds. It does real work. At the decisions that matter it asks what a good business partner would ask before co-signing: *why this option? what are we assuming? what would change your mind?* You always decide. The AI never blocks or holds back work.

**3. No zombies in the loop.** The more AI automates, the more each remaining human–AI interaction matters, because it is where a person's mind gets exercised at all. When the framework sees you accepting everything for a kind of work, it doesn't leave you there. It proposes one of two exits:
- **Delegate.** The outcomes held without you, so let the AI own that work and spend your attention where it still counts.
- **Re-engage.** The work still needs a mind, so bring yours back.

A rubber stamp is worse than either: it costs your attention, adds no judgment, and puts your name on work no one judged. As long as people and AI work together, their interaction should challenge the person and build a better mind.

## Grounded in cognitive science

The framework assembles established research; it doesn't invent its own theory of mind.

| What the framework uses | Where it comes from |
| --- | --- |
| Cognition is spread across people and tools; a capable system can hold people who are not learning | Hutchins, *Cognition in the Wild* [2] |
| Six operations of thinking at work: frame, reason, judge, decide, create, monitor | Holyoak & Morrison, *Handbook of Thinking and Reasoning* [3] |
| Reading how well ideas connect | Biggs & Collis, SOLO taxonomy [5] |
| Reading how well claims are justified, plus steelmanning and updating | Toulmin, *The Uses of Argument* [6] |
| Learning through surprise and reflection | Schön, *The Reflective Practitioner* [4] |
| Turning tacit know-how into words, and back into practice | Polanyi [1]; Nonaka & Takeuchi [7]; Klein's Critical Decision Method [8] |
| Work quality and personal growth as twin outputs | Hackman, *Leading Teams* [10] |

The evidence on AI use points to one rule: **AI erodes the mind when it takes over generating, explaining and judging, and develops it when those stay with the person.**
- A tutor that gave answers raised practice scores but cut later exam scores by 17%; one that gave hints did not [15].
- Developers who asked AI *why* learned a new library; those who only delegated to it did not [16].
- Asking for a person's judgment *before* showing the AI's reduced overreliance [18].
- Better AI made experienced recruiters "fall asleep at the wheel" [19].

The steering itself draws on fifteen practices with research behind them: self-explanation [21], desirable difficulty [22], cognitive forcing [18], contrasting cases [25], comparison for abstraction [26], considering the opposite [27], tracking judgments against outcomes [28], fading support as skill grows [20], and others.

## Opinionated assumptions

Where the evidence runs out, the framework takes positions. They are stated openly so they can be tested and changed:

- **Text only.** Cognition is read from what is written, not inferred about the head.
- **Development steers, delivery is the guardrail.** No coaching is allowed to lower the quality of the work.
- **The person is always in charge.** One switch turns everything off, and off means off: nothing is captured and the AI doesn't know the framework exists.
- **Readings stay private.** What the framework concludes about you lives in a record only you own. The AI you work with receives a single short suggestion, never a score.
- **Delegate rather than rubber-stamp.** Handing work fully to the AI is better than pretending to oversee it.
- **Six working assumptions about language and creativity,** to be tested in use:
  - refine vague terms even when they work;
  - keep the person's own words;
  - check later whether new terms stuck;
  - name thinking moves out loud;
  - offer distant analogies rather than answers;
  - ask what makes an idea different.

The full argument is in [Foundations](foundations/Mind%20in%20the%20Loop%20Foundations.md), tested against [software engineering](foundations/Mind%20in%20the%20Loop%20Software%20engineering%20domain%20test.md) and [law](foundations/Mind%20in%20the%20Loop%20Law%20domain%20test.md).

## How it works

Mind in the Loop is a plugin for Claude Code. It runs beside your session, and your agent, prompts and team rules stay exactly as they are.

```mermaid
flowchart LR
  You -->|you work with Claude as usual| Claude
  Claude -.->|session events| T[Tracer]
  T --> E[Evaluator] --> R[Recommender] --> G[guard]
  G -->|one short note at your next prompt| Claude
  E --> Rec[(your private record)] --> S[steward]
  S -->|delegate or re-engage proposal| You
```

1. **Tracer.** Spots the pieces of work that need real judgment, such as a code review or a design decision, and marks who wrote what.
2. **Evaluator.** Reads only your own contributions against what the work demands. It also checks the procedural floors that protect delivery, such as "tests are green".
3. **Recommender.** Picks one move for Claude, such as *"before you list the risks, ask which risks they see."* A guard in plain code drops any move that would leak a score, withhold work or invent facts.
4. **Steward.** Watches your engagement across many pieces of work and proposes delegating or re-engaging, to you only.

What a field demands comes from domain templates written by its practitioners. Software engineering is included, built on Google's code review standard, ATAM and SRE postmortems.

Everything stays on your machine, and the agents run through your existing Claude login.

## Install

Requires Claude Code and Python 3.9 or later.

```
/plugin marketplace add diegotsutsumi/mind-in-the-loop
/plugin install mitl@mind-in-the-loop
```

Then, in any session:

```
/mitl on            # switch on (or: /mitl on light | standard | strong)
/mitl status        # what it is tracking
/mitl why           # why Claude was nudged the way it was
/mitl record        # your private profile and any proposals
/mitl off           # off means off
```

The first start installs a small local database, which takes a few seconds. See the [plugin README](plugin/README.md) for configuration, data and privacy, and development.

> v0.1, early and opinionated. Known gaps are tracked as [tech-debt issues](https://github.com/diegotsutsumi/mind-in-the-loop/issues?q=label%3Atech-debt).

## References

- **[1]** Polanyi, M. (1966). *The Tacit Dimension*. Doubleday.
- **[2]** Hutchins, E. (1995). *Cognition in the Wild*. MIT Press.
- **[3]** Holyoak, K. J., & Morrison, R. G. (Eds.) (2005). *The Cambridge Handbook of Thinking and Reasoning*. Cambridge University Press.
- **[4]** Schön, D. A. (1983). *The Reflective Practitioner*. Basic Books.
- **[5]** Biggs, J. B., & Collis, K. F. (1982). *Evaluating the Quality of Learning: The SOLO Taxonomy*. Academic Press.
- **[6]** Toulmin, S. (1958). *The Uses of Argument*. Cambridge University Press.
- **[7]** Nonaka, I., & Takeuchi, H. (1995). *The Knowledge-Creating Company*. Oxford University Press.
- **[8]** Klein, G. A., Calderwood, R., & MacGregor, D. (1989). Critical decision method for eliciting knowledge. *IEEE Transactions on Systems, Man, and Cybernetics*, 19(3).
- **[10]** Hackman, J. R. (2002). *Leading Teams*. Harvard Business School Press.
- **[11]** Bainbridge, L. (1983). Ironies of automation. *Automatica*, 19(6).
- **[12]** [Mata v. Avianca, Inc., 678 F. Supp. 3d 443 (S.D.N.Y. 2023)](https://law.justia.com/cases/federal/district-courts/new-york/nysdce/1:2022cv01461/575368/54).
- **[13]** Lee, H.-P., et al. (2025). [The Impact of Generative AI on Critical Thinking](https://doi.org/10.1145/3706598.3713778). *CHI 2025*.
- **[14]** NTSB (2019). [Collision Between Vehicle Controlled by Developmental Automated Driving System and Pedestrian, Tempe, Arizona](https://www.ntsb.gov/investigations/Pages/HWY18MH010.aspx).
- **[15]** Bastani, H., et al. (2025). [Generative AI without guardrails can harm learning](https://doi.org/10.1073/pnas.2422633122). *PNAS*, 122(26).
- **[16]** Shen, J. H., & Tamkin, A. (2026). [How AI Impacts Skill Formation](https://arxiv.org/abs/2601.20245). arXiv:2601.20245.
- **[18]** Buçinca, Z., Malaya, M. B., & Gajos, K. Z. (2021). [To Trust or to Think](https://doi.org/10.1145/3449287). *Proc. ACM HCI*, 5(CSCW1).
- **[19]** Dell'Acqua, F. (2022). [Falling Asleep at the Wheel](https://static1.squarespace.com/static/604b23e38c22a96e9c78879e/t/62d5d9448d061f7327e8a7e7/1658181956291/Falling+Asleep+at+the+Wheel+-+Fabrizio+DellAcqua.pdf). Working paper.
- **[20]** Kalyuga, S., et al. (2003). The expertise reversal effect. *Educational Psychologist*, 38(1).
- **[21]** Chi, M. T. H., et al. (1989). Self-explanations. *Cognitive Science*, 13(2).
- **[22]** Bjork, R. A. (1994). Memory and metamemory considerations in the training of human beings. In *Metacognition*. MIT Press.
- **[25]** Schwartz, D. L., & Bransford, J. D. (1998). [A time for telling](https://doi.org/10.1207/s1532690xci1604_4). *Cognition and Instruction*, 16(4).
- **[26]** Gentner, D., Loewenstein, J., & Thompson, L. (2003). Learning and transfer: A general role for analogical encoding. *Journal of Educational Psychology*, 95(2).
- **[27]** Koriat, A., Lichtenstein, S., & Fischhoff, B. (1980). [Reasons for confidence](https://doi.org/10.1037/0278-7393.6.2.107). *JEP: Human Learning and Memory*, 6(2).
- **[28]** Chang, W., et al. (2016). Developing expert political judgment. *Judgment and Decision Making*, 11(5).

Numbering follows [Foundations](foundations/Mind%20in%20the%20Loop%20Foundations.md), which holds the full list.
