#!/usr/bin/env node
/**
 * Claude Code hook -> The Office.
 *
 * Wired up in .claude/settings.json for PreToolUse/PostToolUse (the Agent/Task
 * tool) and SubagentStart/SubagentStop. Each time Claude starts or finishes a
 * sub-agent, this tells the office so a little helper can walk in and work.
 *
 * Privacy: it sends the agent's type, a short description, and PASS/FAIL.
 * Never the prompt, the code, or the agent's output.
 *
 * It never blocks Claude: 800ms timeout, no output, always exits 0, and it
 * does nothing if the office isn't running.
 */

const PORT = Number(process.env.OFFICE_PORT) || 4317;

const read = () =>
  new Promise((resolve) => {
    let data = '';
    process.stdin.setEncoding('utf8');
    process.stdin.on('data', (c) => (data += c));
    process.stdin.on('end', () => resolve(data));
    setTimeout(() => resolve(data), 500);
  });

/** Pull PASS/FAIL out of a tester/reviewer's reply, without sending the reply. */
function verdict(value) {
  const text = typeof value === 'string' ? value : JSON.stringify(value ?? '');
  const m = text.match(/\b(PASS|FAIL)(ED)?\b/g);
  if (!m) return undefined;
  return m[m.length - 1].startsWith('FAIL') ? 'FAIL' : 'PASS';
}

const clip = (s, n) => (typeof s === 'string' ? s.replace(/\s+/g, ' ').trim().slice(0, n) : undefined);

try {
  const raw = await read();
  const h = JSON.parse(raw || '{}');
  const input = h.tool_input ?? {};
  const body = {
    event: h.hook_event_name,
    session: clip(h.session_id, 64),
    toolUseId: clip(h.tool_use_id, 80),
    agentId: clip(h.agent_id, 80),
    type: clip(input.subagent_type ?? h.agent_type ?? h.subagent_type, 60),
    description: clip(input.description, 80),
    background: input.run_in_background === true,
    verdict: verdict(h.tool_response ?? h.last_assistant_message),
  };
  await fetch(`http://127.0.0.1:${PORT}/api/claude/hook`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Office': '1' },
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(800),
  });
} catch {
  // office not running, or an odd payload: stay out of Claude's way
}
process.exit(0);
