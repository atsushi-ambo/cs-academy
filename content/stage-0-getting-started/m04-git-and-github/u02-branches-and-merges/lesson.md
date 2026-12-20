# Branches and merges

## Why & mental model

A branch lets one change evolve safely without breaking `main`. Under the hood, commits form a directed acyclic graph (**DAG**) where each commit links back to its parent(s). A **branch** is a movable name pointing to a tip commit, and `HEAD` tracks the branch you have checked out. Merging combines two lines of work.

## Fast-forward vs three-way merge

```text
Fast-forward (main is an ancestor of tune):
  A --- B (old main) --- C (tune)   ==>  move main pointer to C (no merge commit)

Three-way merge (branches diverged from merge base A):
        B   (old main)
       / \
  A --+   M (new main, parents = [B, C])
       \ /
        C   (tune)
```

| Merge type | Condition | New commit? | Parents on tip |
| --- | --- | --- | --- |
| Fast-forward | Target has no new commits since split | No (pointer moves) | 1 |
| 3-way merge | Both branches diverged from base | Yes (`M`) | 2 (`[B, C]`) |

## Worked step-by-step trace

Suppose `main` is at `B`, `tune` is at `C`, and both share `A`. You run `git switch main && git merge tune`:

1. **Find merge base**: `git merge-base main tune` locates common ancestor `A`.
2. **Check fast-forward**: `B` is not an ancestor of `C`, so Git runs a **three-way merge** comparing `A -> B` and `A -> C`.
3. **Create merge commit `M`**: `M` combines changes and records ordered parents `["B", "C"]` (`B` = receiving `main`, `C` = merged `tune`).
4. **Move `main`**: `main` and `HEAD` now point to `M`.

```python
parents = {"M": ["B", "C"]}
print(parents["M"][0], parents["M"][1])  # B C
```

## Common mistakes & edge cases

- **Creating without switching**: `git branch tune` leaves `HEAD` on `main`. Use `git switch -c tune` before committing.
- **Merge conflicts**: when both `A -> B` and `A -> C` modify the same lines differently, Git stops with conflict markers until you resolve and commit `M`.
- **Detached `HEAD`**: checking out a raw commit hash leaves `HEAD` off any branch; create a branch before making new commits.

## Practical & interview takeaway

Keep separate branches for unrelated changes (e.g., a service setting change vs a guide update) so each can be reviewed cleanly. In interviews, knowing that branches are commit pointers in a DAG explains `merge-base`, fast-forwards, and `--first-parent` history.

## ポイント要約（日本語）

- Git の履歴は親をたどる DAG であり、ブランチは先端コミットを指す名前にすぎない。
- 分岐後に取り込み先が進んでいなければ **Fast-forward**、双方に進んでいれば共通祖先を使う **3-way merge** で親を2つ持つマージコミット `M` を作る。
- `git branch` だけでは切り替わらないため、`git switch -c <name>` で作成と切り替えを同時に行う。
