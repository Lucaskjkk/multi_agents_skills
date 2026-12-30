# Team group in T3 Code

In T3 Code, show the team as one group in the thread list, on desktop, web and mobile: the project manager on top and one conversation per specialist below it. The user talks to the manager. Do this automatically whenever this skill runs. The user does not need to ask for it.

```text
[Project name]
  🧭 Project manager
  Backend
  Database
  Bugbot
```

Tool names and parameters change between versions. Read each tool's schema before calling it. Tools may load late or sit behind a tool search.

## When to use it

Use this layout when `create_threads` and `t3_thread_group` are available, the budget allows delegation, and the user has not asked to keep everything in one conversation.

- If T3 tools exist but `t3_thread_group` does not, tell the user once that **Settings → Labs → Thread groups** enables the grouped view, and continue with normal subagents.
- In the `economy` budget, still show the group and the selected specialist threads, and do the work in the manager thread.

## Set up the roster

As soon as you have selected the specialists and know the request:

1. Get your own thread id from `currentThreadId` in `t3_thread_list`.
2. Rename this thread with `t3_thread_update` to "🧭 Project manager" in the user's language.
3. Put this thread in a new group named after the project with `t3_thread_group`, before creating any other thread, so the manager stays first. If this thread is already in a group, keep that group.
4. Create one idle thread per selected specialist with `create_threads`. Give each a title with only the role, in the user's language, such as "Backend" or "Bugbot". Omit the prompt so the thread stays idle and uses no tokens. Threads started this way join this group.
5. Confirm every specialist thread is in the group. Add any that are missing with `t3_thread_group`.
6. Record your thread id and each specialist's thread id in the status file.
7. Tell the user in one line which specialists are on the team.

Create a thread only for a selected specialist. A backend-only request gets no frontend thread. A frontend-only request gets no backend thread. If later work needs a specialist that was not selected, add that specialist, create its thread, and note why.

Reuse this group if the user continues the same project in the manager thread. Do not create a second thread for a specialist that already has one.

## Give work to a specialist

- When a specialist has a ready task, send it to that thread with `t3_thread_send`.
- Do not use `delegate_task` or provider subagents for these, because those do not appear in the group.
- Each task sent counts toward the budget's launch limit.
- Threads share the checkout, so run tasks together only when their owned paths are disjoint.
- A specialist with no current task stays idle in the group.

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
