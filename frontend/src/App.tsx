import { useCallback, useEffect, useRef, useState } from 'react'
import { Scale } from 'lucide-react'
import { askQuestion, type Stage } from '@/api/client'
import type { Region } from '@/api/types'
import { AnswerView } from '@/components/AnswerView'
import { AppSidebar } from '@/components/AppSidebar'
import { PipelineSteps } from '@/components/PipelineSteps'
import { Composer } from '@/components/Composer'
import { QuestionChips } from '@/components/QuestionChips'
import { SourcePanel } from '@/components/SourcePanel'
import { Button } from '@/components/ui/button'
import { ThemeToggle } from '@/components/ThemeToggle'
import { SidebarInset, SidebarProvider, SidebarTrigger } from '@/components/ui/sidebar'
import { useMediaQuery } from '@/hooks/use-media-query'
import { otherRegionNamed, regionLabel } from '@/lib/regions'
import {
  MAX_CONVERSATIONS, MAX_TURNS, historyFor, loadConversations, loadRegion, saveConversations, saveRegion,
  type Conversation, type Turn,
} from '@/state/history'

// Layout like a chat app: conversations on the left, the turns in the middle, the question box
// pinned at the bottom. A question sent inside an open conversation is a follow-up: it goes to the
// API with the turns before it (plan 2026-11-30). A conversation keeps one region; choosing another
// region, or "New conversation", starts a new one.
// Called from the send handler only (an event, not render).
const timestamp = () => new Date().toISOString()

// Quick questions on the empty page (plan 2026-12-08): one per main topic, no region or Act named,
// each answered in both Experiment D gold v2 runs in at least one region.
const QUICK_QUESTIONS = [
  'What is the current minimum wage?',
  'How many days of paid maternity leave am I entitled to?',
  'How much notice must my employer give to end my contract?',
  'What can I do if I believe I have been unfairly dismissed?',
]

export default function App() {
  const [conversations, setConversations] = useState<Conversation[]>(loadConversations)
  const [activeId, setActiveId] = useState<string | null>(null)
  const [question, setQuestion] = useState('')
  const [region, setRegion] = useState<Region | null>(loadRegion) // remembered, never defaulted (plan D3)
  const [pendingId, setPendingId] = useState<string | null>(null) // the turn waiting for its answer
  const [stage, setStage] = useState<Stage | null>(null) // the pipeline step of that turn
  const [selected, setSelected] = useState<{ turnId: string; number: number } | null>(null) // source panel
  const [notice, setNotice] = useState<string | null>(null) // why a follow-up was not sent
  const wide = useMediaQuery('(min-width: 1024px)') // room for the source panel beside the answer
  const inFlight = useRef(false) // blocks a second request before React re-renders the disabled button
  const scrollRef = useRef<HTMLDivElement>(null)

  const active = conversations.find((c) => c.id === activeId) ?? null
  const turnCount = active?.turns.length ?? 0
  const canSend = question.trim().length > 0 && region !== null && pendingId === null

  // Keep localStorage in step with the conversations (an effect: it syncs with something outside React).
  // Effects use { } bodies: an effect may return only a cleanup function. In recent
  // Chrome and Edge, scrollTo returns a Promise, so `() => el.scrollTo(...)` crashed the page.
  useEffect(() => {
    saveConversations(conversations)
  }, [conversations])

  // Show the newest turn: after opening a conversation and after each new question.
  useEffect(() => {
    scrollRef.current?.scrollTo?.({ top: scrollRef.current.scrollHeight })
  }, [activeId, turnCount])

  function openConversation(id: string | null) {
    setActiveId(id)
    setSelected(null)
    setNotice(null)
  }

  const closeSource = useCallback(() => setSelected(null), [])
  const selectedTurn = active?.turns.find((t) => t.id === selected?.turnId)
  const sourceOpen = selected !== null && Boolean(selectedTurn?.answer?.citations.length)

  function updateTurn(conversationId: string, turnId: string, change: Partial<Turn>) {
    setConversations((prev) => prev.map((c) => (c.id !== conversationId ? c
      : { ...c, turns: c.turns.map((t) => (t.id === turnId ? { ...t, ...change } : t)) })))
  }

  async function run(conversation: Conversation, turn: Turn) {
    if (inFlight.current) return
    inFlight.current = true
    setPendingId(turn.id)
    setStage(null)
    updateTurn(conversation.id, turn.id, { answer: undefined, error: undefined })
    try {
      const answer = await askQuestion(turn.query, conversation.region, historyFor(conversation, turn.id), setStage)
      updateTurn(conversation.id, turn.id, { answer })
    } catch (err) {
      updateTurn(conversation.id, turn.id, { error: err instanceof Error ? err.message : 'Something went wrong.' })
    } finally {
      inFlight.current = false
      setPendingId(null)
    }
  }

  function handleSend() {
    if (inFlight.current || !canSend || !region) return
    const text = question.trim()
    const followUp = active !== null && active.region === region && active.turns.length < MAX_TURNS
    if (followUp) {
      const other = otherRegionNamed(text, active.region)
      if (other) {
        setNotice(`This conversation is about ${regionLabel(active.region)}. To ask about ${regionLabel(other)}, `
          + `start a new conversation and choose ${regionLabel(other)} as the region.`)
        return
      }
    }
    const turn: Turn = { id: crypto.randomUUID(), query: text, createdAt: timestamp() }
    const conversation: Conversation = followUp
      ? { ...active, turns: [...active.turns, turn] }
      : { id: crypto.randomUUID(), region, createdAt: turn.createdAt, turns: [turn] }
    setConversations((prev) => [conversation, ...prev.filter((c) => c.id !== conversation.id)].slice(0, MAX_CONVERSATIONS))
    setActiveId(conversation.id)
    setSelected(null)
    setNotice(null)
    setQuestion('')
    run(conversation, turn)
  }

  function handleRegionChange(value: Region) {
    setRegion(value)
    saveRegion(value)
    if (active && active.region !== value) openConversation(null) // a conversation keeps its region
  }

  function retry(turn: Turn) {
    if (active) run(active, turn)
  }

  return (
    <SidebarProvider>
      <AppSidebar conversations={conversations} activeId={activeId} onSelect={openConversation}
                  onNew={() => openConversation(null)} />

      <SidebarInset className="h-svh overflow-hidden">
        <header className="flex h-12 shrink-0 items-center gap-2 px-3">
          <SidebarTrigger />
          <h1 className="text-base font-semibold tracking-tight">GetRight</h1>
          <div className="ml-auto">
            <ThemeToggle />
          </div>
        </header>

        <div className="flex min-h-0 flex-1">
          <div className="flex min-w-0 flex-1 flex-col">
            {/* min-h-0 lets this column scroll inside the page instead of growing under the question box */}
            <div ref={scrollRef} className="min-h-0 flex-1 overflow-y-auto">
              <div className="mx-auto w-full max-w-3xl space-y-12 px-4 pb-16 pt-4">
                {active ? (
                  active.turns.map((turn) => (
                    <TurnView
                      key={turn.id}
                      entry={turn}
                      region={active.region}
                      pending={pendingId === turn.id}
                      stage={stage}
                      onRetry={() => retry(turn)}
                      selected={selected?.turnId === turn.id ? selected.number : null}
                      onSelect={(number) => setSelected({ turnId: turn.id, number })}
                      onAsk={(text) => { setQuestion(text); setNotice(null) }}
                    />
                  ))
                ) : (
                  <EmptyState onPick={(text) => { setQuestion(text); setNotice(null) }} />
                )}
              </div>
            </div>

            <div className="shrink-0 bg-background px-4 pb-3 pt-1">
              <div className="mx-auto w-full max-w-3xl space-y-2">
                {notice && (
                  <p role="status" className="rounded-xl border bg-muted/40 p-3 text-sm leading-6">{notice}</p>
                )}
                <Composer
                  question={question}
                  onQuestionChange={(value) => { setQuestion(value); setNotice(null) }}
                  region={region}
                  onRegionChange={handleRegionChange}
                  canSend={canSend}
                  onSend={handleSend}
                />
              </div>
            </div>
          </div>

          {sourceOpen && selectedTurn?.answer && (
            <SourcePanel
              citations={selectedTurn.answer.citations}
              selected={selected!.number}
              onSelect={(number) => setSelected({ turnId: selectedTurn.id, number })}
              onClose={closeSource}
              layout={wide ? 'side' : 'sheet'}
            />
          )}
        </div>
      </SidebarInset>
    </SidebarProvider>
  )
}

function EmptyState({ onPick }: { onPick: (question: string) => void }) {
  return (
    <div className="flex min-h-[50svh] flex-col items-center justify-center gap-3 text-center">
      <Scale className="size-8 text-muted-foreground" aria-hidden />
      <h2 className="text-2xl font-semibold tracking-tight">What would you like to know about your employment rights?</h2>
      <p className="max-w-md text-sm leading-6 text-muted-foreground">
        Choose where you work, so GetRight answers from the law that applies there. Every answer shows the
        provisions it was taken from.
      </p>
      <div className="mt-6 w-full text-left">
        <QuestionChips label="Quick questions" questions={QUICK_QUESTIONS} onPick={onPick} grid />
      </div>
    </div>
  )
}

type TurnProps = {
  entry: Turn
  region: Region
  pending: boolean
  stage: Stage | null
  onRetry: () => void
  selected: number | null
  onSelect: (number: number) => void
  onAsk: (question: string) => void
}

// One question and its answer: the question on the right, the answer below it. A follow-up that the
// server rewrote shows what was actually searched ("Interpreted as"), so every citation stays traceable.
function TurnView({ entry, region, pending, stage, onRetry, selected, onSelect, onAsk }: TurnProps) {
  const interrupted = !pending && !entry.answer && !entry.error // the page closed before the answer came

  return (
    <div className="space-y-8">
      <div className="ml-auto w-fit max-w-[85%] space-y-1 rounded-3xl bg-muted px-5 py-3">
        <p className="whitespace-pre-wrap text-[15px] leading-7">{entry.query}</p>
        <p className="text-xs text-muted-foreground">{regionLabel(region)}</p>
        {entry.answer?.interpreted_as && (
          <p className="text-xs text-muted-foreground">Interpreted as: {entry.answer.interpreted_as}</p>
        )}
      </div>

      <div className="flex gap-4">
        <div className="flex size-8 shrink-0 items-center justify-center rounded-full border" aria-hidden>
          <Scale className="size-4" />
        </div>
        <div className="min-w-0 flex-1 pt-1">
          <div aria-live="polite">
            {pending && (
              <PipelineSteps stage={stage} />
            )}
          </div>

          {entry.error && (
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-destructive/30 bg-destructive/10 p-4">
              <p role="alert" className="text-sm text-destructive">{entry.error}</p>
              <Button variant="outline" size="sm" onClick={onRetry}>Retry</Button>
            </div>
          )}

          {interrupted && (
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border bg-muted/40 p-4 text-sm">
              <p>This question did not get an answer: the page was closed or reloaded before it finished.</p>
              <Button variant="outline" size="sm" onClick={onRetry}>Ask again</Button>
            </div>
          )}

          {entry.answer && <AnswerView answer={entry.answer} selected={selected} onSelect={onSelect} onAsk={onAsk} />}
        </div>
      </div>
    </div>
  )
}
