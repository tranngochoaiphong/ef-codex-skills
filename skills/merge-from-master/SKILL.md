---
name: merge-from-master
description: "Merge master into an Eventleaf feature branch on explicit invocation, resolve conflicts, build the solution and leave the merge for Phong to commit."
---

# Merge from master

Rule from Jonathon Fischer (Teams, 9 Sep 2026): *after you handle merge conflicts, attempt to build the code before you commit the changes.* A down merge that merged cleanly in git still broke the master build once, and he traced it back through recent PRs. Every merge from master therefore ends with a full build, and the merge commit is only final once that build passes.

Second rule (Jonathon, PR ELO-4657): the merge commit goes into its own PR update. Never bundle it with code changes in one push.

## Performance, quality and stability first

Phong's rule (2026-10-09): performance, quality and stability matter more than anything else, including speed of delivery. Check all three every time, and never work in patches: when anything is fixed or changed, re-check the whole thing from the start, not only the part that changed.

- **Quality and stability**: the merged branch must build and behave exactly like both sides intended; a clean git merge proves nothing about meaning.
- **Performance**: when master and the branch both changed the same query, loop or hot path, check the merged version does not do the work twice.
- **No patches**: after resolving any conflict or fixing the build, run the whole procedure again from step 5 (semantic check of the full overlap list, full solution build), not only the file that broke.

## Steps

1. **Check the tree.** `git status --short`. Note any local-only edits that must survive (typically `.gitignore` and `Jolly.Eventleaf\Web.config` carrying local Elastic settings). If a file with local edits is also changed on master, stash it first; otherwise leave it.

2. **Fetch and preview.** `git fetch origin master`, then list the files touched on both sides since the merge base:
   ```bash
   comm -12 <(git diff --name-only $(git merge-base HEAD origin/master) HEAD | sort) <(git diff --name-only $(git merge-base HEAD origin/master) origin/master | sort)
   ```
   These are the files to re-read after the merge even when git reports no conflict.

3. **Merge without committing.** `git merge origin/master --no-commit --no-ff`. Codex cannot run `git commit` (deny rule and hook since 2026-10-06), so the merge stays in progress and Phong makes the merge commit himself at the end with the default message ("Merge remote-tracking branch 'origin/master' into <branch>"). No code changes beyond what the build needs.

4. **Resolve conflicts** if any. Prefer keeping both sides' intent; do not drop master's change to make the branch compile. Then `git add` the resolved files. Do not commit.

5. **Semantic check on the overlap list from step 2.** Git merges lines, not meaning. Look for: new call sites on master that bypass a helper the branch introduced (e.g. new `RedirectToAction("Events")` when the branch routed all sign-in redirects through one method), renamed members the branch still uses, duplicated string resources in `UntranslatedStrings.cs`, duplicated CSS rules in `portal-styles.css`. Also check meaning, not only names: if master changed a flag, guard, helper or rule the branch reads (when it is filled, what it returns, which setting gates it), or the branch changed one that master's new code reads, the build passes and the behaviour is still wrong. Name each such pair in the report. Pay special attention to `Jolly.Eventleaf.Api.Models` and the `*ApiV*Controller` files. If master and the branch both changed an API model, action or enum, a clean merge can still rename a property, shift an enum number or change when a field is filled, all under what the released apps read. Say so in the report so the push is not treated as a pure merge.

6. **Build everything.** Same steps as the local launcher, without starting the sites (Debug|x64, whole `EventleafOnline.sln`: Models, Database.Models, Api, Threads, Web; webpack runs as the Web PreBuildEvent):
   ```bat
   for /f "usebackq tokens=*" %%i in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -requires Microsoft.Component.MSBuild -find MSBuild\**\Bin\MSBuild.exe`) do set "MSBUILD=%%i"
   "%MSBUILD%" EventleafOnline.sln /t:Restore /p:RestorePackagesConfig=true /p:Configuration=Debug /p:Platform=x64 /v:quiet /nologo
   "%MSBUILD%" EventleafOnline.sln /t:Build /p:Configuration=Debug /p:Platform=x64 /m /v:minimal /nologo /clp:Summary
   ```
   Write the script to the scratchpad and run it with `cmd //c "<windows path>"`; redirect to a log and read the tail. Success is `0 Error(s)` and `BUILD OK`; CS1591 and MSB3277 warnings are pre-existing noise. A ~30 s incremental build is normal.

7. **If the build fails:** fix it, rebuild, and `git add` the fix so it goes into the same merge commit when Phong commits. Say in the report exactly what broke and what was changed.

8. **Revert build artefacts.** The build copies email views from `Jolly.Eventleaf\Areas\Email\Views` into `Jolly.Eventleaf.Api\Areas\Email\Views`. When master updated a source view without re-syncing the copy, the build leaves modified or untracked `.cshtml` files under the Api project. Those are not part of the merge: `git checkout --` the tracked ones and delete the untracked ones, after confirming they are byte-identical to the source view. Mention it in the report as a master-side inconsistency.

9. **Final state.** The merge is still in progress: `git status` says all conflicts are fixed but you are still merging, the merged changes are staged, and only the local-only edits from step 1 are unstaged. Nothing is committed.

## Never

- Never commit and never push; both are blocked. Phong commits the merge and pushes it on its own before any further code commit ([[push-to-lab-remote]]).
- Never add a code fix to the merge commit other than what the build needs to pass.
- Never skip the build because "git merged cleanly" or because only views changed - precompiled views are part of the build.
- Never run the build as administrator ([[localdb-jollycloud-recovery]]).

## Report

Lead with: merged which master commit, conflicts yes/no, build result (projects, errors), and that the merge is staged but not committed. Then the overlap files checked and any semantic finding, then artefacts reverted, then the two commands for Phong to run, in this order, each in its own block:

```bash
git commit --no-edit
```

```bash
git push origin <branch>
```
