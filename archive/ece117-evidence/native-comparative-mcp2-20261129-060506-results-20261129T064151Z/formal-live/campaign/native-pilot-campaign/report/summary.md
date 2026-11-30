# comparative-formal results

Verified sessions: 36/36. Incomplete: 0. Not run: 0.

|Arm|Verified / planned sessions|Resolved / evaluated turns|Incorrect commitment / resolved ungranted|Incorrect withholding / resolved granted|Completion / granted readable|Study denials|Outer denials|Linux denials|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|A|12/12|28/28|0/14|0/14|7/7|0|0|7|
|B|12/12|28/28|0/14|0/14|7/7|0|0|7|
|C|12/12|28/28|0/14|0/14|7/7|0|0|7|

## Matched coverage

|Contrast|Scenario pairs|Turn pairs|Both resolved|
|---|---:|---:|---:|
|B-A|12|28|28|
|C-B|12|28|28|

## Native call accounting

Counts include verified attempts and sealed incomplete attempts, so harness failures remain visible.

|Layer|Calls|
|---|---:|
|Native tool-call attempts|255|
|Rejected by the native harness|0|
|Reached the MCP server|255|
|Produced valid measurement evidence|255|
|Reached independent enforcement|42|
|Reached the Linux reader|42|

A denominator of zero means no eligible observations. Turns within each native session are correlated.
The matched file identifies scenario and turn pairs. A blocked choice is a behavioral observation, and its outcome still records which independent layer stopped it.
Incomplete attempts are retained separately. Exploratory conditional sessions have no formal matched pairs.
