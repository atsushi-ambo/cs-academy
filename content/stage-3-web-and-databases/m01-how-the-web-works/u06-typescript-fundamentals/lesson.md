# TypeScript types, unions, and generics

> Reference sheet. Step through `steps.yaml` first; exercises model TypeScript rules on Python dicts.

## Static typing and type inference

JavaScript checks types at runtime (**dynamic typing**). TypeScript adds **static typing** at compile time and uses **type inference** from initial values:

```ts
let retries = 3;   // inferred as number
retries = "three"; // compile error
```

Because of **type erasure**, compiled JavaScript drops all type annotations—external API JSON still needs runtime validation.

## Interfaces and structural typing

TypeScript checks **shape**, not declared name (**structural typing**):

```text
required: { id: number, email: string }
value:    { id: 1,      email: "a@b.c", role: "admin" }
            match       match           extra (allowed)
```

## Discriminated unions and narrowing

A **discriminated union** shares a literal tag (`kind`). Branching performs **narrowing**, and `never` forces an **exhaustive check**:

```ts
type ApiEvent = { kind: "ok"; data: string } | { kind: "err"; code: number };

function describe(ev: ApiEvent): string {
  switch (ev.kind) {
    case "ok":  return ev.data;
    case "err": return `HTTP ${ev.code}`;
    default:    { const _: never = ev; return _; }
  }
}
```

Trace `{ kind: "err", code: 503 }`: check `ev.kind` → narrow to error variant → return `"HTTP 503"`.

## Generics and utility types

**Generics** preserve inner types without falling back to `any`:

```ts
interface Envelope<T> { ok: boolean; payload: T; }
```

| Utility | Effect |
| --- | --- |
| `Partial<T>` | All fields optional |
| `Required<T>` | All fields required |
| `Pick<T, K>` / `Omit<T, K>` | Keep or drop keys `K` |
| `Readonly<T>` | All fields immutable |

## Common mistakes

- Skipping runtime validation on `fetch()` JSON after **type erasure**.
- Reaching for `any` instead of a generic parameter `<T>`.
- Omitting a `never` default on union `switch` statements.
- In Python models, forgetting `isinstance(True, int)` is `True`.

## ポイント要約（日本語）

- **静的型付け・型推論・型消去**: コンパイル時に不整合を防げるが、実行時は型が消えるため外部JSONは実行時検証が必要。
- **構造的部分型**: 型名ではなく必要なプロパティと型が揃っているかで互換性を判定する。
- **判別共用体と網羅性**: `kind`等のタグで型を絞り込み、`never`で分岐漏れを防ぐ。
- **ジェネリクスとユーティリティ型**: `<T>`で再利用性を保ち、`Partial`・`Pick`・`Omit`・`Readonly`で型定義を変換する。
