# Lox Interpreter in Python

A tree-walking interpreter for [Lox](https://craftinginterpreters.com/the-lox-language.html), written from scratch in Python in about 1,250 lines, using only the standard library. Lox is the small scripting language from Robert Nystrom's book [Crafting Interpreters](https://craftinginterpreters.com/). The interpreter supports variables, control flow, functions, closures, classes and inheritance.

It was built for the CodeCrafters [Build Your Own Interpreter](https://app.codecrafters.io/courses/interpreter/overview) challenge.

Here's a program that uses most of the language, `counter.lox`:

```js
class Counter {
  init(name) {
    this.name = name;
    this.count = 0;
  }

  increment() {
    this.count = this.count + 1;
    return this;
  }
}

class LoudCounter < Counter {
  increment() {
    super.increment();
    print this.name + "!";
    return this;
  }
}

var clicks = LoudCounter("click");
print clicks.increment().increment().count;

fun fib(n) {
  if (n < 2) return n;
  return fib(n - 1) + fib(n - 2);
}

for (var i = 8; i < 11; i = i + 1) print fib(i);
```

```console
$ ./your_program.sh run counter.lox
click!
click!
2
21
34
55
```

## Commands

| Command | What it does |
| --- | --- |
| `run file.lox` | Runs a program |
| `evaluate file.lox` | Works out a single expression and prints its value |
| `parse file.lox` | Prints a single expression's syntax tree |
| `tokenize file.lox` | Prints the file's tokens, one per line |

The last three show what each step of the interpreter does. With `(1 + 2) * -3 < 4` in `expr.lox` and `var x = 1.50;` in `tokens.lox`:

```console
$ ./your_program.sh parse expr.lox
(< (* (group (+ 1.0 2.0)) (- 3.0)) 4.0)
$ ./your_program.sh evaluate expr.lox
true
$ ./your_program.sh tokenize tokens.lox
VAR var null
IDENTIFIER x null
EQUAL = null
NUMBER 1.50 1.5
SEMICOLON ; null
EOF  null
```

Errors go to standard error. The exit code is 65 if the code is invalid, in which case none of it runs, and 70 if it fails while running.

## Code layout

| File | What it does |
| --- | --- |
| [`app/main.py`](app/main.py) | Reads the command line and runs the steps the command needs |
| [`app/scanner.py`](app/scanner.py) | Turns source code into tokens |
| [`app/parser.py`](app/parser.py) | Turns tokens into a syntax tree |
| [`app/expr.py`](app/expr.py), [`app/stmt.py`](app/stmt.py) | The tree's nodes for expressions and statements, and the printer behind `parse` |
| [`app/resolver.py`](app/resolver.py) | Works out which declaration each variable refers to |
| [`app/interpreter.py`](app/interpreter.py) | Runs the tree, and defines functions, classes and instances |
| [`app/environment.py`](app/environment.py) | Holds the variables of one scope |
| [`app/callables.py`](app/callables.py) | The built-in `clock()` function |
| [`app/errors.py`](app/errors.py) | The two kinds of error, for invalid code and for failures at run time |

## How it works

**Scanning.** The scanner walks through the source and always takes the longest token it can, so `<=` is one token and not `<` followed by `=`. An unexpected character doesn't stop it: it reports the line and carries on, so one run shows every bad character.

**Parsing.** A recursive-descent parser has one method per level of precedence, from assignment down to literals. Each calls the next tighter one, which is how `1 + 2 * 3` groups correctly. The binary operators all share one helper that builds left-to-right chains. There's no node for `for`: the parser rewrites it as a `while` loop inside a block, so the interpreter never sees one.

**Resolving variables.** Between parsing and running, a separate pass counts how many scopes lie between each use of a local variable and its declaration. Without it, a function could change which variable it means halfway through a program:

```js
var name = "global";
{
  fun show() { print name; }
  show();
  var name = "local";
  show();
}
```

Looking `name` up while running would print `global`, then `local`. With the resolver, both calls print `global`. The same pass rejects code that can't be right, such as a top-level `return`, `this` outside a class, or declaring a local variable twice.

**Functions and closures.** A function keeps the scope it was declared in, and each call gets a new scope inside that one. That's all a closure needs. `return` raises a Python exception that the call catches, which gets it out of any number of nested loops and blocks.

**Classes.** Looking up a property checks the instance's own fields, then its class's methods, then the superclass's. A method is bound when it's looked up: it gets an extra scope that holds `this`, so it still knows its instance if it's stored in a variable and called later. `super` lives in a scope around the subclass's methods. It always means the parent of the class where the method was written, not of the instance's class.

**Python and Lox disagree on some values.** In Python, `0` and `""` are falsy and `1 == True`. In Lox only `false` and `nil` are falsy, and values of different types are never equal. So truthiness, equality and number checks have their own helpers instead of using Python's rules.

## Limitations

- **It's slow.** It walks the tree in plain Python. `fib(25)`, about 250,000 calls, takes just under two seconds.
- **Deep recursion crashes.** A Lox function can call itself about 1,500 levels deep. By 2,000 it stops with a Python traceback.
- **Dividing by zero crashes.** It ends with a Python traceback, where the book's Java version gives `Infinity` or `NaN`.
- **Only the first syntax error is reported.** The book's parser recovers and looks for more.
- **`parse` and `evaluate` read one expression.** Anything after it is ignored.
- **No interactive prompt.** It only runs files.

## Running it

Requires [`uv`](https://docs.astral.sh/uv/) and Python 3.14 or newer. There are no dependencies to install.

```sh
./your_program.sh run counter.lox
```

There's no test suite in the repo. The interpreter was tested against CodeCrafters' tester with `codecrafters submit`.

[![progress-banner](https://backend.codecrafters.io/progress/interpreter/c4028d76-3208-4b11-a293-6943d9c993df)](https://app.codecrafters.io/users/vedant-kokate?r=2qF)
