import type { GeneratedAnswer, HistoryTurn, Provision, Region } from './types'

const FALLBACK_MESSAGE = 'GetRight could not reach the server. Please try again.'

/** Fetches JSON from the API. Every failure becomes an Error with a message a user can read:
 * the API's own message when it sent one, otherwise FALLBACK_MESSAGE. */
async function fetchJson<T>(url: string, init?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(url, init)
  } catch {
    throw new Error(FALLBACK_MESSAGE) // the network failed: no reply at all
  }
  if (!response.ok) {
    throw new Error(await errorMessage(response))
  }
  return await response.json()
}

async function errorMessage(response: Response): Promise<string> {
  try {
    const body = await response.json()
    if (typeof body.message === 'string') return body.message
  } catch {
    // not JSON, e.g. the Vite proxy answering because FastAPI is not running
  }
  return FALLBACK_MESSAGE
}

/** A first question is sent exactly as before; a follow-up also carries the earlier turns. */
export function askQuestion(query: string, region: Region, history: HistoryTurn[] = []): Promise<GeneratedAnswer> {
  return fetchJson<GeneratedAnswer>('/api/ask', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(history.length ? { query, region, history } : { query, region }),
  })
}

export function getProvision(chunkId: string): Promise<Provision> {
  return fetchJson<Provision>(`/api/provisions/${encodeURIComponent(chunkId)}`)
}
