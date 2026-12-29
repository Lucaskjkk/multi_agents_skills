# Team group in T3 Code

In T3 Code, show the team as one group in the thread list, on desktop, web and mobile: the project manager on top and one conversation per specialist below it. The user talks to the manager.

```text
[Project name]
  🧭 Project manager
  Backend
  Frontend
  Bugbot
```

Tool names and parameters change between versions. Read each tool's schema before calling it. Tools may load late or sit behind a tool search.

## When to use it

Use this layout when `create_threads` and `t3_thread_group` are available, the budget allows delegation, and the user has not asked to keep everything in one conversation.

- If T3 tools exist but `t3_thread_group` does not, tell the user once that **Settings → Labs → Thread groups** enables the grouped view, and continue with normal subagents.
- In the `economy` budget, work alone and create no group.

## Set up

1. Get your own thread id from `currentThreadId` in `t3_thread_list`.
2. Rename this thread with `t3_thread_update` to "🧭 Project manager" in the user's language.
3. Put this thread in a new group named after the project with `t3_thread_group`, before creating any other thread, so the manager stays first. If this thread is already in a group, keep that group.
4. Record your thread id and each specialist's thread id in the status file.

## Give work to a specialist

- Open one thread per specialist, only when it has work. Use `create_threads`, which keeps the new thread in this same checkout. Title it with the role, such as "Backend".
- Do not use `delegate_task` or provider subagents for these, because those do not appear in the group.
- Confirm the new thread is in the group and add it with `t3_thread_group` if needed.
- Send later tasks for the same specialist to its existing thread with `t3_thread_send`.
- Each task sent counts toward the budget's launch limit.
- Threads share the checkout, so run tasks together only when their owned paths are disjoint.

Start every assignment with this, filled in:

```text
You are a specialist on a team. Do not start the ai-engineering-team skill, create threads or delegate.
Follow the specialist skill below. Do not ask the user questions; report them as blockers.
When you finish, or if you are blocked, send your handoff once to the manager with t3_thread_send
(threadId: <manager id>, mode: queue), then end your turn. Do not reply to acknowledgements.
```

## Follow progress

- After dispatching, tell the user in a line or two who is working, with the thread links, and end your turn. Do not poll.
- When a handoff arrives, review it and dispatch whatever is now ready. Wait for all parallel tasks of a step before moving to the next phase.
- If the user asks for status or a specialist seems stuck, check with `t3_thread_read`. Mention any thread waiting for input.
- To stop the team, interrupt each running specialist with `t3_thread_interrupt`. Stopping the manager alone does not stop them.
- Leave finished threads in the group. Settle or archive them only if the user asks.

## Talking to the user

Keep messages short enough to read on a phone: outcome first, short lists, no wide tables. Ask for approvals as one clear yes-or-no question.
