import { Button } from '@/components/ui/button'

type QuestionChipsProps = {
  label: string // what the row is, for screen readers and as its heading
  questions: string[]
  onPick: (question: string) => void
}

// A row of questions the user can pick. A pick only fills the question box, so the user can read or
// edit it before sending. Used for the answer's suggested follow-up questions (prompt m4-v5); the
// planned preset questions on the empty page can reuse it.
export function QuestionChips({ label, questions, onPick }: QuestionChipsProps) {
  if (questions.length === 0) return null
  return (
    <div className="space-y-2">
      <h2 className="text-sm font-semibold">{label}</h2>
      <ul aria-label={label} className="flex flex-wrap gap-2">
        {questions.map((question) => (
          <li key={question}>
            <Button variant="outline" size="sm" className="h-auto whitespace-normal py-1.5 text-left"
                    onClick={() => onPick(question)}>
              {question}
            </Button>
          </li>
        ))}
      </ul>
    </div>
  )
}
