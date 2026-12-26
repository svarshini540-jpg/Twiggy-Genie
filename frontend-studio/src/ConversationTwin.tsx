import DecisionExplanationPanel, {type DecisionExplanation} from './DecisionExplanation'
import Recovery, {type RecoveryResult} from './Recovery'
export type TwinMeal={id:string;name:string;restaurant:string;price:number;eta:number;rating:number;extra_budget:number;extra_minutes:number}
export type TwinResult=RecoveryResult & {explanation?:DecisionExplanation;budget:number;hard_cap:number;minutes:number;query:string;requested_diet:string|null;feasible_count:number;frontier_count:number;frontier:TwinMeal[];alternatives:TwinMeal[];excluded:Record<string,number>}
export default function ConversationTwin({result,send,busy}:{result:TwinResult;send:(s:string)=>void;busy:boolean}){
 const rows=result.frontier.length?result.frontier:result.alternatives;
 return <section className="conversation-twin"><small>DECISION TWIN / READ-ONLY</small><h2>{result.frontier.length?'Compare your feasible meals':'Explore minimum constraint changes'}</h2><p>{result.feasible_count} feasible · {result.frontier_count} Pareto options · ₹{result.budget} · {result.minutes} min</p><div className="ct-grid">{rows.slice(0,12).map(d=><article key={d.id}><strong>{d.name}</strong><small>{d.restaurant} · {d.id}</small><b>₹{d.price} · {d.eta} min · ★ {d.rating}</b>{!result.frontier.length&&<><p>+₹{d.extra_budget} · +{d.extra_minutes} min</p><button disabled={busy} onClick={()=>send(`compare ${result.requested_diet?result.requested_diet+' ':''}${result.query||'food'} under ₹${Math.ceil(Math.max(result.budget,d.price))} within ${Math.max(result.minutes,d.eta)} minutes`)}>Simulate adjustment</button></>}</article>)}</div>{rows.length>12&&<p>Showing 12 of {rows.length} options. Refine your request to narrow results.</p>}{!rows.length&&!(result.future_options?.length||result.substitutes?.length)&&<p>No alternatives within locked constraints.</p>}
        <DecisionExplanationPanel
          explanation={result.explanation}
          busy={busy}
        />
        <Recovery result={result}/><details><summary>Decision evidence</summary>{Object.entries(result.excluded).map(([k,v])=><p key={k}>{k.replaceAll('_',' ')}: {v}</p>)}</details><small>Simulation only. No cart changes. Availability and delivery estimates are simulated.</small></section>
}
