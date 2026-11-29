# Answers for Commits: saving snapshots

## `stage_file`

Staging changes one named entry in a copy of the index. Copying takes O(n) time and extra space for n staged entries.

Next practice

- Stage a batch of selected file names

## `make_commit`

The parent and message are saved with a separate map of file text. Copying the index costs O(n) time and extra space for n entries.

Next practice

- Write a compact commit summary

## `log_messages`

Following parents gives history in order from the chosen start. Time and extra space are O(k) for k commits on that chain.

Next practice

- Find the oldest commit on a branch
