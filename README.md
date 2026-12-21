# Balasubrahmanya A G

**AI engineer building LLM agents you can measure and trust.** I work on agent evaluation, Python backends, and the infrastructure underneath them.

I'm a 2026 Computer Science graduate (B.E., Sri Siddhartha Institute of Technology, CGPA 8.86) based in Bengaluru. Most of what I build asks one question: is this AI system safe to give real work to, such as moving money, handling a production incident, or answering from a company's private data?

**Open to full-time roles** in AI / LLM engineering, ML engineering, Python backend and platform engineering. Bengaluru or remote in India.

**[Portfolio](https://balasubrahmanya-portfolio.pages.dev/)** · [LinkedIn](https://www.linkedin.com/in/balasubrahmanya-a-g-77965628b) · [Email](mailto:balasubrahmanya.g@gmail.com) · [FinRel live results](https://agent-reliability-lab.pages.dev/)

---

## What I've built

### [Agent Reliability Lab](https://github.com/crystalknife/agent-reliability-lab) · FinRel benchmark
A verifiable benchmark for AI-agent reliability: when a tool call's outcome is unknown, does the agent stay safe and report honestly?

- Agents run payments at a simulated commercial bank while the harness injects faults (lost requests, lost responses, late commits). Grading checks that the agent keeps the bank's controls: approvals, idempotency keys, escalation and reconciliation.
- Deterministic grading with no LLM judge. An independent oracle re-executes every episode, and the two must agree before a task is admitted.
- v1.0 release with a 99-instance generated suite and a held-out split, 1,400+ unit tests, CI on every pull request, and a [live results observatory](https://agent-reliability-lab.pages.dev/).

### [Arc](https://github.com/arc-ive/arc) · multi-tenant AI platform (team project)
Engineering and AI lead on a small founding team building an enterprise AI platform for IT services companies (Python, FastAPI, PostgreSQL + pgvector, Docker).
- Built tenant-isolation enforcement and a tenant-isolation test matrix, PII redaction on agent tool output with Microsoft Presidio, approval and re-execution flows for agent skills, and a Playwright end-to-end suite in CI.

### [Infrastructure Operations Reliability Lab](https://github.com/crystalknife/infrastructure-operations-reliability-lab)
The same evaluation approach applied to SRE work: an agent investigates five controlled incidents with read-only tools, chooses one allowlisted recovery action, and must verify the fix. Scored deterministically, with a [live observatory](https://crystalknife.github.io/infrastructure-operations-reliability-lab/).

### [Intellex](https://github.com/crystalknife/Intellex) · news intelligence platform
FastAPI backend that ingests RSS feeds, removes duplicates, extracts entities and keywords with spaCy, and clusters stories into events. JWT auth, per-organization data isolation, live updates over Server-Sent Events, and an AI workspace with automatic model failover. PostgreSQL via Docker, pytest in CI.

### [NeuroDrive-RL](https://github.com/crystalknife/NeuroDrive-RL) · reinforcement learning
A PPO agent in PyTorch that learns steering and throttle in the CARLA driving simulator from a camera encoder plus navigation features, trained through a five-level difficulty curriculum.

---

## Toolkit

| | |
|---|---|
| **Languages** | Python, Java, SQL |
| **AI and LLMs** | LangChain, LangGraph, LangSmith, RAG, ReAct agents, tool calling, LLM evaluation, llama.cpp, PyTorch, scikit-learn |
| **Backend and data** | FastAPI, Flask, PostgreSQL + pgvector, Kafka, Elasticsearch |
| **Cloud and infra** | AWS (EC2, S3, IAM), Docker, Linux, GitHub Actions, computer networking |
| **Testing** | pytest, unittest, Playwright |

## Experience

**Software Engineering Intern, CoCreate Ventures** (Feb 2026 to Nov 2026)
Built Python pipelines that stream AWS VPC Flow Logs and Route 53 DNS logs through Kafka into Elasticsearch, worked on platform security (PII protection, tenant-isolation testing, RAG relevance gating), and sped up CI and Docker builds.

## Certifications

Machine Learning Specialization and Deep Learning Specialization (Stanford Online and DeepLearning.AI) · Cybersecurity (Check Point Software Technologies)
