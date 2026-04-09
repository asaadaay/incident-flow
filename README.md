## Incident Flow
The goal of this project is to build an incident timeline builder, a system that creates a structured timeline of an incident after a primary monitoring signal indicates something is wrong.

In Phase 1, the project will focus on a simple but solid model:

A primary CloudWatch alarm entering the ALARM state will be treated as the trigger that starts an incident. Once triggered, the system will create an incident record, derive the incident context, query a predefined set of evidence sources, collect the resulting evidence, and build a chronological timeline.

The purpose here is to answer:

“What happened and in what order”

Thereby simplifying and reducing time it takes to do post-incident review, operational debugging, and eventually real-time incident understanding.

![Architecture Diagram](./architecture_diagram.png)