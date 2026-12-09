# Specification: Vegetation Patrol Note Triage System

## User Stories

### Story 1: As a utility planner, I want patrol notes automatically prioritized so I can focus on the most critical issues first

**Scenario 1a: Priority based on critical infrastructure proximity**
Given a patrol note for SYN-123 describing overgrown trees near a hospital
When the system processes the note
Then it should rank this note higher than SYN-456 describing similar vegetation near a residential area

**Scenario 1b: Priority based on inspection age**
Given a patrol note for SYN-789 in an area not inspected for 3 years
And a patrol note for SYN-321 in an area inspected 6 months ago
When the system processes both notes
Then SYN-789 should be ranked higher due to longer time since last inspection

### Story 2: As a utility planner, I want high-risk alerts immediately flagged so critical issues get instant attention

**Scenario 2a: Vegetation contact requires immediate review**
Given a patrol note for SYN-654 stating "branches in direct contact with conductors"
When the system processes the note
Then it should flag this note for immediate human review regardless of other factors

**Scenario 2b: Critical infrastructure risk requires immediate review**
Given a patrol note for SYN-987 mentioning potential impact to airport operations
When the system processes the note
Then it should flag this note for immediate human review

### Story 3: As a utility planner, I want notes categorized by work type so I can route them to appropriate teams

**Scenario 3a: Distinguish trimming from removal needs**
Given a patrol note for SYN-111 describing branches 2 feet from lines
And a patrol note for SYN-222 describing a dead tree leaning on lines
When the system processes both notes
Then SYN-111 should be categorized as "trimming" and SYN-222 as "removal"

**Scenario 3b: Distinguish distribution from transmission equipment**
Given a patrol note for SYN-333 concerning vegetation near distribution lines
And a patrol note for SYN-444 concerning vegetation near transmission towers
When the system processes both notes
Then SYN-333 should be categorized as "distribution" and SYN-444 as "transmission"

### Story 4: As a utility planner, I want to process batches of patrol notes so I can handle large volumes efficiently (V1)

**Scenario 4a: Batch processing of multiple notes**
Given a batch of 50 patrol notes including SYN-501 through SYN-550
When the system processes the entire batch
Then it should complete processing within 30 seconds and maintain consistent categorization

**Scenario 4b: Handling mixed priority levels in a batch**
Given a batch containing both immediate review items (SYN-601, SYN-602) and routine items (SYN-603 through SYN-610)
When the system processes the batch
Then it should flag SYN-601 and SYN-602 for immediate review while ranking the others according to priority rules

### Story 5: As a utility planner, I want controlled hazard labels so I can communicate consistently with work teams (V1)

**Scenario 5a: Consistent labeling across similar hazards**
Given two patrol notes describing vegetation contacting conductors (SYN-701 and SYN-702)
When the system processes both notes
Then both should receive the identical hazard label "DIRECT CONTACT"

**Scenario 5b: Appropriate label severity levels**
Given a patrol note describing vegetation 3 feet from lines (SYN-703)
And a patrol note describing vegetation touching lines (SYN-704)
When the system processes both notes
Then SYN-703 should receive label "CLOSE PROXIMITY" and SYN-704 should receive label "DIRECT CONTACT"

### Story 6: As a utility planner, I want deterministic ranking so I can trust the system's consistency (V1)

**Scenario 6a: Reproducible ranking with identical inputs**
Given the same set of patrol notes processed twice
When the system processes the notes both times
Then the ranking order should be identical in both processing runs

**Scenario 6b: Clear ranking logic explanation**
Given a patrol note for SYN-801 ranked #5 in a worklist
When I request an explanation for its ranking
Then the system should display that it was ranked based on being 1.5 miles from a hospital and last inspected 18 months ago

### Story 7: As a utility planner, I want to apply reasoned overrides so I can incorporate expert judgment (Later)

**Scenario 7a: Documented override with justification**
Given a patrol note SYN-901 automatically ranked as medium priority
When I override to high priority with the justification "Species is known aggressive grower in wet conditions"
Then the system should accept the override and record the justification

**Scenario 7b: Override visibility for auditors"
Given an overridden patrol note SYN-902 in the worklist
When an auditor reviews the note
Then they should see both the original automatic ranking and the override with justification

### Story 8: As a utility planner, I want an approval process so I can maintain oversight of the worklist (Later)

**Scenario 8a: Approval requirement before export**
Given a processed worklist with 25 patrol notes
When I attempt to export without approving
Then the system should require explicit approval before allowing export

**Scenario 8b: Approval tracking for accountability**
Given an approved worklist containing SYN-1001 through SYN-1025
When I export the worklist
Then the system should record that planner JDOE approved the export on the current date

## Acceptance Criteria

### Priority Ranking Requirements
- The system must calculate priority scores using both proximity to critical infrastructure and time since last inspection
- Critical infrastructure types include: hospitals, airports, emergency services facilities, and substations
- Inspection age intervals: less than 1 year (lowest priority), 1-2 years (medium priority), over 2 years (high priority)

### Immediate Review Flagging Requirements
- Any note mentioning "contact," "touching," or "against" conductors or equipment must be flagged for immediate review
- Any note referencing critical infrastructure (hospitals, airports, emergency services) must be flagged for immediate review
- Immediate review flags override all priority rankings

### Categorization Requirements
- Work type classification must distinguish between trimming (vegetation close but not touching) and removal (dead tree, severe encroachment)
- Equipment type classification must distinguish between distribution (lower voltage local lines) and transmission (high voltage long-distance lines)
- Each note must have exactly one work type and one equipment type classification

### Batch Processing Requirements (V1)
- The system must process batches of up to 100 notes within 60 seconds
- Batch processing must maintain the same quality of results as individual note processing
- The system must handle mixed priority levels correctly within a batch

### Label Control Requirements (V1)
- The system must use a controlled vocabulary of exactly 12 hazard labels
- Each label must have a precise definition to ensure consistent application
- Labels must map to specific action recommendations for work teams

### Deterministic Ranking Requirements (V1)
- Identical inputs must produce identical outputs across all processing runs
- Ranking algorithms must not incorporate random elements
- The system must be able to explain the factors contributing to each note's ranking

### Override Requirements (Later)
- Overrides must require a text justification of at least 10 characters
- All overrides must be logged with timestamp and user identifier
- Overrides must be clearly marked in exported worklists

### Approval Requirements (Later)
- Worklist exports must require explicit approval
- Approvals must be tracked with timestamp and approver identity
- The system must prevent export of unapproved worklists

## Processing Logic
1. Parse each patrol note for key terms indicating urgency or categorization
2. Apply flagging rules first to identify notes requiring immediate human review
3. Calculate priority scores for remaining notes based on the weighted combination of factors
4. Apply categorization tags to all notes
5. Generate final ranked worklist with immediate review items at the top
6. Apply any approved overrides to the ranked list
7. Require approval before allowing export of the worklist