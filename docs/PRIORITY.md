# Topic priority rubric (interview + career growth)

Every topic (one h2 on a section page) gets exactly one priority. The reader is a software engineer who wants BOTH:
- **A (first priority): do well in technical interviews** — system design, backend/data/ML engineering, LLM/AI engineering.
- **B (second priority): grow as an engineer** — design reviews, production work, senior/staff judgement.

**Weighting: A decides the level; B only breaks ties.** Ask first: "How likely is this to be asked, or to be needed
to answer a common interview question?" That sets high/medium/low. Only when a topic is borderline between two levels,
use B (day-to-day career value) to choose. A topic that is valuable at work but rarely comes up in interviews is at
most **medium**. A topic interviewers ask about often is **high** even if it is less used day to day.

## Levels
- **high** — Must know. Comes up often in interviews (system design, DB, distributed systems, ML/LLM rounds) or is a
  core building block engineers use and argue about at work. Not knowing it would be a visible gap.
  Examples: replication (leader/follower, lag, quorums), partitioning/sharding & rebalancing, isolation levels and
  anomalies, 2PC, consensus/Raft basics, CAP/linearizability, B-tree vs LSM-tree, WAL, indexes, caching, consistent
  hashing, batch vs stream, exactly-once, idempotency; tokenization, embeddings, attention/Transformer, RAG,
  prompt engineering, evaluation methods, fine-tuning vs RAG, LoRA, hallucination, KV cache, latency/cost
  optimisation, agents/tool use, guardrails.
- **medium** — Good to know. Deepens understanding, appears in senior or specialised interviews, or is useful
  context for design decisions, but is rarely asked directly.
  Examples: specific failure detectors (phi-accrual), gossip details, Paxos variants, compaction strategies, column
  encodings, specific benchmarks, quantisation formats, specific decoding strategies beyond the basics.
- **low** — Nice to know. Historical background, book/chapter framing, niche algorithms or one product's internals,
  page-layout byte details, ethics/legal context that is rarely tested, worked examples of a single tool or
  library, summaries and "what comes next" style topics.

## Rules
- Judge the topic itself (title + tldr + its place in the chapter), not how long the page is.
- Context matters: the same idea can be high in its main section and low where it is only a recap.
- Rough target per book: ~30% high, ~45% medium, ~25% low. Don't force it, but avoid marking almost everything high.
- `why`: one short plain sentence (max ~15 words). Lead with the interview angle when there is one ("Common
  interview question: …", "Asked in system design rounds: …"); otherwise give the career angle. E.g.
  "Classic system-design question: how replicas stay in sync and what lag breaks." No marketing words.
