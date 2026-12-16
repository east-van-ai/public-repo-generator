"""How a report is laid out.

Both commands print the same page: the values a build would use, the releases
it would lay down, and a count. A real build adds each public commit's hash,
and nothing else. One renderer is what makes docs/CLI.md's claim
hold, that a preview cannot drift from the build it previews. Two copies of
these loops could drift, and would.

Presentation only. Nothing here decides anything, and nothing that decides
anything prints.
"""


def identity(pair, absent):
    """Render a name and email pair, or `absent` when there is none.

    The words for no identity are the caller's, because the two commands owe
    the reader different things. `generate` lists the consequence among its
    failures. `inspect` has no failure list, so it says it on this line or not
    at all.
    """
    if pair is None:
        return absent
    return "{} <{}>".format(*pair)


NO_SIGNING = "none, commits will not be signed"


def signing(pair):
    """Render a signing key and its format, or the words for no key at all.

    The words live here rather than with the caller, unlike `identity`. An
    unsigned build is not a failure in either command, so neither has anything
    of its own to add to the other's wording.

    The format is printed beside the key because it decides what the key is:
    a path to an SSH public key, or an OpenPGP key ID.
    """
    if pair is None:
        return NO_SIGNING

    key, fmt = pair
    return f"{key} ({fmt})"


def values(pairs):
    """Print the values a build would use, one label and text pair per line.

    The pairs are assembled by each command for itself. What a build would use
    differs between the two: `inspect` has no target to name and no sanitizer
    to run.
    """
    label = max(len(name) for name, _ in pairs)
    for name, text in pairs:
        print(f"{name:<{label}}  {text}")


def releases(commits, hashes=None):
    """Print the release table, then the count, after a blank line.

    `hashes` are the public commits' own, oldest first like `commits`. Only a
    build that ran has them, which is why `generate --commit` prints the table
    after the build. With them, they lead each line. Without, the column is
    left out rather than shown empty, since a blank column reads as data gone
    missing.

    The table reads newest first, the way `git log` does. `plan` returns the
    commits oldest first, because that is the order a build lays them down in,
    so the reversal happens here at the last possible moment.

    The message column appears only when a `prg-msg/` marker made some release
    say something other than its own name. Without one it would print the first
    column again on every row. That column is also the only place the marker's
    prose can be read before it publishes, which is why the check is for any
    override rather than a flag someone has to remember.
    """
    print()
    width = max(len(commit.name) for commit in commits)
    overridden = any(commit.message != commit.name for commit in commits)
    lead = max(map(len, hashes)) if hashes else 0
    for index in reversed(range(len(commits))):
        commit = commits[index]
        line = f"{commit.name:<{width}}  {commit.stamp.isoformat()}"
        if hashes is not None:
            line = f"{hashes[index]:<{lead}}  {line}"
        if overridden:
            line += f"  {commit.message}"
        print(line)

    print(f"\n{len(commits)} release{'' if len(commits) == 1 else 's'}.")
