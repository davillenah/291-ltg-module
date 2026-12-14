"""Words and messages a module shows the user: they come from the project inputs, in the language of the run.

``output_text.words`` are the short words of tables (yes, no, meets); ``output_text.messages`` are the sentences of
warnings and open matters, with ``{field}`` places filled by the module. A module names the ones it needs; a missing
one is an error that says which, so that no wording is ever written in code.
"""
from lightingharness.core.errors import ParameterError

SECTION = "output_text"


def read(raw, words, messages):
    """``(words, messages)`` of a module's inputs, checked against the names the module uses."""
    section = raw.get(SECTION)
    if not isinstance(section, dict):
        raise ParameterError(f"{SECTION}: required section is missing")
    found = {}
    for kind, needed in (("words", words), ("messages", messages)):
        given = section.get(kind)
        if not isinstance(given, dict):
            raise ParameterError(f"{SECTION}.{kind}: required section is missing")
        absent = sorted(set(needed) - set(given))
        if absent:
            raise ParameterError(f"{SECTION}.{kind}: missing {', '.join(absent)}")
        found[kind] = {name: given[name] for name in needed}
    return found["words"], found["messages"]


def say(messages, code, **fields):
    """The sentence of ``code`` with its fields filled in."""
    try:
        return messages[code].format(**fields)
    except (KeyError, IndexError, ValueError) as error:
        raise ParameterError(f"{SECTION}.messages.{code}: unknown or malformed field {error}") from error
