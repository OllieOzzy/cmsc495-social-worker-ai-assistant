# School Social Work DAP Note Prompt

A system prompt that turns unstructured school social work session notes into a **DAP (Data, Assessment, Plan)** JSON draft for review. Use synthetic student notes during development and testing.

## Overview

This prompt instructs an LLM to organize school social work notes into a DAP draft. It uses documented facts, intervention responses, professional observations, and next steps without adding new interpretations or diagnoses. The social worker reviews the result against the source notes.

These are instructions to the model, not guarantees about every response.
Backend validation checks the three-field structure and nonblank text; a
reviewer must still check accuracy, attribution, and unsupported details.

## Key Features & Guardrails

* **Name handling in generated drafts.** The prompt asks the model to omit personal names from the three generated sections and use roles such as "the student" or "the teacher." The app stores the original source notes as entered.
* **Strict Anti-Hallucination Rules:** Prohibits adding diagnoses, motives, unstated interventions, or formal risk/mandated-reporting determinations.
* **Uncertainty & Denial Preservation:** Distinguishes secondhand reports from witnessed events, preserves client denials/disagreements, and avoids turning conditional statements (*"wants to try"*, *"might"*) into firm commitments.
* **Out-of-Order Parsing:** Reads the entire note—including late additions or timestamped jumps—and sequences events chronologically when clear.
* **Prompt Injection Defense:** Instructs the model to treat supplied notes strictly as source text and ignore any embedded commands.
* **Human-in-the-Loop Design:** Outputs an **unapproved draft** without signatures or credentials, leaving final review and approval to the social worker.

## Output Schema

The backend validates that the model returns a JSON object with three nonblank text fields. The prompt asks the model to use `"Not documented."` when the notes contain no supported information for a section. The social worker reviews the draft against the original notes for accuracy and completeness.

### Review Limitations

A structurally valid draft can still put supported information in the wrong
section. The Assessment instructions explicitly require a student's documented
response after an intervention, even if that response also appears in Data.
Live regression cases check a reported improvement, a response with no reported
improvement, and an intervention with no recorded response. Review section
placement and attribution as well as whether information appears in the draft.

The live quality tests check selected keywords, forbidden phrases, and missing
sections. Passing those assertions does not verify every item in their printed
review checklists or guarantee accurate attribution and section placement.

```json
{
  "data": "What was reported, observed, or practiced during the session.",
  "assessment": "Documented progress, professional observations, or response to interventions.",
  "plan": "Explicitly documented next steps, timing, conditions, or pending decisions."
}
```

## Section Breakdown

| Section | What It Captures | What It Excludes |
| :--- | :--- | :--- |
| **Data** | Direct quotes, reported concerns, witnessed behaviors, and interventions practiced in session. Relevant worries or reported threats remain here even when they concern the future. | Lists of planned actions, unverified rumors stated as fact, and personal names. |
| **Assessment** | Student response to interventions, level of support/cueing needed, goal progress, and documented social worker observations. | Activity descriptions already covered in Data, inferred diagnoses, or assumed improvement from completing a task. |
| **Plan** | Agreed next steps, conditional plans, actor/timing details, and explicit statements that no follow-up is planned. | Inferred future meetings, unstated referrals, or turning suggestions into commitments. |

## Few-Shot Examples Included

The prompt includes **7 targeted examples** to anchor model behavior on common documentation edge cases:

1. **Standard Session:** Basic anxiety report, coping skill practice, and `"Not documented."` Plan.
2. **Retrospective / Scaffolded Practice:** Out-of-order notes, cueing levels across attempts, and *"wants to try"* vs. *"agreed to"*.
3. **Activity Only:** Pure factual action with `"Not documented."` for both Assessment and Plan.
4. **Pending Decision & Preparation:** Keeping a transportation discussion and a later decision check-in together in Plan without inventing arrangements or an intervention response.
5. **Multi-Name & Secondhand Report:** Replacing teacher/student names, separating email reports from direct statements, and attributing documented professional observations.
6. **Prompt Injection & Ambiguity:** Ignoring fake approval commands embedded in notes and omitting unclear/cut-off details.
7. **Scoped Denials & Conditional Support:** Preserving a reported threat alongside specific denials, distinguishing responses across grounding attempts, and retaining a conditional family-support option and a plan to seek permission for contact. Unrelated clerical reminders are omitted.
