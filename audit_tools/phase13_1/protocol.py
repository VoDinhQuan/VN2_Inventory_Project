"""Arithmetic verification of the proposed V2 chronology, without training or test demand."""
from .contracts import require


def verify_protocol() -> dict:
    origins=list(range(116,154))
    demand=list(range(117,157))
    decisions=[t+1 for t in origins]
    arrivals=[week+2 for week in decisions]
    blocks=[(116,123,116,117,124),(124,131,124,125,132),
            (132,139,132,133,140),(140,147,140,141,148),(148,153,148,149,156)]
    checks={
        '38_origins_without_tail_decisions':len(origins)==38 and decisions==list(range(117,155)),
        'all_horizons_inside_history':all(0<=t+h<=156 for t in origins for h in (1,2,3)),
        'arrival_is_origin_plus_H3':arrivals==[t+3 for t in origins],
        'last_order_154_arrives_156':decisions[-1]==154 and arrivals[-1]==156,
        '40_demand_weeks':len(demand)==40,
        'blocks_cover_origins':sum((list(range(a,b+1)) for a,b,c,d,e in blocks),[])==origins,
        'blocks_cover_demands':sum((list(range(d,e+1)) for a,b,c,d,e in blocks),[])==demand,
        'cutoff_before_block_decisions':all(a==c and d==c+1 for a,b,c,d,e in blocks),
    }
    nested=[]
    for _,_,c,_,_ in blocks:
        b=c-20
        tuning=[b-24,b-16,b-8]
        inner=list(range(b,c-2))
        fits=[b+8*((t-b)//8) for t in inner]
        checks[f'nested_{c}']=all(t+h<=b for t in tuning for h in (1,2,3)) and all(f<=t for f,t in zip(fits,inner)) and inner[-1]+3==c
        nested.append({'c':c,'b':b,'hpo_origins':tuning,'policy_origins':[inner[0],inner[-1]],'fit_cutoffs':sorted(set(fits))})
    require(all(checks.values()),'Invalid chronology')
    return {'status':'passed','checks':checks,'origin_support':[116,153], 'demand_support':[117,156],
            'forecast_rows_per_pair':len(origins)*3,'horizon_target_support':{str(h):[116+h,153+h] for h in (1,2,3)},
            'decision_support':[117,154],'no_order_tail':[155,156],'warmup_indices':[91,116],
            'initial_zero_state_after_index':90,'nested':nested,
            'protocol_status':'DESIGN_ONLY; no V2 model trained; retrospective history, not unseen Official Test'}
