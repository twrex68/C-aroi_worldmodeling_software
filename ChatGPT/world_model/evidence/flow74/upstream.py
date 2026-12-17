"""Preflight for engineering claims. Flags are investigation prompts, never terrain acceptance."""
import math

def check(before,after,*,matched_depth_change,ancestry,coverage,protected,holdout):
    flags=[]
    def ask(topic,reason,test):
        flags.append(dict(topic=topic,reason=reason,test=test))
    keys=('depth_m','brightness','straight','longest_m')
    if not all(isinstance(r.get(k),(int,float)) and math.isfinite(r[k]) for r in (before,after) for k in keys):
        ask('measurement','Missing or invalid comparable measures','Repeat at matched pitch, scale, lighting and support')
    else:
        if any(after[k]<before[k] for k in keys[:2]):
            ask('detail','Loss of valley depth or normal-light contrast','Compare identical cross sections and inspect earlier slope limiting and smoothing')
        if after['straight'] or after['longest_m']>before['longest_m']:
            ask('form','Straight channels persist or length increased','Trace exact paths across parents and rotate equal-distance and equal-step fixtures')
    if matched_depth_change is None or not math.isfinite(matched_depth_change) or matched_depth_change<0:
        ask('erosion','Stable-section depth declined or is unmeasured','Compare fixed and moving beds with bank lowering enabled and disabled')
    if not ancestry or ancestry.get('same68',ancestry.get('inherited',1)):
        ask('inheritance','Prior routes survive or lineage is unknown','Separate authored constraints, coarse waypoints and algorithmic locks before local tuning')
    if not coverage or any(row.get('unknown',1) or not row.get('changed_recomputed') or
                           row.get('flagged_recomputed',0)<row.get('changed_recomputed',1) or
                           not math.isfinite(row.get('restored_max',math.inf)) or row['restored_max']>1e-7
                           for row in coverage):
        ask('regional','Coverage or boundary sensitivity unverified','Change domain extent and verify imports, downstream uncertainty and area conservation')
    if protected is not True:
        ask('controls','Required passage, levels or protected outlets unverified','Re-read final saved heights and trace the connected graph independently')
    if holdout is not True:
        ask('transfer','No independent district evidence','Repeat on an independent district before generalizing')
    return flags
