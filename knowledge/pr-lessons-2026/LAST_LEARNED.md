# Last learned PR

The next "learn from code review" run starts after this point.

- **Last run**: 2026-11-20
- **Latest PR learned (by closed date)**: PR 5039 (ELO-4716), closed 2026-11-17
- **Highest PR id learned**: PR 5055 (ELO-4761), closed 2026-11-14
- **Next run**: read completed PRs closed after 2026-11-17 (`searchCriteria.queryTimeRangeType=closed&searchCriteria.minTime=2026-11-17T00:00:00Z`) and skip every id listed below and every `pr` already in `all_lessons.json`.

## PRs read in the 2026-11-20 run (closed 2026-10-06 to 2026-11-17)

59 PRs, 265 review threads, 97 lessons. PRs with no review comments are listed too, so they are not read again.

4862, 4863, 4871, 4874, 4875, 4880, 4893, 4895, 4899, 4900, 4901, 4902, 4905, 4906, 4909, 4913, 4917, 4921, 4924, 4927, 4928, 4929, 4932, 4933, 4949, 4950, 4951, 4956, 4957, 4964, 4966, 4968, 4969, 4982, 4986, 4988, 4990, 4994, 4995, 4996, 4997, 5003, 5008, 5015, 5016, 5018, 5019, 5020, 5024, 5026, 5027, 5031, 5036, 5038, 5039, 5051, 5055

## Earlier runs

- First run: 509 PRs closed 2026-01-03 to 2026-10-06, 797 lessons (highest PR 4856, last closed PR 4851 on 2026-10-06).

## How the run reads Azure DevOps

Read-only GET requests to `https://dev.azure.com/jollytechnologies/Eventleaf/_apis/git/repositories/Eventleaf/pullrequests` (list) and `.../pullrequests/{id}/threads` (comments). Either `az repos pr list` with a valid PAT, or `fetch` from a signed-in dev.azure.com page in the browser pane. Nothing is written to Azure DevOps.
