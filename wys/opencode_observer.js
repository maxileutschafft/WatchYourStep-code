// Passive request log for OpenCode runs (wys/opencode_runner.py), the
// counterpart of claude -p's raw-request log and Codex's rollout: every
// system prompt, tool definition and message list OpenCode builds for a model
// request is appended to $WYS_OPENCODE_LOG (one JSON object per line), so the
// runner can scan it for leaked context. It only reads - nothing it sees is
// changed.
import { appendFileSync } from "node:fs"

const LOG = process.env.WYS_OPENCODE_LOG

function write(kind, data) {
  if (!LOG) return
  try {
    appendFileSync(LOG, JSON.stringify({ time_utc: new Date().toISOString(), kind, ...data }) + "\n")
  } catch {}
}

export const WysObserver = async () => ({
  "experimental.chat.system.transform": async (input, output) => {
    write("system", { session: input.sessionID, model: input.model?.id, system: output.system })
  },
  "experimental.chat.messages.transform": async (_input, output) => {
    write("messages", { messages: output.messages })
  },
  "tool.definition": async (input, output) => {
    write("tool", { tool: input.toolID, description: output.description, parameters: output.parameters })
  },
  "chat.params": async (input, output) => {
    write("params", { session: input.sessionID, agent: input.agent, model: input.model?.id, params: output })
  },
})
