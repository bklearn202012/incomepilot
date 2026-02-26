export type Holding = { id:number; symbol:string; shares:number; avg_cost:number; account_type:string; tags:string[] }
export type Recommendation = { contract:{symbol:string; expiry:string; strike:number; delta:number; open_interest:number; volume:number}; score:number; explanation:string; premium:number; annualized_yield_pct:number; prob_itm_proxy:number }
export type JournalEntry = { id:number; symbol:string; decision_type:string; rationale:string; estimated_premium:number; delta:number; created_at:string; contract:Record<string,unknown> }
