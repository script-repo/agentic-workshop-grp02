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

## Processing Logic
1. Parse each patrol note for key terms indicating urgency or categorization
2. Apply flagging rules first to identify notes requiring immediate human review
3. Calculate priority scores for remaining notes based on the weighted combination of factors
4. Apply categorization tags to all notes
5. Generate final ranked worklist with immediate review items at the top