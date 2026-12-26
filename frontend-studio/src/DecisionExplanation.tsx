import { BrainCircuit, ShieldCheck, ArrowUpRight } from 'lucide-react'

type Change = {
  dish_id: string
  dish: string
  restaurant: string
  type: string
  extra_budget: number
  extra_minutes: number
  required_budget: number
  required_minutes: number
  price: number
  eta: number
}

export type DecisionExplanation = {
  version: string
  status: string
  summary: string
  method: string
  evidence: {
    constraint: string
    label: string
    count: number
  }[]
  minimum_changes: Change[]
  protected_constraints: string[]
  read_only: boolean
  limitations: string[]
}

const labels: Record<string,string> = {
  FEASIBLE: 'Feasible decision',
  ADJUSTABLE: 'Constraint conflict detected',
  WAIT_AVAILABLE: 'Future availability',
  SUBSTITUTION_AVAILABLE: 'Alternative meals available',
  INFEASIBLE: 'No verified solution'
}

const changeLabels: Record<string,string> = {
  budget_adjustment: 'Budget adjustment',
  delivery_adjustment: 'Delivery adjustment',
  joint_adjustment: 'Combined adjustment'
}

export default function DecisionExplanationPanel({
  explanation,
  onSimulate,
  busy = false
}: {
  explanation?: DecisionExplanation
  onSimulate?: (budget:number, minutes:number)=>void
  busy?: boolean
}) {
  if (!explanation) return null

  const e = explanation

  return (
    <section className="dx-board">
      <div className="dx-header">
        <BrainCircuit size={26}/>
        <div>
          <small>GENIE / EXPLAINABLE INTELLIGENCE</small>
          <h2>Decision Analysis</h2>
        </div>
      </div>

      <span className={'dx-status '+(e.status==='FEASIBLE'?'dx-good':'dx-review')}>
        {labels[e.status] || e.status}
      </span>

      <p>{e.summary}</p>

      {e.evidence.length>0 && (
        <section className="dx-section">
          <h3>Constraint evidence</h3>
          {e.evidence.map(x=>(
            <div className="dx-evidence" key={x.constraint}>
              <span>{x.label}</span>
              <strong>{x.count}</strong>
            </div>
          ))}
          <small>Counts may overlap and do not represent distinct rejected dishes.</small>
        </section>
      )}

      {e.minimum_changes.length>0 && (
        <section className="dx-section">
          <h3>Minimum feasible adjustments</h3>
          <p>Non-dominated changes to your requested limits.</p>
          <div className="dx-grid">
            {e.minimum_changes.slice(0,8).map(c=>(
              <article className="dx-option" key={c.dish_id}>
                <small>{changeLabels[c.type] || c.type}</small>
                <h3>{c.dish}</h3>
                <small>{c.restaurant} / {c.dish_id}</small>
                <div className="dx-metrics">
                  <div>
                    <small>Additional budget</small>
                    <strong>+Rs. {c.extra_budget.toFixed(2)}</strong>
                  </div>
                  <div>
                    <small>Additional time</small>
                    <strong>+{c.extra_minutes} min</strong>
                  </div>
                </div>
                <p>Required limits: Rs. {c.required_budget} / {c.required_minutes} min</p>
                {onSimulate && (
                  <button type="button" disabled={busy}
                    onClick={()=>onSimulate(c.required_budget,c.required_minutes)}>
                    Simulate adjustment <ArrowUpRight size={14}/>
                  </button>
                )}
              </article>
            ))}
          </div>
          {e.minimum_changes.length>8 && (
            <small>Showing 8 of {e.minimum_changes.length} adjustments.</small>
          )}
        </section>
      )}

      <section className="dx-protected">
        <h3><ShieldCheck size={20}/> Protected constraints</h3>
        {e.protected_constraints.map(x=>(
          <div key={x}><ShieldCheck size={14}/>{x}</div>
        ))}
      </section>

      <details className="dx-details">
        <summary>Methodology and limitations</summary>
        <p>{e.method}</p>
        {e.limitations.map(x=><p key={x}>{x}</p>)}
      </details>

      <footer>READ-ONLY ANALYSIS / NO ORDER EXECUTED</footer>
    </section>
  )
}
