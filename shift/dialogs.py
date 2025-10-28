import logging

import lark

from shift.things import Thing

logger = logging.getLogger(__file__)

GRAMMAR = r"""start: state+

state.1: "[" identifier "]" _NEWLINE (statement|_NEWLINE)*

?statement: message _NEWLINE
          | function _NEWLINE
          | option _NEWLINE
          | instant _NEWLINE
          | _COMMENT _NEWLINE

message: STRING

option: ">" _spaces STRING _spaces ["[" identifier "]" _spaces [condition]]
condition: STRING

function: "\\" identifier parameters
parameters: (_spaces parameter)*
parameter: SIGNED_NUMBER | NUMBER | STRING | "true" | "false"

instant: "->" _spaces "[" identifier "]" [_spaces condition]

_COMMENT: "#" /.+/

identifier: IDENTIFIER
IDENTIFIER: (LETTER|UNDERSCORE|DIGIT)+
          | PLUS

_spaces: [_SPACES]
_SPACES: (" "|"\t")+
PLUS: "+"
LETTER: "a".."z"
      | "A".."Z"
UNDERSCORE: "_"
_NEWLINE: "\n"

%import common.ESCAPED_STRING -> STRING
%import common.DIGIT
%import common.SIGNED_NUMBER
%import common.NUMBER
"""

# Blatantly stolen from https://github.com/haselkern/sprich/blob/master/sprich/sprich.py
class SprichTransformer(lark.Transformer):
    def start(self, states):
        return states
    def state(self, p):
        id_token, *statements = p
        return {
            id_token: {
                "actions": [s for s in statements if s["type"] != "option"],
                "options": [s for s in statements if s["type"] == "option"]
            }
        }
    def message(self, p):
        return {
            "type": "message",
            "text": p[0].value[1:-1]
        }
    def function(self, p):
        return {
            "type": "function",
            "name": p[0],
            "params": p[1]
        }
    def parameters(self, p):
        return p
    def parameter(self, p):
        value = p[0].value
        try:
            return int(value)
        except:
            try:
                return float(value)
            except:
                return str(value)[1:-1]
    def option(self, p):
        result = {
            "type": "option",
        }
        if len(p) > 0:
            result["text"] = p[0][1:-1]
        if len(p) > 1:
            result["next"] = p[1]
        if len(p) > 2:
            result["condition"] = p[2]
        return result
    def instant(self, p):
        result = {
            "type": "instant",
            "next": p[0]
        }
        if len(p) > 1:
            result["condition"] = p[1]
        return result
    def condition(self, p):
        return p[0].value[1:-1]
    def identifier(self, p):
        return p[0].value


def prepare_dialog(dialog):
    """Prepare a dialog string"""
    
    parser = lark.Lark(GRAMMAR)
    tree = parser.parse(dialog)
    states = SprichTransformer().transform(tree)

    def transform_states(states):
        result = {}
        for state_dict in states:
            key, state = list(state_dict.keys())[0], list(state_dict.values())[0]
            result[key] = state

        return result

    dialog = transform_states(states) 

    return dialog