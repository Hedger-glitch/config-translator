"""Формальная грамматика учебного конфигурационного языка (Вариант 20)."""

CONFIG_GRAMMAR = r"""
    start: statement* value

    statement: "set" NAME "=" value ";" -> set_const

    ?value: NUMBER        -> number
          | STRING        -> string
          | dict          -> dictionary
          | const_expr    -> const_expr

    dict: "[" "]"
        | "[" pair ("," pair)* ","? "]"
    pair: NAME "=>" value

    const_expr: "^" "{" expr_item+ "}"
    ?expr_item: NUMBER
              | STRING
              | FUNC_MIN
              | FUNC_PRT
              | NAME
              | OP_ADD
              | OP_SUB
              | OP_MUL

    OP_ADD: "+"
    OP_SUB: "-"
    OP_MUL: "*"
    FUNC_MIN.2: /min\(\)/
    FUNC_PRT.2: /print\(\)/

    NAME: /[_a-z]+/
    NUMBER: /[+-]?([1-9][0-9]*|0)/
    STRING: /q\([^)]*\)/

    SINGLE_COMMENT: /C[^\n]*/
    MULTI_COMMENT: /\|#[\s\S]*?#\|/
    WS: /[ \t\r\n]+/

    %ignore SINGLE_COMMENT
    %ignore MULTI_COMMENT
    %ignore WS
"""
