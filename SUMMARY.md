# IT4IT & Reflective Summary  
## AI Ticket Triage and Routing Assistant for Infrastructure Teams

### Project Overview
This project is a small-scale AI tool designed for an internal B2B/SME-style infrastructure operations environment. The tool analyzes service requests submitted by other departments, classifies the request type, checks whether the request contains the required information, detects ambiguity, and recommends whether the request should be routed for automation, human review, or clarification. The solution is delivered through a simple Streamlit web interface.

---

## IT4IT Mapping

### 1. Strategy to Portfolio (S2P)
The specific business problem is inefficient handling of internal infrastructure requests. Different departments submit tickets for actions such as access requests, configuration changes, and new employee onboarding. In practice, many of these tickets are repetitive, incomplete, or ambiguous. This creates back-and-forth clarification, delays execution, and consumes engineer time that could be spent on more important work.

An AI agent is a suitable investment here because the first-pass review of these requests is highly repetitive and text-based. The AI can quickly classify a request, extract relevant fields, detect missing information, and determine whether the request is safe for automation or should be escalated to a human. This improves consistency, reduces triage time, and helps the infrastructure team focus on higher-value technical tasks rather than routine ticket clarification.

### 2. Requirement to Deploy (R2D)
This project was developed in an architect-led, agent-assisted way. I did not manually write the core application logic. Instead, I acted as the Product Architect and used Antigravity as the AI coding agent. My role was to define the business problem, determine the supported request types, specify the desired functionality, choose the technical stack, and iteratively refine the solution through prompts.

The Antigravity Session Logs show the progression from high-level architecture to implementation. I first defined the product as an AI Ticket Triage and Routing Assistant for infrastructure teams. Then I guided the AI to design the architecture, propose the folder structure, define the functional flow, and implement the Streamlit-based MVP. During development, I directed multiple refinements, including improving the UX, switching from OpenAI API to Gemini API, and fixing parsing issues when model responses did not match the expected JSON structure. This demonstrates that the deployment was driven by architectural guidance and iterative troubleshooting rather than manual programming.

### 3. Request to Fulfill (R2F)
The tool is consumed through a simple Streamlit web interface. An operations or infrastructure team member pastes a raw internal request into the application and clicks the analyze button. The system then automatically classifies the request, validates completeness, identifies ambiguity, and decides the fulfillment path.

The interface is intentionally lightweight so that it can be used as an internal operations portal rather than a developer-only tool. This matches the assignment requirement for a practical user-facing delivery method. In a larger real-world deployment, the same logic could later be integrated with a ticketing platform such as Jira, ServiceNow, or an automation workflow engine, but for this project the Streamlit interface is the most appropriate small-scale delivery channel.

### 4. Detect to Correct (D2C)
The monitoring strategy focuses on three areas: FinOps, hallucination control, and system reliability.

**FinOps / API cost tracking:**  
Each request should log model usage metadata where available, including token counts and estimated request cost. This makes it possible to understand how much the AI triage process costs over time and whether the automation remains economically justified.

**Hallucination monitoring:**  
The system reduces hallucination risk by forcing the model to return structured JSON, validating the response against an expected schema, and rejecting malformed or unsupported outputs. It is also designed not to invent missing ticket fields. If the request is ambiguous, incomplete, or unparsable, the system routes it to human review instead of pretending it understood it reliably.

**System error handling:**  
The application handles API failures, parsing failures, and invalid model responses gracefully. Instead of crashing, it falls back to a safe outcome such as human review and presents a clear explanation in the interface. Errors should also be logged for later debugging and improvement of prompts, parsing rules, or API integration.

---

## Reflective Summary
Managing an AI coding agent felt different from normal programming. Instead of writing functions directly, I had to think more carefully about requirements, boundaries, and expected behavior before implementation. The main challenge was not syntax but precision: if the prompts were vague, the AI produced outputs that were technically functional but not aligned with the intended user workflow.

The hardest architectural bottlenecks were related to control and reliability. One difficulty was explaining that the tool should not simply classify tickets, but also decide whether they were eligible for automation or required human review. Another challenge was separating what the AI should do from what deterministic policy rules should do. For example, the AI is useful for understanding ticket text, but it should not freely decide security-sensitive access without rule-based constraints. A further bottleneck was getting the model integration to return strict structured JSON reliably. Even after the API worked, parsing failures showed that deployment quality depends not only on model access but also on response validation, prompt design, and safe fallback logic.

Overall, this project showed that AI-assisted development still requires strong human direction. The coding agent accelerated implementation, but the final quality depended on how clearly I defined the architecture, constrained the AI’s behavior, and iterated when the generated solution did not fully match the intended business process.