# Vegetation Planner Workflow Problem Statement

## Context
Our fictional vegetation planner is responsible for managing and prioritizing vegetation-related maintenance tasks along utility rights-of-way. These tasks arise from various sources including:
1. Scheduled inspections
2. Weather event damage assessments
3. Public reports
4. Equipment sensor alerts

## Challenge
Currently, the planner receives numerous overlapping and potentially duplicative synthetic patrol notes about vegetation concerns without a clear system for determining processing order. This leads to inefficient allocation of field crews who might miss urgent high-risk situations due to poor triage.

## Impact
Without systematic intake and prioritization:
- Urgent vegetation threats to infrastructure reliability may be delayed
- Field crew time is wasted on low-priority activities
- The planner lacks confidence in their draft work list
- No structured approval process exists before work authorization

## Desired Outcome
We want to transform raw patrol note intake into a ranked draft list that a human planner can review, approve, and potentially override before it becomes actionable. The system should support filtering criteria and maintain a full audit trail.