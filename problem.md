# Problem Statement: Vegetation Patrol Note Triage System

## Current Situation
Field patrol teams generate numerous synthetic patrol notes (using fictional SYN-### identifiers) documenting vegetation concerns near power lines. These notes currently lack systematic sorting, making it difficult for planners to identify urgent issues requiring immediate action versus routine maintenance items.

## Challenge
We need to establish automated rules for organizing these patrol notes into a structured worklist that ensures:
1. High-risk situations receive immediate planner attention
2. Routine maintenance items are properly categorized for efficient scheduling
3. Notes are grouped logically for appropriate work team assignment

## Objectives
Create a triage system that:
- Prioritizes notes based on proximity to critical infrastructure and time since last inspection
- Automatically flags notes requiring immediate human review (vegetation contact, critical infrastructure risk)
- Categorizes notes by work type (trimming vs. removal) and equipment type (distribution vs transmission)
- Produces a ranked worklist for planner review with clear escalation paths

## Constraints
- Only use synthetic data with fictional SYN-### identifiers
- No actual field dispatching or work authorization
- All model outputs must use controlled labels and deterministic ranking
- Human planner retains final approval on all decisions