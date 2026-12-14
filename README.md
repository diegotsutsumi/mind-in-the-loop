# Mind in the Loop

*Living current understanding. Owned by the mind-in-the-loop team.*

**AI that gets the work done and leaves you sharper than it found you.**

"Human in the loop" often keeps a person *present* without keeping them *thinking*. Reviewers approve AI-written code they never read, and lawyers have filed briefs citing cases an AI invented [1]. The better automation works, the less practice its overseer gets [2], and confidence in AI goes with less critical thinking [3].

Mind in the Loop keeps a mind in the loop: you deliver the work, and the work develops you.

## The idea

- **Your thinking, read from your words.** Your framings, reasons, pushback and revisions count as your thinking. What the AI wrote never does.
- **The AI as a partner.** It does real work, and at the decisions that matter it asks for your reasoning, as a partner would before co-signing. You always decide.
- **No zombies in the loop.** The more AI automates, the more each remaining interaction matters. If you're just accepting everything for a kind of work, Mind in the Loop proposes one of two things. Either hand that work fully to the AI, so your attention goes where it's needed, or bring your mind back into it.

It builds on cognitive science: distributed cognition [4], SOLO [5] and Toulmin [6] for reading thought, Schön's reflective practice [7], and recent studies showing that AI erodes thinking when it takes over generating and judging, and builds it when those stay with you [8, 9, 10].

It is also opinionated:
- delivery quality is never traded for coaching;
- what it concludes about you stays private;
- off means off;
- delegating beats rubber-stamping.

We monitor these choices with new use cases and adjust as we learn. The full reasoning is in [Foundations](foundations/Mind%20in%20the%20Loop%20Foundations.md).

## Install

```
claude plugin marketplace add diegotsutsumi/mind-in-the-loop
claude plugin install mitl@mind-in-the-loop
```

Requires Python 3.9 or later.

## Use

In any Claude Code session:

```
/mitl on          # start (or: /mitl on light | standard | strong)
/mitl status      # what it's following
/mitl why         # why Claude asked you what it asked
/mitl record      # your private profile and proposals
/mitl off         # stop; nothing is captured
```

## How it works

Mind in the Loop runs in parallel with Claude, so it plugs into every session without changing your setup. It follows the conversation and steers it, now and then nudging Claude to ask for your view before giving its own.

```mermaid
flowchart LR
  You <--> Claude
  Claude -.-> MITL[Mind in the Loop]
  MITL -. steers .-> Claude
```

Details for developers are in the [plugin README](plugin/README.md).

## Documents

- [`foundations/`](foundations/README.md): the domain model Mind in the Loop implements.
- [`design/`](design/README.md): the living design of the system: features, HLD, LLDs.
- [`proposals/`](proposals/README.md): point-in-time proposals that change `design/`.
- [`doc-templates/`](doc-templates/README.md): the rules and templates every document follows.

## References

- **[1]** [Mata v. Avianca, Inc., 678 F. Supp. 3d 443 (S.D.N.Y. 2023)](https://law.justia.com/cases/federal/district-courts/new-york/nysdce/1:2022cv01461/575368/54)
- **[2]** Bainbridge, L. (1983). Ironies of automation. *Automatica*, 19(6).
- **[3]** Lee, H.-P., et al. (2025). [The Impact of Generative AI on Critical Thinking](https://doi.org/10.1145/3706598.3713778). *CHI 2025*.
- **[4]** Hutchins, E. (1995). *Cognition in the Wild*. MIT Press.
- **[5]** Biggs, J. B., & Collis, K. F. (1982). *Evaluating the Quality of Learning: The SOLO Taxonomy*. Academic Press.
- **[6]** Toulmin, S. (1958). *The Uses of Argument*. Cambridge University Press.
- **[7]** Schön, D. A. (1983). *The Reflective Practitioner*. Basic Books.
- **[8]** Bastani, H., et al. (2025). [Generative AI without guardrails can harm learning](https://doi.org/10.1073/pnas.2422633122). *PNAS*.
- **[9]** Shen, J. H., & Tamkin, A. (2026). [How AI Impacts Skill Formation](https://arxiv.org/abs/2601.20245). arXiv.
- **[10]** Buçinca, Z., Malaya, M. B., & Gajos, K. Z. (2021). [To Trust or to Think](https://doi.org/10.1145/3449287). *Proc. ACM HCI*.

The full list is in [Foundations](foundations/Mind%20in%20the%20Loop%20Foundations.md).

## License

[MIT](LICENSE): free to use, modify, redistribute and sell, including inside companies and for commercial work.
