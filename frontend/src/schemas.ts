import { z } from "zod";
export const GateRespSchema = z.object({ program_id: z.string(), github_status: z.string(), decision: z.enum(["GO_LAUNCH", "HOLD_P0_BLOCKER", "HOLD_EVAL_OR_SEC"]), latency_ms: z.number() });
