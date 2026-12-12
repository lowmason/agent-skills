# Pre-flight plan review

Read this before the first dispatch of a plan.

Before dispatching Task 1, scan the plan once for conflicts:

- tasks that contradict each other or the plan's Global Constraints
- anything the plan explicitly mandates that the review rubric treats as a
  defect (a test that asserts nothing, verbatim duplication of a logic block)
- when the plan has a `## Outline`: each choice in a task body that changes
  behavior, an interface, data or cost and that neither the Outline, the
  plan's open items nor its Decisions carry. Your human partner approved
  those sections, not the task bodies. A plan with no Outline skips this
  bullet: its task bodies were approved. For such a choice, ask whether
  to keep it, not which text governs.

Present everything you find to your human partner as one batched question —
each finding beside the plan text that mandates it, asking which governs —
before execution begins, not one interrupt per discovery mid-plan. If the
scan is clean, proceed without comment. The review loop remains the net for
conflicts that only emerge from implementation.
