"""Convert an error-free ANTLR parse tree into the MiniCQL AST."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from antlr4 import ParseTreeVisitor

from engine.ast import (
    Aggregate, Assumption, BandScore, Binary, BooleanLiteral, Default, Definition, Location,
    Example, MissingTest, Name, Negation, NumberLiteral, NumericReduction, Onset, OnsetWindow, Program,
    RuleHeader, ScoreBand, Threshold, TimeBound,
)

if TYPE_CHECKING:
    from engine.errors import ParseError


def _location(token) -> Location:
    return Location(token.line, token.column)


def _name(node) -> Name:
    return Name(node.getText(), _location(node.symbol))


def _number(node) -> NumberLiteral:
    return NumberLiteral(Decimal(node.getText()), _location(node.symbol))


def _text(node) -> str:
    """The text of a quoted STRING token, without its quotes."""
    return node.getText()[1:-1]


class _AstBuilder(ParseTreeVisitor):
    def visitProgram(self, ctx):
        definitions = []
        reports = []
        assumptions = []
        onsets = []
        examples = []
        for statement in ctx.statement():
            if statement.define() is not None:
                definitions.append(self.visit(statement.define()))
            elif statement.score() is not None:
                definitions.append(self.visit(statement.score()))
            elif statement.assumption() is not None:
                assumptions.append(self.visit(statement.assumption()))
            elif statement.onset() is not None:
                onsets.append(self.visit(statement.onset()))
            elif statement.example() is not None:
                examples.append(self.visit(statement.example()))
            else:
                reports.extend(_name(node) for node in statement.report().ID())
        header = self.visit(ctx.header()) if ctx.header() is not None else None
        return Program(
            tuple(definitions), tuple(reports), tuple(assumptions), tuple(onsets), header, tuple(examples),
        )

    def visitHeader(self, ctx):
        strings = ctx.STRING()
        version, sources = None, strings[1:]
        if ctx.VERSION() is not None and ctx.NUM() is not None:
            version = ctx.NUM().getText()
        elif ctx.VERSION() is not None:
            version, sources = _text(strings[1]), strings[2:]
        status = _name(ctx.ID()) if ctx.ID() is not None else None
        return RuleHeader(_text(strings[0]), version, status, tuple(map(_text, sources)), _location(ctx.start))

    def visitExample(self, ctx):
        label = _text(ctx.STRING()) if ctx.STRING() is not None else None
        bindings = tuple((_name(item.ID()), self.visitBindingValue(item)) for item in ctx.binding())
        expected = ctx.expected()
        if expected.UNKNOWN() is not None:
            value = None
        elif expected.signedNumber() is not None:
            value = NumberLiteral(self.visit(expected.signedNumber()), _location(expected.start))
        else:
            value = BooleanLiteral(expected.TRUE() is not None, _location(expected.start))
        return Example(label, bindings, _name(ctx.ID()), value, _location(ctx.start))

    def visitBindingValue(self, ctx):
        if ctx.signedNumber() is not None:
            unit = _text(ctx.STRING()) if ctx.STRING() is not None else None
            return NumberLiteral(self.visit(ctx.signedNumber()), _location(ctx.signedNumber().start), unit)
        return BooleanLiteral(ctx.TRUE() is not None, _location(ctx.start))

    def visitAssumption(self, ctx):
        constant = ctx.constant()
        return Assumption(_name(ctx.ID()), self.visit(constant))

    def visitConstant(self, ctx):
        number = ctx.signedNumber()
        if number is not None:
            return NumberLiteral(self.visit(number), _location(ctx.start))
        return BooleanLiteral(ctx.TRUE() is not None, _location(ctx.start))

    def visitOnset(self, ctx):
        order = tuple(_name(key.ID()) for key in ctx.orderKey())
        output_time = _name(ctx.ID(1)) if ctx.RETURN() is not None else order[0]
        window = self.visit(ctx.onsetWindow()) if ctx.onsetWindow() is not None else None
        return Onset(_name(ctx.ID(0)), self.visit(ctx.expr()), order, output_time, window)

    def visitOnsetWindow(self, ctx):
        window = ctx.window()
        return OnsetWindow(
            _name(ctx.ID()), self.visit(window.timeBound(0)), self.visit(window.timeBound(1)),
            window.LBRACKET() is not None, window.RBRACKET() is not None,
        )

    def visitDefine(self, ctx):
        return Definition(_name(ctx.ID()), self.visit(ctx.expr()))

    def visitScore(self, ctx):
        score = BandScore(
            self.visit(ctx.expr()), tuple(self.visit(band) for band in ctx.band()),
            _location(ctx.SCORE().symbol),
        )
        return Definition(_name(ctx.ID()), score)

    def visitBand(self, ctx):
        lower = ctx.lowerEdge().signedNumber()
        upper = ctx.upperEdge().signedNumber()
        return ScoreBand(
            self.visit(lower) if lower is not None else None,
            self.visit(upper) if upper is not None else None,
            ctx.LBRACKET() is not None, ctx.RBRACKET() is not None,
            _number(ctx.NUM()), _location(ctx.start),
        )

    def visitSignedNumber(self, ctx):
        value = Decimal(ctx.NUM().getText())
        return value.copy_negate() if ctx.MINUS() is not None else value

    def visitExpr(self, ctx):
        if ctx.DEFAULT() is not None:
            return Default(
                self.visit(ctx.expr(0)), self.visit(ctx.expr(1)), _location(ctx.DEFAULT().symbol),
            )
        right = self.visit(ctx.andExpr())
        if ctx.OR() is None:
            return right
        return Binary("or", self.visit(ctx.expr(0)), right, _location(ctx.OR().symbol))

    def visitAndExpr(self, ctx):
        right = self.visit(ctx.notExpr())
        if ctx.AND() is None:
            return right
        return Binary("and", self.visit(ctx.andExpr()), right, _location(ctx.AND().symbol))

    def visitNotExpr(self, ctx):
        if ctx.NOT() is None:
            return self.visit(ctx.atom())
        return Negation(self.visit(ctx.notExpr()), _location(ctx.NOT().symbol))

    def visitAtom(self, ctx):
        if ctx.ID() is not None:
            return _name(ctx.ID())
        if ctx.NUM() is not None:
            return _number(ctx.NUM())
        if ctx.TRUE() is not None or ctx.FALSE() is not None:
            return BooleanLiteral(ctx.TRUE() is not None, _location(ctx.start))
        for child in ctx.getChildren():
            if hasattr(child, "getRuleIndex"):
                return self.visit(child)
        raise ValueError("unexpected atom in an error-free parse tree")

    def visitComparison(self, ctx):
        op = ctx.relop()
        return Binary(
            op.getText(), self.visit(ctx.operand(0)), self.visit(ctx.operand(1)),
            _location(op.start),
        )

    def visitOperand(self, ctx):
        if ctx.aggregate() is not None:
            return self.visit(ctx.aggregate())
        if ctx.numericReduction() is not None:
            return self.visit(ctx.numericReduction())
        if ctx.NUM() is None:
            return _name(ctx.ID())
        number = _number(ctx.NUM())
        if ctx.STRING() is None:
            return number
        return NumberLiteral(number.value, number.location, _text(ctx.STRING()))

    def visitMissingTest(self, ctx):
        return MissingTest(_name(ctx.ID()), ctx.NOT() is not None, _location(ctx.IS().symbol))

    def visitAtLeast(self, ctx):
        return Threshold(
            _number(ctx.NUM()), tuple(self.visit(expr) for expr in ctx.expr()),
            _location(ctx.AT().symbol),
        )

    def visitAggregate(self, ctx):
        window = ctx.window()
        return Aggregate(
            ctx.start.text, _name(ctx.ID()), self.visit(window.timeBound(0)),
            self.visit(window.timeBound(1)), window.LBRACKET() is not None,
            window.RBRACKET() is not None, _location(ctx.start),
        )

    def visitTimeBound(self, ctx):
        anchor = _name(ctx.ID())
        if ctx.NUM() is None:
            return TimeBound(anchor, NumberLiteral(Decimal(0), anchor.location))
        offset = _number(ctx.NUM())
        if ctx.MINUS() is not None:
            offset = NumberLiteral(offset.value.copy_negate(), offset.location)
        return TimeBound(anchor, offset)

    def visitNumericReduction(self, ctx):
        return NumericReduction(
            ctx.start.text, tuple(self.visit(expr) for expr in ctx.expr()), _location(ctx.start)
        )


def parse(text: str) -> tuple[Program | None, list[ParseError]]:
    """Return a core AST, or lexical and syntax diagnostics."""
    from engine.errors import parse_text

    tree, diagnostics = parse_text(text)
    if diagnostics:
        return None, diagnostics
    return build_ast(tree), []


def build_ast(tree) -> Program:
    """Convert a parse tree after the caller has checked for parse errors."""
    return _AstBuilder().visit(tree)
