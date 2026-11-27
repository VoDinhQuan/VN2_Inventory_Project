"""Cached historical scenario experiments, triggered explicitly by UI actions."""
from dataclasses import asdict
import pandas as pd
import streamlit as st
from . import data
from .scenarios import Scenario,simulate


@st.cache_data(ttl=900,max_entries=12,show_spinner=False)
def compare(stamp: data.Revision, scope: dict, parameters: dict, weeks: int=8) -> dict:
    history=data.select(data.observations(stamp),scope)
    base=simulate(history,Scenario(),evaluation_weeks=weeks)
    candidate=simulate(history,Scenario(**parameters),evaluation_weeks=weeks)
    comparison=pd.DataFrame([{'Kịch bản':'Cơ sở lịch sử MA26',**base['summary']},
                             {'Kịch bản':'What-if riêng',**candidate['summary']}])
    return {'base':base,'candidate':candidate,'comparison':comparison,'scope':scope}


@st.cache_data(ttl=900,max_entries=8,show_spinner=False)
def grid(stamp: data.Revision, scope: dict) -> pd.DataFrame:
    history=data.select(data.observations(stamp),scope)
    candidates=[Scenario(coverage=float(c)) for c in [1,2,3]]+[Scenario(policy='safety_stock',coverage=3.,safety_factor=k) for k in [.5,1.]]
    rows=[]
    for spec in candidates:
        result=simulate(history,spec)
        rows.append({**asdict(spec),**result['summary']})
    return pd.DataFrame(rows).sort_values('total_cost')
