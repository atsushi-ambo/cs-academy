# How LLMs work (enough to use them well)

## Why this matters

A model can explain a server log only if you give it the relevant lines. You also need room for its answer.
During training, a model learns patterns from many examples. A prompt gives it information for this one run.

## From prompt to reply

```text
log text -> tokenizer -> prompt tokens -> next token
                              ^              |
                              +-- append ----+
```

The tokenizer turns the log into tokens. The model chooses one new token and adds it to the context.
The model repeats the prediction using the updated context until it stops.
Real models often use attention to draw on earlier parts of that context.

## Example

Our rule counts words separated by whitespace. The input below uses four tokens and leaves two for the answer.

```python
prompt = "disk  full on west"
window = 6
print(window - len(prompt.split()))
```

This prints `2`.

## Common mistakes

- A real tokenizer can split a word into several tokens. The toy count only explains the budget idea.
- Greedy decoding can repeat itself. Stop when you reach the limit.
- High probability means a token fits the pattern. Verify the claim with the source log.

## At work

Put the newest event and its key details in context before sending a log summary request.
Keep a short list of fixed examples and repeat them when you change a prompt.

## Summary

Count the input, reserve room, keep useful context, and check the output against the source.

### Model answer

I keep the newest log lines that fit after leaving space for the reply. A likely token only fits a text pattern. I check the reply against the actual log.
