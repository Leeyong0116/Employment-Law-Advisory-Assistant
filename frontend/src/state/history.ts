// Conversation history, kept in this browser only (CLAUDE.md, Privacy and ethics: no
// server-side conversation storage). Since 2026-11-30 a conversation holds several turns,
// so a follow-up question can be sent with the turns before it (plan
// docs/plans/2026-11-30-follow-up-questions.md). The region is fixed per conversation.
// Storage can be missing, full or blocked (private window); then the app still works
// and history is simply not kept.
import type { GeneratedAnswer, HistoryTurn, Region } from '@/api/types'
import { REGIONS } from '@/lib/regions'

export const HISTORY_KEY = 'getright.history.v2' // a new format gets a new key, so old data is never misread
export const OLD_HISTORY_KEY = 'getright.history.v1' // one question per entry (before 2026-11-30): migrated on load
export const REGION_KEY = 'getright.region.v1'
export const MAX_CONVERSATIONS = 50
export const MAX_TURNS = 10 // a longer conversation continues in a new one
export const HISTORY_TURNS_SENT = 2 // the API accepts at most 2 earlier turns
const ANSWER_CHARS_SENT = 1000
const CITATIONS_SENT = 10

export type Turn = {
  id: string
  query: string
  createdAt: string
  answer?: GeneratedAnswer // stored exactly as the API returned it
  error?: string
}

export type Conversation = {
  id: string
  region: Region
  createdAt: string
  turns: Turn[] // oldest first
}

// The region values the API accepts, taken from the one list in lib/regions.ts.
const REGION_VALUES: readonly string[] = REGIONS.map((r) => r.value)

function isTurn(value: unknown): value is Turn {
  if (typeof value !== 'object' || value === null) return false
  const t = value as Record<string, unknown>
  return typeof t.id === 'string' && typeof t.query === 'string' && typeof t.createdAt === 'string'
}

function isConversation(value: unknown): value is Conversation {
  if (typeof value !== 'object' || value === null) return false
  const c = value as Record<string, unknown>
  return typeof c.id === 'string' && typeof c.createdAt === 'string' && typeof c.region === 'string'
    && REGION_VALUES.includes(c.region) && Array.isArray(c.turns) && c.turns.length > 0 && c.turns.every(isTurn)
}

function readJson(key: string): unknown[] | null {
  const raw = localStorage.getItem(key)
  if (raw === null) return null
  const parsed: unknown = JSON.parse(raw)
  return Array.isArray(parsed) ? parsed : []
}

/** Conversations newest first. Malformed ones are dropped. A browser that only has the old
 * one-question-per-entry history gets each entry as a one-turn conversation. */
export function loadConversations(): Conversation[] {
  try {
    const stored = readJson(HISTORY_KEY)
    if (stored !== null) return stored.filter(isConversation).slice(0, MAX_CONVERSATIONS)
    const old = readJson(OLD_HISTORY_KEY) ?? []
    return old
      .map((e) => e as Record<string, unknown>)
      .map((e) => ({ id: e?.id, region: e?.region, createdAt: e?.createdAt,
                     turns: [{ id: e?.id, query: e?.query, createdAt: e?.createdAt,
                               ...(e?.answer ? { answer: e.answer } : {}), ...(e?.error ? { error: e.error } : {}) }] }))
      .filter(isConversation)
      .slice(0, MAX_CONVERSATIONS)
  } catch {
    return []
  }
}

/** Saves newest first. If storage is full, keeps fewer (the newest) until it fits. */
export function saveConversations(conversations: Conversation[]): void {
  let kept = conversations.slice(0, MAX_CONVERSATIONS)
  while (kept.length > 0) {
    try {
      localStorage.setItem(HISTORY_KEY, JSON.stringify(kept))
      return
    } catch {
      kept = kept.slice(0, Math.floor(kept.length / 2))
    }
  }
}

/** The earlier turns sent with a follow-up: the last 2 turns before `turnId`, oldest first, including a
 * turn that got no answer (an error), as its question alone: a follow-up after it still carries its
 * context instead of being searched as a first question. The question sent is the one that was
 * searched (its interpretation, if it had one).
 * Answers are cut and only the citation labels go along: the server uses them to understand what a
 * follow-up refers to, never as a legal source. */
/** A clarification turn has no answer text: its question and options go instead, so the resolver can see
 * which meaning the user picked next (2026-12-02: without them "cut" could flip back to the other meaning). */
function clarification(answer: GeneratedAnswer | undefined): string | null {
  return answer?.abstention?.reason === 'clarify'
    ? `${answer.abstention.message} ${answer.follow_up_questions.join(' | ')}`
    : null
}

export function historyFor(conversation: Conversation, turnId: string): HistoryTurn[] {
  const before = conversation.turns.slice(0, conversation.turns.findIndex((t) => t.id === turnId))
  return before.slice(-HISTORY_TURNS_SENT).map((t) => ({
    question: t.answer?.interpreted_as ?? t.query,
    answer: t.answer?.answer ? t.answer.answer.slice(0, ANSWER_CHARS_SENT) : clarification(t.answer),
    citations: (t.answer?.citations ?? []).slice(0, CITATIONS_SENT).map((c) => `[${c.number}] ${c.citation}`),
  }))
}

export function loadRegion(): Region | null {
  try {
    const value = localStorage.getItem(REGION_KEY)
    return value !== null && REGION_VALUES.includes(value) ? (value as Region) : null
  } catch {
    return null
  }
}

export function saveRegion(region: Region): void {
  try {
    localStorage.setItem(REGION_KEY, region)
  } catch {
    // storage blocked: the choice is just not remembered
  }
}
