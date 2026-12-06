"""Read-only checks for saved execution traces."""
import re


def replay_unused_result(trace):
    """Find a narrow executed local call whose result is bypassed only on replay."""
    first=trace.get('first_step',{})
    if trace.get('state')!='verified' or first.get('state')!='verified':
        return None
    original=first['events']
    replay=trace['events']
    for index,call in enumerate(replay):
        if call['kind']!='call' or not call['source'].endswith(';'):
            continue
        assigned=re.match(r'^(?:final\s+)?[\w.$<>\[\]]+\s+(\w+)\s*=\s*[\w.$]+\s*\(',call['source'])
        if not assigned:
            continue
        local=assigned[1]
        identifier=re.compile(r'(?<![\w$])'+re.escape(local)+r'(?![\w$])')
        def scope(event):
            return (event['file'],event['method'])==(call['file'],call['method'])
        subsequent=[event for event in replay[index+1:] if scope(event)]
        original_call=next((i for i,event in enumerate(original)
                            if scope(event) and event['line']==call['line'] and event['source']==call['source']),None)
        if original_call is None:
            continue
        original_return=next((event for event in original[original_call+1:]
                              if scope(event) and event['kind']=='return'),None)
        replay_return=next((event for event in subsequent if event['kind']=='return'),None)
        if (original_return and replay_return and original_return['line']!=replay_return['line']
            and original_return['source'].endswith(';') and replay_return['source'].endswith(';')
            and identifier.search(original_return['source'])
            and not any(identifier.search(event['source']) for event in subsequent[:subsequent.index(replay_return)+1])):
            return call,original_return,replay_return,local
    return None


def ordered_events(trace, identifiers):
    """Reject fewer than two events, substitutions across runs and reordered events."""
    if trace.get('state')!='verified' or not isinstance(identifiers,list) or len(identifiers)<2:
        return []
    positions={event['id']: index for index,event in enumerate(trace['events'])}
    if any(not isinstance(key,str) or key not in positions for key in identifiers):
        return []
    indexes=[positions[key] for key in identifiers]
    if indexes!=sorted(set(indexes)):
        return []
    return [trace['events'][index] for index in indexes]


def path_identifiers(explicit, checks, run_id):
    if explicit is not None:
        return explicit
    # A sometimes writes event ordinals as [RUN, index] alongside source references.
    ids=[]
    for check in checks if isinstance(checks,list) else []:
        refs=check.get('refs') if isinstance(check,dict) else None
        for ref in refs if isinstance(refs,list) else []:
            if (isinstance(ref,list) and len(ref)==2 and isinstance(ref[0],str)
                and ref[0].startswith('RUN') and type(ref[1]) is int):
                if ref[0]!=run_id:
                    return []
                if ref[1]>1:
                    ids.append(f'{run_id}:{ref[1]}')
    return list(dict.fromkeys(ids))


def proves_order(trace, identifiers, checks, evidence, attribute):
    events=ordered_events(trace,identifiers)
    sources={item['id']:item['file'] for item in evidence}
    roles=('failure','caller') if attribute=='availability' else ('work','outcome')
    positions={role:[] for role in roles}
    for check in checks if isinstance(checks,list) else []:
        if not isinstance(check,dict):
            continue
        step=check.get('step')
        if attribute=='performance' and step=='redundancy':
            step='outcome'
        if step not in roles or not isinstance(check.get('refs'),list):
            continue
        references={(sources.get(ref[0]),ref[1]) for ref in check['refs']
                    if isinstance(ref,list) and len(ref)==2 and isinstance(ref[0],str) and type(ref[1]) is int}
        positions[step].extend(i for i,event in enumerate(events)
                               if (event['file'],event['line']) in references and
                               (step!=roles[1] or event['kind'] in ('return','throw')))
    return any(start<end for start in positions[roles[0]] for end in positions[roles[1]])
