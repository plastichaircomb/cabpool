# CabPool

## Schema

```mermaid
erDiagram
    USER ||--|| STUDENT : "has profile"
    STUDENT ||--o{ RIDEREQUEST : makes
    DESTINATION ||--o{ RIDEREQUEST : "for"
    DESTINATION ||--o{ CAB : "goes to"
    CAB |o--o{ RIDEREQUEST : "carries (after dispatch)"
```

Why these 4 models: a request is separate from a student, because one student makes many requests over time.
Year from email: store join_year, compute the year with the August rule, and explain why storing "year 2" would go stale.
Students past 5th year: earlier join year means more senior, with no cap. Give your reason.
One Waiting request per trip: the UniqueConstraint with a condition, and why it's in the database (the double-click race).
No past dates: done in clean(), not the database, because "today" keeps changing. It uses IST.
Delete behaviour:
Destination → Cab/Request: PROTECT, because you can't delete history. Untick is_served instead.
Student → Request: CASCADE, because a deleted student's requests mean nothing.
Cab → Request: PROTECT, because you can't delete a cab that has passengers.
User → Student: CASCADE.
One request can never be in two cabs: cab is a single ForeignKey.
Admin: what you can filter and search, and the "Cancel selected Waiting requests" action.
Loading cabs: the command, the 10-row test table I gave you, and your two run outputs pasted in.