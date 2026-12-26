"""Support code for symbolic execution test cases.

How we apply symbolic execution (see the report, Research Component):

1. Every input of the function is replaced by a symbol (e.g. age -> A).
2. The function is executed symbolically: at each branch the execution forks
   into a True and a False side, and the branch predicate (written over the
   input symbols) is added to the path condition (PC) of that side.
   Compound conditions are split into their atomic parts because Python
   evaluates "and"/"or" with short-circuiting, so each atomic part is its own
   branch in the symbolic execution tree.
3. Each leaf of the tree is one path. A PC that cannot be satisfied is an
   infeasible path and is pruned.
4. For every feasible PC we pick concrete values that satisfy it. These
   values become the symbolic test case and the expected result comes from
   the specification.
5. The z3 SMT solver (Lecture 11, pip install z3-solver) re-checks each PC:
   a feasible PC must be satisfiable and a PC we marked infeasible must be
   unsatisfiable. Predicates z3 cannot express (string methods, membership
   tests, len(), dictionaries) are left out of the z3 query; leaving
   constraints out can only make a query easier to satisfy, so an "unsat"
   answer is still a proof. If z3 is not installed this step is skipped.

A SymbolicPath stores one leaf of the tree. The test checks two things:
  a) the concrete inputs really satisfy the path condition (each predicate
     evaluates to the recorded outcome), and
  b) running the function on those inputs gives the expected result.

tools/render_symbolic_trees.py draws the tree from the same data.
"""


class SymbolicPath(object):
    """One path (leaf) of a symbolic execution tree."""

    def __init__(self, path_id, conditions, inputs, expected, feasible=True, note="",
                 symbolic_output=""):
        """
        path_id    - short label such as "P1"
        conditions - list of (predicate, outcome) pairs in execution order;
                     predicate is a Python expression over the input names
        inputs     - dict of concrete values solving the path condition
                     (None for an infeasible path)
        expected   - expected return value, or an exception class
        feasible   - False when the path condition is unsatisfiable
        note       - explanation (used for infeasible paths)
        symbolic_output - the return value as an expression over the input
                     symbols (e.g. "BASE[status] + 40"), shown in the tree
        """
        self.path_id = path_id
        self.conditions = conditions
        self.inputs = inputs
        self.expected = expected
        self.feasible = feasible
        self.note = note
        self.symbolic_output = symbolic_output

    def path_condition(self):
        """Return the path condition as readable text, e.g. "A < 0 AND NOT(B > 3)"."""
        parts = []
        for predicate, outcome in self.conditions:
            parts.append(predicate if outcome else "NOT({})".format(predicate))
        return " AND ".join(parts) if parts else "TRUE"

    def leaf_label(self):
        if not self.feasible:
            return "infeasible"
        if isinstance(self.expected, type) and issubclass(self.expected, BaseException):
            return "raise " + self.expected.__name__
        if self.symbolic_output:
            return "return " + self.symbolic_output
        return "return " + repr(self.expected)


import copy

try:
    import z3
except ImportError:  # z3-solver is optional; the other checks still run
    z3 = None


def variable_types(paths):
    """Guess each symbol's type (int, float or bool) from the concrete inputs."""
    types = {}
    for path in paths:
        for name, value in (path.inputs or {}).items():
            if isinstance(value, bool):
                kind = "bool"
            elif isinstance(value, int):
                kind = "int"
            elif isinstance(value, float):
                kind = "real"
            else:
                kind = None
            if types.get(name) == "int" and kind == "real":
                types[name] = "real"
            else:
                types.setdefault(name, kind)
    return types


def z3_check(path, types):
    """Ask z3 whether the path condition can be satisfied.

    Returns (answer, used, skipped): answer is "sat", "unsat" or None (z3 not
    installed or no predicate could be translated); used/skipped count the
    predicates that were / were not sent to z3.
    """
    if z3 is None:
        return None, 0, len(path.conditions)
    symbols = {}
    for name, kind in types.items():
        if kind == "int":
            symbols[name] = z3.Int(name)
        elif kind == "real":
            symbols[name] = z3.Real(name)
        elif kind == "bool":
            symbols[name] = z3.Bool(name)
    solver = z3.Solver()
    used = skipped = 0
    for predicate, outcome in path.conditions:
        try:
            expression = eval(predicate, {"__builtins__": {}}, dict(symbols))
            if not z3.is_bool(expression):
                raise TypeError("not a boolean z3 expression")
        except Exception:  # noqa - anything z3 cannot express is skipped
            skipped += 1
            continue
        solver.add(expression if outcome else z3.Not(expression))
        used += 1
    if used == 0:
        return None, used, skipped
    answer = solver.check()
    return ("sat" if answer == z3.sat else "unsat" if answer == z3.unsat else None), used, skipped


def check_with_z3(test_case, path, types):
    """A feasible PC must not be unsat; a fully translated infeasible PC must be unsat."""
    answer, used, skipped = z3_check(path, types)
    if answer is None:
        return
    if path.feasible:
        test_case.assertNotEqual(answer, "unsat",
                                 "{}: z3 says the path condition is unsatisfiable".format(path.path_id))
    elif skipped == 0:
        test_case.assertEqual(answer, "unsat",
                              "{}: z3 found a solution for a path marked infeasible".format(path.path_id))


def check_path(test_case, function, path, argument_order, helpers=None):
    """Verify one SymbolicPath inside a unittest.TestCase.

    argument_order - names of the function parameters, in order
    helpers        - extra names (helper functions) available to predicates
    """
    if not path.feasible:
        return
    # Inputs and helpers are passed as globals so that comprehensions inside a
    # predicate can see them on every Python version (3.8 - 3.11 give
    # comprehensions their own scope, which cannot see eval's locals).
    environment = {"__builtins__": __builtins__}
    environment.update(helpers or {})
    environment.update(path.inputs)
    for predicate, outcome in path.conditions:
        actual = bool(eval(predicate, environment))
        test_case.assertEqual(
            actual, outcome,
            "{}: inputs {} do not satisfy '{}' == {}".format(
                path.path_id, path.inputs, predicate, outcome))
    # a fresh copy, so a function that changes its input (e.g. a registry)
    # gives the same result however often the test is run
    arguments = [copy.deepcopy(path.inputs[name]) for name in argument_order]
    if isinstance(path.expected, type) and issubclass(path.expected, BaseException):
        with test_case.assertRaises(path.expected):
            function(*arguments)
    else:
        result = function(*arguments)
        if isinstance(path.expected, float):
            test_case.assertAlmostEqual(result, path.expected, places=2)
        else:
            test_case.assertEqual(result, path.expected)


def symbolic_cases(function, paths, argument_order, helpers=None):
    """Class decorator: one test method per feasible path of the tree.

    Infeasible paths get a test too: z3 must find the path condition
    unsatisfiable, and the path must carry an explanation.
    """

    types = variable_types(paths)

    def decorate(test_class):
        for path in paths:
            def test(self, path=path):
                check_with_z3(self, path, types)
                if not path.feasible:
                    self.assertTrue(path.note, "infeasible path needs an explanation")
                    return
                check_path(self, function, path, argument_order, helpers)

            test.__name__ = "test_{}_{}".format(path.path_id.lower(), function.__name__)
            test.__doc__ = "{} | PC: {} | {}".format(path.path_id, path.path_condition(),
                                                    path.leaf_label())
            setattr(test_class, test.__name__, test)
        test_class.symbolic_function = function
        test_class.symbolic_paths = paths
        test_class.symbolic_arguments = argument_order
        return test_class

    return decorate
