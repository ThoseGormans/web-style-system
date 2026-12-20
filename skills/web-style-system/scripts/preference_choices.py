"""Conservative proposal hints only. Neither commands nor approvals."""
import re


def interpret(text):
    """Only suggest unambiguous meanings. A separate review must show scope."""
    phrase = ' '.join(text.lower().replace('’',"'").strip(' .!?').split())
    patterns = {
        'inline': r'(?:inline )?(?:expanders?|expansion|expandable rows?|accordions?)',
        'navigation': r'(?:a |an )?(?:separate )?details? page',
        'visible': r'always[- ]visible details',
    }
    choices = {
        'preferred': r'(?:i |we )?(?:like|prefer)',
        'required': r'(?:i |we )?(?:require|always use|must use)',
        'allowed': r'(?:allow|permit)',
        'prohibited': r"(?:ban|prohibit|never use|do not use|don't use|no|i don't want)",
    }
    if phrase in ('no preference','undecided','defer','decide later'):
        return {'decision':'undecided'}
    for pattern,noun in patterns.items():
        for decision,verb in choices.items():
            if re.fullmatch(verb+' '+noun,phrase):
                return dict(decision=decision,pattern=pattern)
    if phrase in ('every section must expand','require inline details'):
        return dict(decision='required',pattern='inline')
    if re.fullmatch(r"(?:i don't want|no) expandable rows[.,]? open a separate details page instead",phrase):
        return dict(decision='prohibited',pattern='inline',alternative='navigation')
    return {'question':'Which task and pages should this apply to, and is it a requirement or a preference?'}
